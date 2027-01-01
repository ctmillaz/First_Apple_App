# First_Apple_App

A minimal, reusable **SwiftUI iPhone app template** built with everything needed to pass Apple App Store technical checks—plus a bare-minimum step-by-step submission checklist.

## What's included

- **Native SwiftUI iPhone app** (`First_Apple_App/`)
  - Offline-first checklist utility (so it's genuinely functional out of the box—no external SDKs, accounts, ads, or network calls)
  - `NavigationStack`, `ProgressView`, `ContentUnavailableView`, native haptic feedback (`.sensoryFeedback`), Dynamic Type, Dark Mode, VoiceOver accessibility labels, and an About / Privacy sheet
  - iPhone-only (`TARGETED_DEVICE_FAMILY = 1`) and `IPHONEOS_DEPLOYMENT_TARGET = 17.0` (clears both Apple's current iOS 13+ floor and the April 2027 iOS 15+ floor)
- **App Store compliance files**
  - `First_Apple_App/PrivacyInfo.xcprivacy` — Privacy Manifest declaring `UserDefaults` required-reason API (`CA92.1`), zero tracking, and zero data collection
  - `First_Apple_App/Info.plist` — Declares `ITSAppUsesNonExemptEncryption = false` to skip unnecessary export compliance prompts
  - `First_Apple_App/Assets.xcassets/AppIcon.appiconset/AppIcon.png` — Valid `1024×1024` opaque **RGB** PNG (no alpha channel)
- **Unit tests** (`First_Apple_AppTests/ChecklistStoreTests.swift`) using isolated `UserDefaults` suites
- **GitHub Pages Support & Privacy Policy URLs** (`docs/index.html` and `docs/privacy.html`)
- **Automated macOS CI** (`.github/workflows/ios-ci.yml`)
  - Builds and runs unit tests on an iPhone Simulator using GitHub's `macos-latest` runner (macOS 26 / Xcode 26+)
  - Verifies an unsigned `Release` iOS device archive compiles cleanly and bundles `PrivacyInfo.xcprivacy`
- **Reusable checklist:** See [`APP_STORE_CHECKLIST.md`](APP_STORE_CHECKLIST.md) for every bare-minimum step to go from this template to a live App Store release.

## Quick start (on a Mac)

1. Clone this repository:
   ```bash
   git clone https://github.com/ctmillaz/First_Apple_App.git
   ```
2. Open `First_Apple_App.xcodeproj` in **Xcode 26 or later**.
3. Follow [`APP_STORE_CHECKLIST.md`](APP_STORE_CHECKLIST.md) to set your bundle ID, signing team, icon, Support/Privacy URLs, and screenshots, then archive & upload to App Store Connect.

## Repository layout

```text
First_Apple_App/
├── .github/workflows/ios-ci.yml        # Automated macOS build, test & archive verification
├── First_Apple_App/
│   ├── FirstAppleApp.swift             # @main SwiftUI entry point
│   ├── ChecklistItem.swift             # Codable, Identifiable item model
│   ├── ChecklistStore.swift            # @MainActor UserDefaults persistence store
│   ├── ContentView.swift               # Main SwiftUI UI + About/Privacy sheet
│   ├── Info.plist                      # Minimal Info.plist (export compliance)
│   ├── PrivacyInfo.xcprivacy           # Apple Privacy Manifest (CA92.1)
│   └── Assets.xcassets/                # AccentColor + 1024x1024 opaque RGB AppIcon
├── First_Apple_AppTests/
│   └── ChecklistStoreTests.swift       # XCTest unit tests
├── First_Apple_App.xcodeproj/          # Ready-to-open Xcode project & shared scheme
├── docs/
│   ├── index.html                      # Support URL page (GitHub Pages)
│   └── privacy.html                    # Privacy Policy URL page (GitHub Pages)
└── APP_STORE_CHECKLIST.md              # Step-by-step App Store submission guide
```

> **Note:** Cloud Linux environments cannot run Xcode or code-sign iOS IPAs directly. That's why `.github/workflows/ios-ci.yml` runs on `macos-latest` to verify real Xcode compilation and unit tests on every push, while final signing/upload happens in Xcode on macOS (or a signed CI workflow).
