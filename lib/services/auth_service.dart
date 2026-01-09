import 'package:firebase_auth/firebase_auth.dart';
import 'package:google_sign_in/google_sign_in.dart';
import 'package:flutter/foundation.dart' show kIsWeb;
import '../models/app_user.dart';
import 'firestore_service.dart';

class AuthService {
  final FirebaseAuth _auth = FirebaseAuth.instance;
  final FirestoreService _firestoreService = FirestoreService();
  // Conditionally create an instance for mobile, as it's not used for web sign-in popup flow.
  final GoogleSignIn? _googleSignIn = kIsWeb ? null : GoogleSignIn.instance;

  // Get current user
  User? get currentUser => _auth.currentUser;

  // Get user stream
  Stream<User?> get authStateChanges => _auth.authStateChanges();

  // Sign in with email and password
  Future<UserCredential> signInWithEmail({
    required String email,
    required String password,
  }) async {
    try {
      UserCredential userCredential = await _auth.signInWithEmailAndPassword(
        email: email,
        password: password,
      );
      return userCredential;
    } on FirebaseAuthException catch (e) {
      throw _handleAuthException(e);
    } catch (e) {
      throw Exception('An unexpected error occurred: $e');
    }
  }

  // Sign up with email and password
  Future<UserCredential> signUpWithEmail({
    required String email,
    required String password,
    required String firstName,
    required String lastName,
    required String phone,
  }) async {
    try {
      UserCredential userCredential =
          await _auth.createUserWithEmailAndPassword(
        email: email,
        password: password,
      );

      // Create a new user object
      final newUser = AppUser(
        id: userCredential.user!.uid,
        firstName: firstName,
        lastName: lastName,
        email: email,
        phone: phone,
      );

      // Save the user to Firestore
      await _firestoreService.addUser(newUser);

      return userCredential;
    } on FirebaseAuthException catch (e) {
      throw _handleAuthException(e);
    } catch (e) {
      throw Exception('An unexpected error occurred: $e');
    }
  }

  // Sign in with Google
  Future<UserCredential?> signInWithGoogle() async {
    try {
      UserCredential? userCredential;

      if (kIsWeb) {
        // For web, use signInWithPopup which is the recommended way.
        final GoogleAuthProvider googleProvider = GoogleAuthProvider();
        userCredential = await _auth.signInWithPopup(googleProvider);
      } else {
        // For mobile, use the google_sign_in package.
        GoogleSignInAccount? googleUser;
        try {
          googleUser = await _googleSignIn?.authenticate();
        } on GoogleSignInException catch (e) {
          if (e.code == GoogleSignInExceptionCode.canceled || e.code == GoogleSignInExceptionCode.interrupted) {
            return null;
          }
          throw Exception('Google sign-in failed: $e');
        }

        if (googleUser == null) {
          return null;
        }

        final GoogleSignInAuthentication googleAuth = googleUser.authentication;
        final AuthCredential credential = GoogleAuthProvider.credential(
          idToken: googleAuth.idToken,
        );
        userCredential = await _auth.signInWithCredential(credential);
      }

      final user = userCredential.user;
      if (user != null) {
        final appUser = await _firestoreService.getUser(user.uid);
        if (appUser == null) {
          // User is new, create a document in Firestore
          final nameParts = user.displayName?.split(' ') ?? [];
          final firstName = nameParts.isNotEmpty ? nameParts.first : '';
          final lastName = nameParts.length > 1 ? nameParts.sublist(1).join(' ') : '';

          final newUser = AppUser(
            id: user.uid,
            firstName: firstName,
            lastName: lastName,
            email: user.email ?? '',
            phone: user.phoneNumber ?? '', // Often empty
          );
          await _firestoreService.addUser(newUser);
        }
      }

      return userCredential;
    } catch (e) {
      if (e.toString().contains('cancelled')) {
        return null;
      }
      throw Exception('Google sign-in failed: $e');
    }
  }

  // Sign out
  Future<void> signOut() async {
    try {
      await _auth.signOut();
      // Also sign out from Google on mobile.
      if (!kIsWeb) {
        await _googleSignIn?.signOut();
      }
    } catch (e) {
      throw Exception('Failed to sign out: $e');
    }
  }

  // Check if user is admin
  bool isAdmin(String email) {
    return email.contains('@admin.com');
  }

  // Handle Firebase Auth exceptions
  String _handleAuthException(FirebaseAuthException e) {
    switch (e.code) {
      case 'user-not-found':
        return 'No user found with this email.';
      case 'wrong-password':
        return 'Incorrect password.';
      case 'email-already-in-use':
        return 'An account already exists with this email.';
      case 'weak-password':
        return 'Password is too weak.';
      case 'invalid-email':
        return 'Invalid email address.';
      default:
        return 'Authentication error: ${e.message ?? e.code}';
    }
  }
}
