import Foundation
import SwiftUI

@MainActor
final class ChecklistStore: ObservableObject {
    @Published private(set) var items: [ChecklistItem] = []

    private let defaults: UserDefaults
    private let storageKey: String

    static let defaultKey = "com.ctmillaz.FirstAppleApp.items"

    static let starterItems: [ChecklistItem] = [
        ChecklistItem(title: "Rename app & bundle identifier"),
        ChecklistItem(title: "Replace AppIcon.png (1024x1024, no alpha)"),
        ChecklistItem(title: "Publish Privacy & Support URLs"),
        ChecklistItem(title: "Capture iPhone App Store screenshots"),
        ChecklistItem(title: "Archive & upload to App Store Connect")
    ]

    init(defaults: UserDefaults = .standard, storageKey: String = ChecklistStore.defaultKey) {
        self.defaults = defaults
        self.storageKey = storageKey
        load()
    }

    var completedCount: Int {
        items.filter(\.isCompleted).count
    }

    var progress: Double {
        guard !items.isEmpty else { return 0 }
        return Double(completedCount) / Double(items.count)
    }

    func addItem(title: String) {
        let trimmed = title.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !trimmed.isEmpty else { return }
        items.insert(ChecklistItem(title: trimmed), at: 0)
        save()
    }

    func toggleItem(_ item: ChecklistItem) {
        guard let index = items.firstIndex(where: { $0.id == item.id }) else { return }
        items[index].isCompleted.toggle()
        save()
    }

    func deleteItems(at offsets: IndexSet) {
        items.remove(atOffsets: offsets)
        save()
    }

    func clearCompleted() {
        items.removeAll(where: \.isCompleted)
        save()
    }

    func resetToStarterItems() {
        items = Self.starterItems
        save()
    }

    private func load() {
        guard let data = defaults.data(forKey: storageKey) else {
            items = Self.starterItems
            save()
            return
        }

        do {
            items = try JSONDecoder().decode([ChecklistItem].self, from: data)
        } catch {
            items = Self.starterItems
            save()
        }
    }

    private func save() {
        guard let data = try? JSONEncoder().encode(items) else { return }
        defaults.set(data, forKey: storageKey)
    }
}
