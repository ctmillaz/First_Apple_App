import SwiftUI

struct ContentView: View {
    @EnvironmentObject private var store: ChecklistStore
    @State private var newItemTitle = ""
    @State private var showingAbout = false
    @State private var hapticTrigger = 0
    @FocusState private var isInputFocused: Bool

    var body: some View {
        NavigationStack {
            VStack(spacing: 0) {
                progressCard
                    .padding(.horizontal)
                    .padding(.top, 8)
                    .padding(.bottom, 12)

                addItemBar
                    .padding(.horizontal)
                    .padding(.bottom, 12)

                if store.items.isEmpty {
                    emptyState
                } else {
                    checklistView
                }
            }
            .background(Color(.systemGroupedBackground))
            .navigationTitle("Launch Pad")
            .toolbar {
                ToolbarItem(placement: .topBarLeading) {
                    Button {
                        showingAbout = true
                    } label: {
                        Label("About", systemImage: "info.circle")
                    }
                }

                ToolbarItem(placement: .topBarTrailing) {
                    Menu {
                        if store.completedCount > 0 {
                            Button(role: .destructive) {
                                withAnimation {
                                    store.clearCompleted()
                                }
                            } label: {
                                Label("Clear Completed", systemImage: "trash")
                            }
                        }

                        Button {
                            withAnimation {
                                store.resetToStarterItems()
                            }
                        } label: {
                            Label("Load Starter Checklist", systemImage: "arrow.counterclockwise")
                        }
                    } label: {
                        Label("Options", systemImage: "ellipsis.circle")
                    }
                }
            }
            .sheet(isPresented: $showingAbout) {
                AboutView()
            }
            .sensoryFeedback(.selection, trigger: hapticTrigger)
        }
    }

    private var progressCard: some View {
        VStack(alignment: .leading, spacing: 8) {
            HStack {
                Text("Progress")
                    .font(.headline)
                Spacer()
                Text("\(store.completedCount) of \(store.items.count) done")
                    .font(.subheadline)
                    .foregroundStyle(.secondary)
                    .monospacedDigit()
            }

            ProgressView(value: store.progress)
                .tint(.accentColor)
                .accessibilityLabel("Checklist completion")
                .accessibilityValue("\(Int(store.progress * 100)) percent")
        }
        .padding()
        .background(
            RoundedRectangle(cornerRadius: 16, style: .continuous)
                .fill(Color(.secondarySystemGroupedBackground))
        )
    }

    private var addItemBar: some View {
        HStack(spacing: 10) {
            TextField("Add a step or task…", text: $newItemTitle)
                .textFieldStyle(.plain)
                .submitLabel(.done)
                .focused($isInputFocused)
                .onSubmit(submitNewItem)
                .padding(.horizontal, 14)
                .padding(.vertical, 12)
                .background(
                    RoundedRectangle(cornerRadius: 12, style: .continuous)
                        .fill(Color(.secondarySystemGroupedBackground))
                )

            Button(action: submitNewItem) {
                Image(systemName: "plus")
                    .font(.headline)
                    .frame(width: 44, height: 44)
                    .background(
                        RoundedRectangle(cornerRadius: 12, style: .continuous)
                            .fill(canSubmit ? Color.accentColor : Color(.tertiarySystemFill))
                    )
                    .foregroundStyle(canSubmit ? Color.white : Color.secondary)
            }
            .disabled(!canSubmit)
            .accessibilityLabel("Add task")
        }
    }

    private var checklistView: some View {
        List {
            ForEach(store.items) { item in
                Button {
                    withAnimation(.snappy) {
                        store.toggleItem(item)
                        hapticTrigger += 1
                    }
                } label: {
                    HStack(spacing: 12) {
                        Image(systemName: item.isCompleted ? "checkmark.circle.fill" : "circle")
                            .font(.title3)
                            .foregroundStyle(item.isCompleted ? Color.accentColor : Color.secondary)
                            .contentTransition(.symbolEffect(.replace))

                        Text(item.title)
                            .font(.body)
                            .strikethrough(item.isCompleted, color: .secondary)
                            .foregroundStyle(item.isCompleted ? .secondary : .primary)
                            .multilineTextAlignment(.leading)

                        Spacer()
                    }
                    .contentShape(Rectangle())
                    .padding(.vertical, 4)
                }
                .buttonStyle(.plain)
                .accessibilityLabel(item.title)
                .accessibilityValue(item.isCompleted ? "Completed" : "Not completed")
                .accessibilityHint("Double tap to toggle completion")
            }
            .onDelete { offsets in
                withAnimation {
                    store.deleteItems(at: offsets)
                }
            }
        }
        .listStyle(.insetGrouped)
        .scrollDismissesKeyboard(.interactively)
    }

    private var emptyState: some View {
        ContentUnavailableView {
            Label("All Clear", systemImage: "checkmark.seal")
        } description: {
            Text("Add a task above or load the starter App Store checklist from the menu.")
        } actions: {
            Button("Load Starter Checklist") {
                withAnimation {
                    store.resetToStarterItems()
                }
            }
            .buttonStyle(.borderedProminent)
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity)
    }

    private var canSubmit: Bool {
        !newItemTitle.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty
    }

    private func submitNewItem() {
        guard canSubmit else { return }
        withAnimation(.snappy) {
            store.addItem(title: newItemTitle)
            newItemTitle = ""
            hapticTrigger += 1
        }
        isInputFocused = false
    }
}

private struct AboutView: View {
    @Environment(\.dismiss) private var dismiss

    private var versionString: String {
        let short = Bundle.main.infoDictionary?["CFBundleShortVersionString"] as? String ?? "1.0"
        let build = Bundle.main.infoDictionary?["CFBundleVersion"] as? String ?? "1"
        return "\(short) (\(build))"
    }

    var body: some View {
        NavigationStack {
            List {
                Section("App") {
                    LabeledContent("Name", value: "First Apple App")
                    LabeledContent("Version", value: versionString)
                }

                Section("Privacy") {
                    Label("100% on-device storage", systemImage: "lock.shield")
                    Text("All checklist items are stored locally on this iPhone using UserDefaults. This app does not create accounts, track you, show ads, or send data off your device.")
                        .font(.footnote)
                        .foregroundStyle(.secondary)
                }

                Section("Template") {
                    Text("Built as a minimal, App Store-ready SwiftUI starter template with a Privacy Manifest, automated macOS CI build, and submission checklist.")
                        .font(.footnote)
                        .foregroundStyle(.secondary)
                }
            }
            .navigationTitle("About")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .confirmationAction) {
                    Button("Done") {
                        dismiss()
                    }
                }
            }
        }
    }
}

#Preview {
    ContentView()
        .environmentObject(ChecklistStore())
}
