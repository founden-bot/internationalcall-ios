import StoreKit
import StoreKitTest
import XCTest
@testable import InternationalCall

/// The money path on the Mac, against Apple's local test store: the packs show with a price, a purchase carries the
/// buyer's account and Apple's signed transaction, and it stays unfinished until our server has credited it.
@MainActor
final class StoreTests: XCTestCase {
    func testBuyingAPack() async throws {
        let session = try SKTestSession(configurationFileNamed: "Packs")
        session.resetToDefaultState()
        session.clearTransactions()
        session.disableDialogs = true

        let ids = ["co.internationalcall.credit_5", "co.internationalcall.credit_10", "co.internationalcall.credit_20", "co.internationalcall.credit_50"]
        let products = try await StoreBridge.shared.products(ids)
        XCTAssertEqual(products.count, 4)
        XCTAssertFalse((products.first?["displayPrice"] as? String ?? "").isEmpty)

        let account = UUID()
        let bought = try await StoreBridge.shared.purchase(ids[1], account: account.uuidString)
        XCTAssertEqual(bought["status"] as? String, "purchased")
        let jws = try XCTUnwrap(bought["jws"] as? String)
        let body = try XCTUnwrap(Self.payload(jws))
        XCTAssertEqual((body["appAccountToken"] as? String)?.lowercased(), account.uuidString.lowercased())
        XCTAssertEqual(body["productId"] as? String, ids[1])
        XCTAssertEqual(body["bundleId"] as? String, "co.internationalcall.app")

        let waiting = await StoreBridge.shared.unfinished()
        XCTAssertEqual(waiting.count, 1)
        let finished = await StoreBridge.shared.finish(try XCTUnwrap(bought["transactionId"] as? String))
        XCTAssertTrue(finished)
        let left = await StoreBridge.shared.unfinished()
        XCTAssertEqual(left.count, 0)
    }

    private static func payload(_ jws: String) -> [String: Any]? {
        let parts = jws.split(separator: ".")
        guard parts.count == 3 else { return nil }
        var text = parts[1].replacingOccurrences(of: "-", with: "+").replacingOccurrences(of: "_", with: "/")
        while text.count % 4 != 0 { text += "=" }
        return Data(base64Encoded: text).flatMap { try? JSONSerialization.jsonObject(with: $0) as? [String: Any] }
    }
}
