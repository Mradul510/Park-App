class ParkingSlot {
  final String id;
  final String lotId;
  final String slotNumber;
  final bool isOccupied;
  final String type; // Compact or SUV
  final String? currentUserId;
  final DateTime? entryTime;

  ParkingSlot({
    required this.id,
    required this.lotId,
    required this.slotNumber,
    required this.isOccupied,
    required this.type,
    this.currentUserId,
    this.entryTime,
  });

  // Convert to JSON for Firestore
  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'lotId': lotId,
      'slotNumber': slotNumber,
      'isOccupied': isOccupied,
      'type': type,
      'currentUserId': currentUserId,
      'entryTime': entryTime?.toIso8601String(),
    };
  }

  // Create from Firestore document
  factory ParkingSlot.fromJson(Map<String, dynamic> json) {
    return ParkingSlot(
      id: json['id'] as String? ?? '',
      lotId: json['lotId'] as String? ?? '',
      slotNumber: json['slotNumber'] as String? ?? '',
      isOccupied: json['isOccupied'] as bool? ?? false,
      type: json['type'] as String? ?? 'Compact',
      currentUserId: json['currentUserId'] as String?,
      entryTime: json['entryTime'] != null
          ? DateTime.parse(json['entryTime'] as String)
          : null,
    );
  }

  // Create a copy with updated fields
  ParkingSlot copyWith({
    String? id,
    String? lotId,
    String? slotNumber,
    bool? isOccupied,
    String? type,
    String? currentUserId,
    DateTime? entryTime,
  }) {
    return ParkingSlot(
      id: id ?? this.id,
      lotId: lotId ?? this.lotId,
      slotNumber: slotNumber ?? this.slotNumber,
      isOccupied: isOccupied ?? this.isOccupied,
      type: type ?? this.type,
      currentUserId: currentUserId ?? this.currentUserId,
      entryTime: entryTime ?? this.entryTime,
    );
  }
}
