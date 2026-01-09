class AppUser {
  final String id;
  final String firstName;
  final String lastName;
  final String email;
  final String phone;

  AppUser({
    required this.id,
    required this.firstName,
    required this.lastName,
    required this.email,
    required this.phone,
  });

  // Convert a user object into a map
  Map<String, dynamic> toJson() => {
        'id': id,
        'firstName': firstName,
        'lastName': lastName,
        'email': email,
        'phone': phone,
      };

  // Create a user object from a map
  static AppUser fromJson(Map<String, dynamic> json) => AppUser(
        id: json['id'] ?? '',
        firstName: json['firstName'] ?? '',
        lastName: json['lastName'] ?? '',
        email: json['email'] ?? '',
        phone: json['phone'] ?? '',
      );
}
