import 'package:flutter/material.dart';
import '../services/api_service.dart';
import '../models/models.dart';
import 'trip_details_screen.dart';

class CommunityScreen extends StatefulWidget {
  const CommunityScreen({super.key});

  @override
  State<CommunityScreen> createState() => _CommunityScreenState();
}

class _CommunityScreenState extends State<CommunityScreen> {
  final ApiService _api = ApiService();
  late Future<List<Trip>> _tripsFuture;

  @override
  void initState() {
    super.initState();
    _tripsFuture = _api.getPublicTrips();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Community Trips')),
      body: FutureBuilder<List<Trip>>(
        future: _tripsFuture,
        builder: (context, snapshot) {
          if (snapshot.connectionState == ConnectionState.waiting) {
            return const Center(child: CircularProgressIndicator());
          } else if (snapshot.hasError) {
            return Center(child: Text('Error: ${snapshot.error}'));
          }

          final trips = snapshot.data ?? [];
          return ListView.builder(
            itemCount: trips.length,
            itemBuilder: (context, index) {
              final trip = trips[index];
              return Card(
                margin: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
                child: ListTile(
                  leading: const Icon(Icons.public, color: Colors.blue),
                  title: Text(trip.title),
                  subtitle: Text('Budget: ${trip.budget} ${trip.currency} • ${trip.copyCount} Forks'),
                  trailing: IconButton(
                    icon: const Icon(Icons.copy),
                    onPressed: () {
                      // Logic to fork would go here (call api.forkTrip)
                      ScaffoldMessenger.of(context).showSnackBar(
                         const SnackBar(content: Text('Forking not implemented in MVP UI yet')),
                      );
                    },
                  ),
                  onTap: () {
                    Navigator.push(
                      context, 
                      MaterialPageRoute(builder: (_) => TripDetailsScreen(trip: trip)),
                    );
                  },
                ),
              );
            },
          );
        },
      ),
    );
  }
}
