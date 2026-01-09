import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:firebase_core/firebase_core.dart';
import '../models/app_user.dart';
import '../models/parking_lot.dart';
import '../models/parking_slot.dart';

class FirestoreService {
  final FirebaseFirestore _firestore = FirebaseFirestore.instance;

  // Collection references
  CollectionReference get parkingLotsCollection =>
      _firestore.collection('parking_lots');
  CollectionReference get usersCollection => _firestore.collection('users');

  // Helper to check if we should use mock data
  bool get _useMockData => Firebase.apps.isEmpty;

  // Create a new user document
  Future<void> addUser(AppUser user) async {
    if (_useMockData) return;
    try {
      await usersCollection.doc(user.id).set(user.toJson());
    } catch (e, stackTrace) {
      Error.throwWithStackTrace(Exception('Failed to add user: $e'), stackTrace);
    }
  }

  // Get a user document
  Future<AppUser?> getUser(String userId) async {
    if (_useMockData) return null;
    try {
      final doc = await usersCollection.doc(userId).get();
      if (doc.exists) {
        return AppUser.fromJson(doc.data() as Map<String, dynamic>);
      }
      return null;
    } catch (e, stackTrace) {
      Error.throwWithStackTrace(Exception('Failed to get user: $e'), stackTrace);
    }
  }

  // Add a parking lot
  Future<void> addParkingLot(ParkingLot lot) async {
    if (_useMockData) return; // Do nothing in demo mode
    try {
      await parkingLotsCollection.doc(lot.id).set(lot.toJson());
    } catch (e, stackTrace) {
      Error.throwWithStackTrace(Exception('Failed to add parking lot: $e'), stackTrace);
    }
  }

  // Add slots to a parking lot
  Future<void> addSlotsToLot(String lotId, int numberOfSlots) async {
    if (_useMockData) return;
    try {
      final slotsCollection =
          parkingLotsCollection.doc(lotId).collection('slots');

      final batch = _firestore.batch();

      for (int i = 0; i < numberOfSlots; i++) {
        // Generate slot number (A1, A2, ..., A10 or B1, B2, etc.)
        final row = String.fromCharCode(65 + (i ~/ 10)); // A, B, C...
        final number = (i % 10) + 1;
        final slotNumber = '$row$number';

        // Alternate between Compact and SUV
        final type = i % 2 == 0 ? 'Compact' : 'SUV';

        final slotId = '${lotId}_slot_$i';
        final slot = ParkingSlot(
          id: slotId,
          lotId: lotId,
          slotNumber: slotNumber,
          isOccupied: false,
          type: type,
        );

        batch.set(slotsCollection.doc(slotId), slot.toJson());
      }

      await batch.commit();
    } catch (e, stackTrace) {
      Error.throwWithStackTrace(Exception('Failed to add slots: $e'), stackTrace);
    }
  }

  // Get all parking lots
  Stream<List<ParkingLot>> getParkingLots() {
    if (_useMockData) {
      return Stream.value([
        ParkingLot(
          id: 'mock_lot_1',
          name: 'Grand Plaza Mall',
          address: '123 Fashion Ave, New York, NY',
          hourlyRate: 5.0,
          latitude: 40.7128,
          longitude: -74.0060,
        ),
        ParkingLot(
          id: 'mock_lot_2',
          name: 'Central Station Parking',
          address: '456 Transit Blvd, New York, NY',
          hourlyRate: 3.5,
          latitude: 40.7580,
          longitude: -73.9855,
        ),
        ParkingLot(
          id: 'mock_lot_3',
          name: 'Tech Park Garage',
          address: '789 Innovation Dr, San Francisco, CA',
          hourlyRate: 8.0,
          latitude: 37.7749,
          longitude: -122.4194,
        ),
      ]);
    }
    return parkingLotsCollection.snapshots().map((snapshot) {
      return snapshot.docs.map((doc) {
        return ParkingLot.fromJson(doc.data() as Map<String, dynamic>);
      }).toList();
    });
  }

