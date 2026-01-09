# Firebase Setup Guide for Web

## Current Status
The FlutterFire CLI requires Firebase CLI to be installed first.

## Option 1: Install Firebase CLI (Recommended for Production)

### Step 1: Install Firebase CLI
```powershell
# Using npm (if you have Node.js installed)
npm install -g firebase-tools

# OR download the standalone binary from:
# https://firebase.google.com/docs/cli#install_the_firebase_cli
```

### Step 2: Login to Firebase
```powershell
firebase login
```

### Step 3: Run FlutterFire Configure
```powershell
dart pub global run flutterfire_cli:flutterfire configure
```

This will:
- Show you a list of your Firebase projects
- Let you select which platforms to configure (select Web, Android)
- Automatically generate `lib/firebase_options.dart`

### Step 4: Enable Google Sign-In in Firebase Console
1. Go to https://console.firebase.google.com
2. Select your project
3. Go to **Authentication** → **Sign-in method**
4. Enable **Google** provider
5. Add your app's domain to authorized domains

---

## Option 2: Manual Firebase Configuration (Faster for Testing)

If you want to proceed quickly without installing Firebase CLI, I can:

1. **Create a basic `firebase_options.dart`** with placeholder values
2. **You manually add your Firebase config** from Firebase Console
3. **We proceed with building the app**

### To get your Firebase Web Config:
1. Go to Firebase Console → Project Settings
2. Scroll to "Your apps" section
3. Click on your Web app (or create one)
4. Copy the `firebaseConfig` object
5. I'll help you convert it to the Dart format

---

## Which Option Do You Prefer?

**Option 1**: Install Firebase CLI properly (takes 5-10 minutes, fully automated)
**Option 2**: Manual config (faster, but you need to copy values from Firebase Console)

Let me know and I'll proceed accordingly!
