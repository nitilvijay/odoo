import 'package:flutter/material.dart';
import '../services/api_service.dart';
import '../models/models.dart';

class CollaboratorsScreen extends StatefulWidget {
  final Trip trip;
  const CollaboratorsScreen({super.key, required this.trip});

  @override
  State<CollaboratorsScreen> createState() => _CollaboratorsScreenState();
}

class _CollaboratorsScreenState extends State<CollaboratorsScreen> {
  final _usernameController = TextEditingController();
  bool _isLoading = false;

  Future<void> _addCollaborator() async {
    if (_usernameController.text.isEmpty) return;
    
    setState(() => _isLoading = true);
    try {
      final api = ApiService();
      await api.addCollaborator(widget.trip.id, _usernameController.text);
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Collaborator added!')),
        );
        _usernameController.clear();
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Error: $e')),
        );
      }
    } finally {
      if (mounted) setState(() => _isLoading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Manage Collaborators')),
      body: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          children: [
            const Text('Add a collaborator to this trip:'),
            const SizedBox(height: 16),
            Row(
              children: [
                Expanded(
                  child: TextField(
                    controller: _usernameController,
                    decoration: const InputDecoration(
                      labelText: 'Username',
                      hintText: 'Enter username to add',
                    ),
                  ),
                ),
                const SizedBox(width: 8),
                _isLoading 
                  ? const CircularProgressIndicator() 
                  : IconButton(
                      icon: const Icon(Icons.person_add),
                      onPressed: _addCollaborator,
                    ),
              ],
            ),
            const SizedBox(height: 32),
            const Text('Current Collaborators list not implemented in MVP model serialization yet.', style: TextStyle(fontStyle: FontStyle.italic)),
          ],
        ),
      ),
    );
  }
}
