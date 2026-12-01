import StoreKit

/// Calling credit bought through the App Store (StoreKit 2). Apple's rules: credit used inside the app is sold only
/// through in-app purchase, so the app's credit screen sells consumable credit packs, never a card or a link out.
///
/// A purchase is finished only after our server has credited it: the page sends the signed transaction (JWS) to
/// /api/credit/apple-purchase, which checks Apple's signature, credits the signed-in person once per transaction, and
/// the page then asks here to finish it. Anything paid but not yet credited (the app closed, the network dropped, a
/// purchase approved later by a parent) stays unfinished and is credited the next time the credit screen opens.
@MainActor
final class StoreBridge {
    static let shared = StoreBridge()

    private var waiting: [UInt64: Transaction] = [:]

    func products(_ ids: [String]) async throws -> [[String: Any]] {
        let found = try await Product.products(for: ids)
        return found.map { product -> [String: Any] in
            [
                "id": product.id,
                "title": product.displayName,
                "displayPrice": product.displayPrice,
                "price": NSDecimalNumber(decimal: product.price).stringValue,
                "currency": product.priceFormatStyle.currencyCode,
            ]
        }
    }

    func purchase(_ id: String, account: String?) async throws -> [String: Any] {
        guard let product = try await Product.products(for: [id]).first else { throw BridgeError("no_product") }
        var options: Set<Product.PurchaseOption> = []
        if let account, let token = UUID(uuidString: account) { options.insert(.appAccountToken(token)) }
        let result = try await product.purchase(options: options)
        switch result {
        case .success(let verification):
            let transaction = Self.transaction(of: verification)
            waiting[transaction.id] = transaction
            return ["status": "purchased", "jws": verification.jwsRepresentation, "transactionId": String(transaction.id)]
        case .pending:
            return ["status": "pending"]
        case .userCancelled:
            return ["status": "cancelled"]
        @unknown default:
            return ["status": "cancelled"]
        }
    }

    func unfinished() async -> [[String: Any]] {
        var out: [[String: Any]] = []
        for await verification in Transaction.unfinished {
            let transaction = Self.transaction(of: verification)
            guard transaction.productType == .consumable else { continue }
            waiting[transaction.id] = transaction
            out.append([
                "jws": verification.jwsRepresentation,
                "transactionId": String(transaction.id),
                "productId": transaction.productID,
            ])
        }
        return out
    }

    func finish(_ id: String) async -> Bool {
        guard let wanted = UInt64(id) else { return false }
        if let transaction = waiting.removeValue(forKey: wanted) {
            await transaction.finish()
            return true
        }
        for await verification in Transaction.unfinished {
            let transaction = Self.transaction(of: verification)
            if transaction.id == wanted {
                await transaction.finish()
                return true
            }
        }
        return false
    }

    /// A pack the person chose on the App Store itself (a promoted in-app purchase on the app's page or in search),
    /// waiting for the credit screen to buy it for their account.
    private var intendedProduct: String?
    static let purchaseIntent = Notification.Name("icPurchaseIntent")

    /// Purchases started on the App Store (StoreKit's PurchaseIntent, iOS 16.4): the app opens the credit screen, which
    /// asks for the pack (takeIntendedProduct) and buys it for the signed-in person, as if they had tapped it there.
    func watchPurchaseIntents() async {
        guard #available(iOS 16.4, *) else { return }
        for await intent in PurchaseIntent.intents {
            intendedProduct = intent.product.id
            NotificationCenter.default.post(name: StoreBridge.purchaseIntent, object: nil)
        }
    }

    func takeIntendedProduct() -> String? {
        defer { intendedProduct = nil }
        return intendedProduct
    }

    func storefront() async -> String? {
        await Storefront.current?.countryCode
    }

    /// Purchases that complete outside a purchase sheet (Ask to Buy, an interrupted purchase): kept for the page,
    /// which credits them through unfinished() the next time the credit screen opens.
    func watchTransactions() async {
        for await verification in Transaction.updates {
            let transaction = Self.transaction(of: verification)
            waiting[transaction.id] = transaction
        }
    }

    private static func transaction(of verification: VerificationResult<Transaction>) -> Transaction {
        switch verification {
        case .verified(let transaction): return transaction
        case .unverified(let transaction, _): return transaction
        }
    }
}
