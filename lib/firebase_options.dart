// File generated from google-services.json
import 'package:firebase_core/firebase_core.dart' show FirebaseOptions;
import 'package:flutter/foundation.dart'
    show defaultTargetPlatform, kIsWeb, TargetPlatform;

/// Default [FirebaseOptions] for use with your Firebase apps.
class DefaultFirebaseOptions {
  static FirebaseOptions get currentPlatform {
    if (kIsWeb) {
      return web;
    }
    switch (defaultTargetPlatform) {
      case TargetPlatform.android:
        return android;
      case TargetPlatform.iOS:
        throw UnsupportedError(
          'DefaultFirebaseOptions have not been configured for iOS',
        );
      default:
        throw UnsupportedError(
          'DefaultFirebaseOptions are not supported for this platform.',
        );
    }
  }

  // Web configuration
  static const FirebaseOptions web = FirebaseOptions(
    apiKey: 'AIzaSyDdtB6vcpq9ugDEI06TXDtLH6yN5JfQWWE',
    appId: '1:617080148316:web:590d9d0255b04235897199',
    messagingSenderId: '617080148316',
    projectId: 'parkingapp-b39f5',
    authDomain: 'parkingapp-b39f5.firebaseapp.com',
    storageBucket: 'parkingapp-b39f5.firebasestorage.app',
  );

  // Android configuration
  static const FirebaseOptions android = FirebaseOptions(
    apiKey: 'AIzaSyDdtB6vcpq9ugDEI06TXDtLH6yN5JfQWWE',
    appId: '1:617080148316:android:590d9d0255b04235897199',
    messagingSenderId: '617080148316',
    projectId: 'parkingapp-b39f5',
    storageBucket: 'parkingapp-b39f5.firebasestorage.app',
  );
}
