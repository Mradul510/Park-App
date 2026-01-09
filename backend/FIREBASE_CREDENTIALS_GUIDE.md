# How to Get Firebase Service Account Key

## Option 1: Download from Firebase Console (Recommended)

1. Go to [Firebase Console](https://console.firebase.google.com)
2. Select your project: **parkingapp-b39f5**
3. Click the ⚙️ (Settings) icon → **Project settings**
4. Go to the **Service accounts** tab
5. Click **Generate new private key**
6. Click **Generate key** - this will download a JSON file
7. Rename it to `serviceAccountKey.json`
8. Move it to: `C:\Users\lordd\Desktop\Flutter_Park\backend\serviceAccountKey.json`

## Option 2: Use Existing Credentials (Temporary)

If you can't access Firebase Console right now, I've created a temporary configuration
that uses your existing google-services.json credentials.

The backend will run with limited functionality until you add the proper service account key.

## What You Need:

Your Firebase Project Details:
- **Project ID**: parkingapp-b39f5
- **Project Number**: 617080148316
- **API Key**: AIzaSyDdtB6vcpq9ugDEI06TXDtLH6yN5JfQWWE

## Next Steps:

1. Download the service account key from Firebase Console
2. Save it as `serviceAccountKey.json` in the backend folder
3. Restart the backend server: `python main.py`