  // Get a specific parking lot
  Future<ParkingLot?> getParkingLot(String lotId) async {
    if (_useMockData) {
      if (lotId == 'mock_lot_1') {
        return ParkingLot(
          id: 'mock_lot_1',
          name: 'Grand Plaza Mall',
          address: '123 Fashion Ave, New York, NY',
          hourlyRate: 5.0,
          latitude: 40.7128,
          longitude: -74.0060,
        );
      }
      return null;
    }
    try {
      final doc = await parkingLotsCollection.doc(lotId).get();
      if (doc.exists) {
        return ParkingLot.fromJson(doc.data() as Map<String, dynamic>);
      }
      return null;
    } catch (e, stackTrace) {
      Error.throwWithStackTrace(Exception('Failed to get parking lot: $e'), stackTrace);
    }
  }

  // Get slots for a parking lot
  Stream<List<ParkingSlot>> getSlots(String lotId) {
    if (_useMockData) {
      // Generate mock slots
      final List<ParkingSlot> mockSlots = List.generate(30, (index) {
        final row = String.fromCharCode(65 + (index ~/ 10));
        final number = (index % 10) + 1;
        final isOccupied = index % 3 == 0; // Every 3rd slot occupied
        return ParkingSlot(
          id: '${lotId}_slot_$index',
          lotId: lotId,
          slotNumber: '$row$number',
          isOccupied: isOccupied,
          type: index % 2 == 0 ? 'Compact' : 'SUV',
          entryTime: isOccupied
              ? DateTime.now().subtract(Duration(minutes: index * 15))
              : null,
        );
      });
      return Stream.value(mockSlots);
    }
    return parkingLotsCollection.doc(lotId).collection('slots').snapshots().map(
      (snapshot) {
        return snapshot.docs.map((doc) {
          return ParkingSlot.fromJson(doc.data());
        }).toList();
      },
    );
  }

  // Book a slot using transaction
  Future<void> bookSlot({
    required String lotId,
    required String slotId,
    required String userId,
  }) async {
    if (_useMockData) {
      await Future.delayed(
        const Duration(seconds: 1),
      ); // Simulate network delay
      return;
    }
    final slotRef =
        parkingLotsCollection.doc(lotId).collection('slots').doc(slotId);

    try {
      await _firestore.runTransaction((transaction) async {
        final slotDoc = await transaction.get(slotRef);

        if (!slotDoc.exists) {
          throw Exception('Slot does not exist');
        }

        final slot = ParkingSlot.fromJson(slotDoc.data()!);

        if (slot.isOccupied) {
          throw Exception('Slot is already occupied');
        }

        // Update slot to occupied
        transaction.update(slotRef, {
          'isOccupied': true,
          'currentUserId': userId,
          'entryTime': DateTime.now().toIso8601String(),
        });
      });
    } catch (e, stackTrace) {
      Error.throwWithStackTrace(Exception('Failed to book slot: $e'), stackTrace);
    }
  }

  // Release a slot (checkout)
  Future<void> releaseSlot({
    required String lotId,
    required String slotId,
  }) async {
    if (_useMockData) {
      await Future.delayed(const Duration(seconds: 1));
      return;
    }
    try {
      final slotRef =
          parkingLotsCollection.doc(lotId).collection('slots').doc(slotId);

      await slotRef.update({
        'isOccupied': false,
        'currentUserId': null,
        'entryTime': null,
      });
    } catch (e, stackTrace) {
      Error.throwWithStackTrace(Exception('Failed to release slot: $e'), stackTrace);
    }
  }

  // Get a specific slot
  Future<ParkingSlot?> getSlot(String lotId, String slotId) async {
    if (_useMockData) return null;
    try {
      final doc = await parkingLotsCollection
          .doc(lotId)
          .collection('slots')
          .doc(slotId)
          .get();

      if (doc.exists) {
        return ParkingSlot.fromJson(doc.data()!);
      }
      return null;
    } catch (e, stackTrace) {
      Error.throwWithStackTrace(Exception('Failed to get slot: $e'), stackTrace);
    }
  }
}
