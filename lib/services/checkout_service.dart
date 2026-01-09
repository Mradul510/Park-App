import '../models/parking_slot.dart';
import '../models/parking_lot.dart';

class CheckoutService {
  // Calculate parking fee
  double calculateFee({
    required DateTime entryTime,
    required DateTime exitTime,
    required double hourlyRate,
  }) {
    final duration = exitTime.difference(entryTime);
    final hours = duration.inMinutes / 60;
    return hours * hourlyRate;
  }

  // Format duration
  String formatDuration(Duration duration) {
    final hours = duration.inHours;
    final minutes = duration.inMinutes % 60;
    return '${hours}h ${minutes}m';
  }

  // Generate receipt data
  Map<String, dynamic> generateReceipt({
    required ParkingSlot slot,
    required ParkingLot lot,
    required DateTime exitTime,
  }) {
    if (slot.entryTime == null) {
      throw Exception('Entry time not found');
    }

    final duration = exitTime.difference(slot.entryTime!);
    final fee = calculateFee(
      entryTime: slot.entryTime!,
      exitTime: exitTime,
      hourlyRate: lot.hourlyRate,
    );

    return {
      'lotName': lot.name,
      'lotAddress': lot.address,
      'slotNumber': slot.slotNumber,
      'slotType': slot.type,
      'entryTime': slot.entryTime,
      'exitTime': exitTime,
      'duration': formatDuration(duration),
      'hourlyRate': lot.hourlyRate,
      'totalFee': fee,
    };
  }
}
