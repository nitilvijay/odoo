class User {
  final int id;
  final String username;
  final String email;
  final String? firstName;
  final String? lastName;

  User({required this.id, required this.username, required this.email, this.firstName, this.lastName});

  factory User.fromJson(Map<String, dynamic> json) {
    return User(
      id: json['id'],
      username: json['username'],
      email: json['email'] ?? '',
      firstName: json['first_name'],
      lastName: json['last_name'],
    );
  }
}

class Trip {
  final int id;
  final String title;
  final String? description;
  final String startDate; // Keep as string for MVP or parse DateTime
  final String endDate;
  final String budget;
  final String currency;
  final String status; // Derived on backend, but good to have
  final int copyCount;

  Trip({
    required this.id,
    required this.title,
    this.description,
    required this.startDate,
    required this.endDate,
    required this.budget,
    required this.currency,
    this.status = 'upcoming',
    this.copyCount = 0,
  });

  factory Trip.fromJson(Map<String, dynamic> json) {
    return Trip(
      id: json['id'],
      title: json['title'],
      description: json['description'],
      startDate: json['start_date'],
      endDate: json['end_date'],
      budget: json['budget'],
      currency: json['currency'],
      status: json['status'] ?? 'upcoming', // API might not send it if not in serializer
      copyCount: json['copy_count'] ?? 0,
    );
  }
}
