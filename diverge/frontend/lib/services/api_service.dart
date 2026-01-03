import 'dart:convert';
import 'package:http/http.dart' as http;
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import '../models/models.dart';

class ApiService {
  // Use localhost for Android emulator (10.0.2.2) or local IP for real device.
  // For Linux desktop (which the user is on), localhost is fine.
  static const String baseUrl = 'http://127.0.0.1:8000/api'; 
  final _storage = const FlutterSecureStorage();

  Future<String?> getToken() async {
    return await _storage.read(key: 'access_token');
  }

  Future<Map<String, String>> _getHeaders() async {
    final token = await getToken();
    return {
      'Content-Type': 'application/json',
      if (token != null) 'Authorization': 'Bearer $token',
    };
  }

  Future<void> register(String username, String password, String email) async {
    final response = await http.post(
      Uri.parse('$baseUrl/auth/register/'),
      body: {'username': username, 'password': password, 'email': email},
    );

    if (response.statusCode != 201) {
      throw Exception('Failed to register: ${response.body}');
    }
  }

  Future<dynamic> login(String username, String password) async {
    final response = await http.post(
      Uri.parse('$baseUrl/auth/token/'),
      body: {'username': username, 'password': password},
    );

    if (response.statusCode == 200) {
      final data = json.decode(response.body);
      await _storage.write(key: 'access_token', value: data['access']);
      await _storage.write(key: 'refresh_token', value: data['refresh']);
      return data;
    } else {
      throw Exception('Failed to login: ${response.body}');
    }
  }

  Future<User> getProfile() async {
    final response = await http.get(
      Uri.parse('$baseUrl/auth/profile/'),
      headers: await _getHeaders(),
    );

    if (response.statusCode == 200) {
      return User.fromJson(json.decode(response.body));
    } else {
      throw Exception('Failed to load profile');
    }
  }

  Future<List<Trip>> getTrips() async {
    final response = await http.get(
      Uri.parse('$baseUrl/trips/'),
      headers: await _getHeaders(),
    );

    if (response.statusCode == 200) {
      final List results = json.decode(response.body); // Should be a list directly from ViewSet? Or paginated?
      // DRF ViewSet usually returns list if no pagination, or {count, next, results} if paginated.
      // Assuming Defaults (PageNumberPagination is default in DRF usually, check settings).
      // We didn't set pagination in settings.py, so default is None (list).
      return results.map((e) => Trip.fromJson(e)).toList();
    } else {
      throw Exception('Failed to load trips');
    }
  }

  Future<Trip> createTrip(Map<String, dynamic> tripData) async {
    final response = await http.post(
      Uri.parse('$baseUrl/trips/'),
      headers: await _getHeaders(),
      body: json.encode(tripData),
    );

    if (response.statusCode == 201) {
      return Trip.fromJson(json.decode(response.body));
    } else {
      throw Exception('Failed to create trip: ${response.body}');
    }
  }

  Future<void> addCollaborator(int tripId, String username) async {
    final response = await http.post(
      Uri.parse('$baseUrl/trips/$tripId/add-collaborator/'),
      headers: await _getHeaders(),
      body: json.encode({'username': username, 'role': 'editor'}), // Default to editor for MVP
    );

    if (response.statusCode != 200) {
      throw Exception('Failed to add collaborator: ${response.body}');
    }
  }

  Future<List<Trip>> getPublicTrips() async {
    // For MVP, we filter strictly on client or if backend supports it.
    // Let's assume backend ViewSet returns public trips too (it does in get_queryset Q(is_public=True))
    // But we might want a specific "Community" endpoint or query param. 
    // The current ViewSet returns mixed list.
    // Let's rely on standard list for now, or add a query param '?public=true' if we changed ViewSet.
    // Actually our ViewSet logic: Q(owner=user) | Q(collaborators...) | Q(is_public=True)
    // So getTrips() returns everything. Ideally we separate "My Trips" vs "Community".
    // For MVP, let's just filter locally or fetch all.
    // Ideally backend should have filter.
    final response = await http.get(
      Uri.parse('$baseUrl/trips/?ordering=-copy_count'), // Sort by popularity
      headers: await _getHeaders(),
    );
     if (response.statusCode == 200) {
      final List results = json.decode(response.body);
      return results.map((e) => Trip.fromJson(e)).toList();
    } else {
      throw Exception('Failed to load trips');
    }
  }
  
  // Analytics
  Future<Map<String, dynamic>> getAnalytics() async {
     final response = await http.get(
      Uri.parse('$baseUrl/analytics/trip-stats/'),
      headers: await _getHeaders(),
    );
    if (response.statusCode == 200) {
      return json.decode(response.body);
    } else {
       throw Exception('Failed to load analytics');
    }
  }
  
  Future<void> logout() async {
    await _storage.deleteAll();
  }
}
