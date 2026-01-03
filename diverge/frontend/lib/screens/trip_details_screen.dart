import 'package:flutter/material.dart';
import '../models/models.dart';
import 'package:intl/intl.dart';

import '../widgets/calendar_view.dart';
import '../widgets/map_view.dart';
import 'collaborators_screen.dart';

class TripDetailsScreen extends StatefulWidget {
  final Trip trip;
  const TripDetailsScreen({super.key, required this.trip});

  @override
  State<TripDetailsScreen> createState() => _TripDetailsScreenState();
}

class _TripDetailsScreenState extends State<TripDetailsScreen> with SingleTickerProviderStateMixin {
  late TabController _tabController;

  @override
  void initState() {
    super.initState();
    _tabController = TabController(length: 3, vsync: this);
  }

  @override
  void dispose() {
    _tabController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(widget.trip.title),
        actions: [
          IconButton(
            icon: const Icon(Icons.group_add),
            onPressed: () {
               Navigator.push(
                context, 
                MaterialPageRoute(builder: (_) => CollaboratorsScreen(trip: widget.trip)),
              );
            },
          ),
        ],
        bottom: TabBar(
          controller: _tabController,
          tabs: const [
            Tab(icon: Icon(Icons.list), text: 'Itinerary'),
            Tab(icon: Icon(Icons.calendar_month), text: 'Calendar'),
            Tab(icon: Icon(Icons.map), text: 'Map'),
          ],
        ),
      ),
      body: Column(
        children: [
          _buildBudgetHeader(context),
          Expanded(
            child: TabBarView(
              controller: _tabController,
              children: [
                _buildItineraryList(),
                const CalendarView(),
                const MapView(),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildBudgetHeader(BuildContext context) {
    // Mock budget calculation for MVP (since API doesn't return used budget yet)
    final double totalBudget = double.tryParse(widget.trip.budget) ?? 0;
    const double usedBudget = 0; // TODO: Sum from activities
    final double percent = totalBudget > 0 ? (usedBudget / totalBudget) : 0;

    return Container(
      padding: const EdgeInsets.all(16),
      color: Theme.of(context).primaryColor.withOpacity(0.05),
      child: Column(
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
               Text('Budget Usage', style: Theme.of(context).textTheme.titleMedium),
               Text('${usedBudget.toStringAsFixed(0)} / ${widget.trip.budget} ${widget.trip.currency}',
                 style: const TextStyle(fontWeight: FontWeight.bold),
               ),
            ],
          ),
          const SizedBox(height: 8),
          LinearProgressIndicator(
            value: percent,
            backgroundColor: Colors.grey.shade300,
            color: percent > 1.0 ? Colors.red : (percent > 0.8 ? Colors.orange : Colors.green),
            minHeight: 8,
            borderRadius: BorderRadius.circular(4),
          ),
        ],
      ),
    );
  }

  Widget _buildItineraryList() {
    return ListView(
      children: const [
        ListTile(title: Text("Itinerary items will appear here")),
      ],
    );
  }
}
