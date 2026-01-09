import 'dart:convert';
import 'package:http/http.dart' as http;
import 'package:flutter/foundation.dart';
import 'package:image_picker/image_picker.dart';

class AnprService {
  // Use localhost for web, 10.0.2.2 for Android Emulator
  static const String _baseUrl = kIsWeb 
      ? 'http://127.0.0.1:5000' 
      : 'http://10.0.2.2:5000';

  Future<Map<String, dynamic>> detectPlate(XFile imageFile) async {
    final uri = Uri.parse('$_baseUrl/api/anpr/detect');
    
    final request = http.MultipartRequest('POST', uri);
    
    // For web, use bytes; for native, use path
    if (kIsWeb) {
      final bytes = await imageFile.readAsBytes();
      request.files.add(http.MultipartFile.fromBytes(
        'image',
        bytes,
        filename: imageFile.name,
      ));
    } else {
      request.files.add(await http.MultipartFile.fromPath(
        'image',
        imageFile.path,
      ));
    }

    try {
      final streamedResponse = await request.send();
      final response = await http.Response.fromStream(streamedResponse);

      if (response.statusCode == 200) {
        return json.decode(response.body) as Map<String, dynamic>;
      } else {
        throw Exception('Failed to detect plate: ${response.statusCode}');
      }
    } catch (e) {
      throw Exception('Error connecting to scanner service: $e');
    }
  }
}
