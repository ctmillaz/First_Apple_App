import XCTest
@testable import First_Apple_App

@MainActor
final class ChecklistStoreTests: XCTestCase {
    private var suiteName: String!
    private var defaults: UserDefaults!

    override func setUp() {
        super.setUp()
        suiteName = "com.ctmillaz.FirstAppleApp.tests.\(UUID().uuidString)"
        defaults = UserDefaults(suiteName: suiteName)!
        defaults.removePersistentDomain(forName: suiteName)
    }

    override func tearDown() {
        defaults.removePersistentDomain(forName: suiteName)
        defaults = nil
        suiteName = nil
        super.tearDown()
    }

    func testLoadsStarterItemsOnFirstLaunch() {
        let store = ChecklistStore(defaults: defaults, storageKey: "test_items")
        XCTAssertEqual(store.items.count, ChecklistStore.starterItems.count)
        XCTAssertEqual(store.completedCount, 0)
        XCTAssertEqual(store.progress, 0)
    }

    func testAddToggleAndPersistItems() {
        let store = ChecklistStore(defaults: defaults, storageKey: "test_items")
        let initialCount = store.items.count

        store.addItem(title: "  Ship v1.0  ")
        XCTAssertEqual(store.items.count, initialCount + 1)
        XCTAssertEqual(store.items.first?.title, "Ship v1.0")

        store.addItem(title: "   ")
        XCTAssertEqual(store.items.count, initialCount + 1)

        let added = store.items[0]
        store.toggleItem(added)
        XCTAssertEqual(store.completedCount, 1)

        let reloaded = ChecklistStore(defaults: defaults, storageKey: "test_items")
        XCTAssertEqual(reloaded.items.first?.title, "Ship v1.0")
        XCTAssertTrue(reloaded.items.first?.isCompleted == true)
    }

    func testClearCompletedAndDelete() {
        let store = ChecklistStore(defaults: defaults, storageKey: "test_items")
        store.toggleItem(store.items[0])
        store.clearCompleted()
        XCTAssertEqual(store.completedCount, 0)
        XCTAssertEqual(store.items.count, ChecklistStore.starterItems.count - 1)

        store.deleteItems(at: IndexSet(integer: 0))
        XCTAssertEqual(store.items.count, ChecklistStore.starterItems.count - 2)
    }
}
