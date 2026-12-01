import ContactsUI

/// Picks a phone number from the person's Contacts for the dialer. Apple's picker runs outside the app, so the app
/// never reads the address book and needs no Contacts permission: it receives only the one number the person taps.
@MainActor
final class ContactPicker: NSObject {
    static let shared = ContactPicker()

    private var pending: CheckedContinuation<[String: Any]?, Never>?

    func pick() async -> [String: Any]? {
        guard pending == nil, let top = UIApplication.shared.topViewController() else { return nil }
        let picker = CNContactPickerViewController()
        picker.delegate = self
        picker.displayedPropertyKeys = [CNContactPhoneNumbersKey]
        picker.predicateForEnablingContact = NSPredicate(format: "phoneNumbers.@count > 0")
        // One number: picked at once. Several: the person taps the one to call.
        picker.predicateForSelectionOfContact = NSPredicate(format: "phoneNumbers.@count == 1")
        return await withCheckedContinuation { continuation in
            pending = continuation
            top.present(picker, animated: true)
        }
    }

    private func done(_ number: String?, of contact: CNContact?) {
        let answer: [String: Any]? = number.map { number in
            ["number": number, "name": contact.flatMap { CNContactFormatter.string(from: $0, style: .fullName) } ?? ""]
        }
        pending?.resume(returning: answer)
        pending = nil
    }
}

extension ContactPicker: @preconcurrency CNContactPickerDelegate {
    func contactPicker(_ picker: CNContactPickerViewController, didSelect contact: CNContact) {
        done(contact.phoneNumbers.first?.value.stringValue, of: contact)
    }

    func contactPicker(_ picker: CNContactPickerViewController, didSelect contactProperty: CNContactProperty) {
        done((contactProperty.value as? CNPhoneNumber)?.stringValue, of: contactProperty.contact)
    }

    func contactPickerDidCancel(_ picker: CNContactPickerViewController) {
        done(nil, of: nil)
    }
}
