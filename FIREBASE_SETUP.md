# Firebase Setup Instructions

## Required Configuration Files

Before running the app, you need to add Firebase configuration files:

### Android
1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Select your project
3. Go to Project Settings → Your apps → Android app
4. Download `google-services.json`
5. Place it in: `android/app/google-services.json`

### iOS (if needed)
1. In Firebase Console, go to iOS app settings
2. Download `GoogleService-Info.plist`
3. Place it in: `ios/Runner/GoogleService-Info.plist`

## Firebase Services to Enable

In Firebase Console:

1. **Authentication**
   - Go to Authentication → Sign-in method
   - Enable "Email/Password"

2. **Firestore Database**
   - Go to Firestore Database
   - Click "Create database"
   - Start in production mode
   - Choose a location

## Google Maps API Key

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Enable "Maps SDK for Android"
3. Create an API key
4. Open `android/app/src/main/AndroidManifest.xml`
5. Replace `YOUR_GOOGLE_MAPS_API_KEY_HERE` with your actual API key

## Test the Setup

1. Run `flutter pub get`
2. Run `flutter run`
3. Sign up with `admin@admin.com` to access admin features
4. Create a test parking lot
5. Sign up with a regular email to test user features
