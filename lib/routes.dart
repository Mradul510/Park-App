import 'package:flutter/material.dart';
import 'screens/welcome_screen.dart';
import 'screens/login_screen.dart';
import 'screens/register_screen.dart';
import 'screens/home_screen.dart';
import 'screens/admin_dashboard.dart';
import 'screens/booking_screen.dart';
import 'screens/map_screen.dart';
import 'screens/profile_screen.dart';

class AppRoutes {
  static const String welcome = '/';
  static const String login = '/login';
  static const String register = '/register';
  static const String home = '/home';
  static const String adminDashboard = '/admin';
  static const String booking = '/booking';
  static const String map = '/map';
  static const String profile = '/profile';

  static Map<String, WidgetBuilder> routes = {
    welcome: (context) => const WelcomeScreen(),
    login: (context) => const LoginScreen(),
    register: (context) => const RegisterScreen(),
    home: (context) => const HomeScreen(),
    adminDashboard: (context) => const AdminDashboard(),
    booking: (context) => const BookingScreen(),
    map: (context) => const MapScreen(),
    profile: (context) => const ProfileScreen(),
  };
}
