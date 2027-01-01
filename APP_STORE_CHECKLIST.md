# Bare-Minimum Apple App Store Submission Checklist

This is a reusable checklist for taking an iPhone app from this template all the way to the **Apple App Store**.

> **Important platform note:** You can write, version, and CI-verify this repo from anywhere, **but** actually signing, archiving, and uploading a release build to App Store Connect requires **Xcode on macOS** (either a Mac you own/rent, Xcode Cloud, or a macOS CI runner configured with signing certificates/App Store Connect API keys).

---

## 0. Current Apple Toolchain Requirements (Checked Dec 2026)

- **Right now (since April 28, 2026):** Uploads must be built with **Xcode 26 or later** using the **iOS 26 SDK** (deployment target floor: iOS 13+).
- **Coming April 2027:** Uploads will require **Xcode 27 / iOS 27 SDK** or later, and a minimum deployment target of **iOS 15+**.
  - This template sets `IPHONEOS_DEPLOYMENT_TARGET = 17.0` so it already clears both floors.
- **Device family:** Set to **iPhone-only** (`TARGETED_DEVICE_FAMILY = 1`) so you only need iPhone screenshots and layouts to ship.

---

## 1. One-Time Apple Account Setup

- [ ] **Enroll in the Apple Developer Program** at [developer.apple.com/programs](https://developer.apple.com/programs/) ($99/year).
- [ ] Sign in to **App Store Connect** at [appstoreconnect.apple.com](https://appstoreconnect.apple.com/).
- [ ] Complete **Agreements, Tax, and Banking** (required for paid apps/in-app purchases; recommended to finish up front).

---

## 2. Customize This Template for a New App

Replace these items whenever you reuse this repository:

| Item | Where to change | Notes |
|---|---|---|
| **App Name** | Xcode → Target `First_Apple_App` → General → **Display Name** (`INFOPLIST_KEY_CFBundleDisplayName`) | Shown under the icon on iPhone. |
| **Bundle Identifier** | Xcode → Target `First_Apple_App` → Signing & Capabilities (`PRODUCT_BUNDLE_IDENTIFIER`) | Must be globally unique reverse-DNS, e.g., `com.ctmillaz.MyNewApp`. Update the test target ID too. |
| **Version & Build** | `MARKETING_VERSION` (e.g., `1.0`) and `CURRENT_PROJECT_VERSION` (e.g., `1`) | Every new upload needs a higher build number. |
| **App Icon** | `First_Apple_App/Assets.xcassets/AppIcon.appiconset/AppIcon.png` | **1024×1024 PNG, RGB only, NO alpha/transparency.** |
| **Privacy Manifest** | `First_Apple_App/PrivacyInfo.xcprivacy` | Pre-configured for `UserDefaults` (`CA92.1`) and zero data collection/tracking. Update if you add APIs, analytics, or network data collection. |
| **Export Compliance** | `First_Apple_App/Info.plist` → `ITSAppUsesNonExemptEncryption` | Pre-set to `false` (no custom encryption beyond standard OS HTTPS). Change only if you bundle custom encryption. |
| **Storage Key** | `ChecklistStore.swift` → `defaultKey` | Keep unique per app if reusing `ChecklistStore`. |
| **Support & Privacy Pages** | `docs/index.html` and `docs/privacy.html` | Replace app name and contact link/email. |

---

## 3. Publish Free Support & Privacy Policy URLs (GitHub Pages)

App Store Connect **requires** both a **Support URL** and a **Privacy Policy URL**—even if your app collects zero data.

- [ ] On GitHub, open **Settings → Pages**.
- [ ] Under **Build and deployment → Source**, pick **Deploy from a branch**, branch `main`, folder `/docs`, and click **Save**.
- [ ] Your URLs will go live at:
  - Support URL: `https://<username>.github.io/<repo>/`
  - Privacy Policy URL: `https://<username>.github.io/<repo>/privacy.html`

---

## 4. Create the App Record in App Store Connect

- [ ] Go to **App Store Connect → Apps → (+) New App**.
- [ ] Choose **iOS**, enter your **Name**, **Primary Language**, **Bundle ID** (matching Xcode), and a unique **SKU** (e.g., `first-apple-app-001`).
- [ ] Fill out the **bare minimum metadata**:
  - [ ] **Subtitle** (optional, up to 30 chars)
  - [ ] **Description** (clear, honest summary of what the app does)
  - [ ] **Keywords** (comma-separated, up to 100 chars)
  - [ ] **Support URL** and **Privacy Policy URL** (from step 3)
  - [ ] **Category** (e.g., Utilities or Productivity)
  - [ ] **Pricing and Availability** (Free or Paid)
  - [ ] **Age Rating** questionnaire (mandatory updated questions in App Store Connect)
  - [ ] **App Privacy** questionnaire (if unchanged from this template, select **Data Not Collected** and click **Publish**)
  - [ ] **App Review Information** (contact name, phone, email, and brief notes)

---

## 5. Capture Required Screenshots

Take screenshots directly from Xcode's **iOS Simulator** (`Cmd + S`) or a real device—they must show the actual app UI:

- [ ] **iPhone screenshots (1–10 required; 3+ recommended):**
  - Capture the **6.9-inch** (e.g., `1260×2736` or `1320×2868`) or **6.3-inch** (`1206×2622` / `1179×2556`) portrait size required by your App Store Connect upload form. Apple scales automatically to smaller iPhone classes.
  - *(Note: If you build with the **iOS 27.1 SDK or later** starting April 2027, also check App Store Connect for **iPhone Duo** screenshot requirements.)*
- [ ] Make sure every screenshot matches the submitted build with no placeholder "Lorem ipsum" text.

---

## 6. Archive & Upload from Xcode (on macOS)

- [ ] Open `First_Apple_App.xcodeproj` in **Xcode 26+** on a Mac.
- [ ] Select the **`First_Apple_App`** target → **Signing & Capabilities** → check **Automatically manage signing** → pick your Apple Developer **Team**.
- [ ] In the top run destination bar, select **Any iOS Device (arm64)** *(not a simulator)*.
- [ ] Choose **Product → Archive**.
- [ ] When the Organizer window opens, click **Distribute App → App Store Connect → Upload**.
- [ ] Wait 5–15 minutes for Apple to process the build (you'll get an email when ready).

---

## 7. Submit for App Review

- [ ] Optional (recommended): test the uploaded build on your own iPhone via **TestFlight** first.
- [ ] In **App Store Connect → your app → iOS App 1.0 → Build**, click **+ Select a build** and choose the processed build.
- [ ] Click **Add for Review → Submit to App Review**.

---

## 8. Watch Out for Guideline 4.2 (Minimum Functionality)

Apple routinely rejects pure "Hello World" apps or thin website wrappers under **Guideline 4.2 — Minimum Functionality**. Before submitting an app built from this template:

- [ ] Make sure it performs a **real, useful, native task** beyond what a static web page provides (local persistence, haptics, offline support, widgets, camera/sensors, etc.).
- [ ] Replace the starter template copy, icon, and About sheet text with your real app's identity and features.
- [ ] Avoid referencing "template", "demo", or "test app" in App Store metadata or the UI.
- [ ] Confirm there are no crashes, broken buttons, or placeholder text before submitting.
