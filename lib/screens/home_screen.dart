import 'package:flutter/material.dart';
import 'package:google_maps_flutter/google_maps_flutter.dart';
// import '../services/firestore_service.dart'; // Unused
// import '../services/auth_service.dart'; // Unused
// import '../models/parking_lot.dart'; // Unused
// import '../routes.dart'; // Unused
import 'profile_screen.dart';
import 'package:image_picker/image_picker.dart';
import '../services/anpr_service.dart';
import 'dart:async';

class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  // final FirestoreService _firestoreService = FirestoreService();
  // final AuthService _authService = AuthService(); // Unused // Used in build method now (wait, no I removed _showMenu, is it used elsewhere? Let's check. Ah, I removed _showMenu. Is _authService used elsewhere? No. I should remove it too.)

  // GoogleMapController? _mapController; // Unused
  Set<Marker> _markers = {};

  // Bhopal, India coordinates
  static const LatLng _bhopalCenter = LatLng(23.2599, 77.4126);
  LatLng? _currentLocation;

  bool _showMap = true;
  int _currentIndex = 0;
  bool _isScannerLoading = false;
  final AnprService _anprService = AnprService();

  // Real parking locations in Bhopal
  final List<Map<String, dynamic>> _bhopalParkingLots = [
    {
      'name': 'DB City Mall Parking',
      'address': 'Zone-1, Maharana Pratap Nagar, Bhopal',
      'lat': 23.2156,
      'lng': 77.4305,
      'rate': 20.0,
      'slots': 150,
    },
    {
      'name': 'New Market Parking',
      'address': 'New Market Area, Bhopal',
      'lat': 23.2599,
      'lng': 77.4126,
      'rate': 15.0,
      'slots': 80,
    },
    {
      'name': 'Bittan Market Parking',
      'address': 'Bittan Market, Bhopal',
      'lat': 23.2637,
      'lng': 77.4025,
      'rate': 10.0,
      'slots': 60,
    },
    {
      'name': 'MP Nagar Parking',
      'address': 'MP Nagar Zone-2, Bhopal',
      'lat': 23.2324,
      'lng': 77.4378,
      'rate': 25.0,
      'slots': 120,
    },
    {
      'name': 'Arera Hills Parking',
      'address': 'Arera Hills, Bhopal',
      'lat': 23.2156,
      'lng': 77.4477,
      'rate': 30.0,
      'slots': 100,
    },
    {
      'name': 'Habibganj Station Parking',
      'address': 'Habibganj Railway Station, Bhopal',
      'lat': 23.2285,
      'lng': 77.4385,
      'rate': 15.0,
      'slots': 200,
    },
    {
      'name': 'Boat Club Parking',
      'address': 'Boat Club Road, Bhopal',
      'lat': 23.2444,
      'lng': 77.4088,
      'rate': 20.0,
      'slots': 90,
    },
    {
      'name': 'TT Nagar Parking',
      'address': 'TT Nagar, Bhopal',
      'lat': 23.2443,
      'lng': 77.3910,
      'rate': 18.0,
      'slots': 70,
    },
  ];

  @override
  void initState() {
    super.initState();
    _getCurrentLocation();
    _createMarkers();
  }

  Future<void> _getCurrentLocation() async {
    // Simulate getting current location (in production, use geolocator package)
    setState(() {
      _currentLocation = const LatLng(2.32599, 77.4126);
    });
  }

  void _createMarkers() {
    Set<Marker> markers = {};

    // Add parking lot markers
    for (int i = 0; i < _bhopalParkingLots.length; i++) {
      final lot = _bhopalParkingLots[i];
      markers.add(
        Marker(
          markerId: MarkerId('parking_$i'),
          position: LatLng(lot['lat'], lot['lng']),
          icon:
              BitmapDescriptor.defaultMarkerWithHue(BitmapDescriptor.hueOrange),
          infoWindow: InfoWindow(
            title: lot['name'],
            snippet: '\u20b9${lot['rate']}/hr \u2022 ${lot['slots']} slots',
            onTap: () => _showParkingDetails(lot),
          ),
        ),
      );
    }

    // Add user location marker
    if (_currentLocation != null) {
      markers.add(
        Marker(
          markerId: const MarkerId('current_location'),
          position: _currentLocation!,
          icon: BitmapDescriptor.defaultMarkerWithHue(BitmapDescriptor.hueBlue),
          infoWindow: const InfoWindow(title: 'Your Location'),
        ),
      );
    }

    setState(() {
      _markers = markers;
    });
  }

  void _showParkingDetails(Map<String, dynamic> lot) {
    showModalBottomSheet(
      context: context,
      backgroundColor: Colors.transparent,
      builder: (context) => Container(
        decoration: const BoxDecoration(
          color: Colors.white,
          borderRadius: BorderRadius.vertical(top: Radius.circular(20)),
        ),
        padding: const EdgeInsets.all(20),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              lot['name'],
              style: const TextStyle(
                fontSize: 20,
                fontWeight: FontWeight.bold,
                color: Colors.black87,
              ),
            ),
            const SizedBox(height: 8),
            Row(
              children: [
                const Icon(Icons.location_on, size: 16, color: Colors.black54),
                const SizedBox(width: 4),
                Expanded(
                  child: Text(
                    lot['address'],
                    style: const TextStyle(color: Colors.black54),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 16),
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Text('Rate', style: TextStyle(color: Colors.black54)),
                    Text(
                      '\u20b9${lot['rate']}/hour',
                      style: const TextStyle(
                        fontSize: 18,
                        fontWeight: FontWeight.bold,
                        color: Color(0xFFFF6B6B),
                      ),
                    ),
                  ],
                ),
                Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Text('Available',
                        style: TextStyle(color: Colors.black54)),
                    Text(
                      '${lot['slots']} slots',
                      style: const TextStyle(
                        fontSize: 18,
                        fontWeight: FontWeight.bold,
                        color: Color(0xFF4A7FFF),
                      ),
                    ),
                  ],
                ),
              ],
            ),
            const SizedBox(height: 20),
            SizedBox(
              width: double.infinity,
              child: ElevatedButton(
                onPressed: () {
                  Navigator.pop(context);
                  // Navigate to booking
                },
                style: ElevatedButton.styleFrom(
                  backgroundColor: const Color(0xFF4A7FFF),
                  padding: const EdgeInsets.symmetric(vertical: 16),
                  shape: RoundedRectangleBorder(
                    borderRadius: BorderRadius.circular(12),
                  ),
                ),
                child: const Text('Book Now', style: TextStyle(fontSize: 16)),
              ),
            ),
          ],
        ),
      ),
    );
  }

  Future<void> _scanLicensePlate() async {
    // Show dialog to choose between Camera and Gallery
    final source = await showDialog<ImageSource>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Select Image Source', style: TextStyle(color: Colors.black)),
        backgroundColor: Colors.white,
        content: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            ListTile(
              leading: const Icon(Icons.camera_alt, color: Color(0xFF4A7FFF)),
              title: const Text('Camera', style: TextStyle(color: Colors.black)),
              onTap: () => Navigator.pop(context, ImageSource.camera),
            ),
            ListTile(
              leading: const Icon(Icons.photo_library, color: Color(0xFF4A7FFF)),
              title: const Text('Gallery', style: TextStyle(color: Colors.black)),
              onTap: () => Navigator.pop(context, ImageSource.gallery),
            ),
          ],
        ),
      ),
    );

    if (source == null) return;

    final picker = ImagePicker();
    final pickedFile = await picker.pickImage(source: source);

    if (pickedFile != null) {
      if (mounted) setState(() => _isScannerLoading = true);
      try {
        final result = await _anprService.detectPlate(pickedFile);
        
        if (mounted) {
           setState(() => _isScannerLoading = false);
           if (result['success'] == true) {
             _showPlateDialog(result['plate_number'], result['confidence']);
           } else {
             _showErrorSnackBar(result['error'] ?? 'No plate detected');
           }
        }
      } catch (e) {
        if (mounted) {
          setState(() => _isScannerLoading = false);
          _showErrorSnackBar(e.toString());
        }
      }
    }
  }

  void _showPlateDialog(String plate, dynamic confidence) {
    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('License Plate Detected', style: TextStyle(color: Colors.black)),
        backgroundColor: Colors.white,
        content: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            const Icon(Icons.directions_car, size: 48, color: Color(0xFFD4AF37)),
            const SizedBox(height: 16),
            Text(plate, style: const TextStyle(fontSize: 24, fontWeight: FontWeight.bold, color: Colors.black)),
            Text('Confidence: ${(confidence * 100).toStringAsFixed(1)}%', style: const TextStyle(color: Colors.black54)),
          ],
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: const Text('Close'),
          ),
          ElevatedButton(
            onPressed: () {
               // Book logic to come
               Navigator.pop(context);
               _showErrorSnackBar('Booking for $plate implemented soon!');
            }, 
            child: const Text('Book Now'),
          ),
        ],
      ),
    );
  }

  void _showErrorSnackBar(String message) {
    ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(message), backgroundColor: Colors.red));
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: _buildBody(),
      bottomNavigationBar: _buildBottomNav(),
    );
  }

  Widget _buildBody() {
    switch (_currentIndex) {
      case 0: // Home
        return Container(
          decoration: const BoxDecoration(
            gradient: LinearGradient(
              begin: Alignment.topCenter,
              end: Alignment.bottomCenter,
              colors: [Color(0xFFF5E6D3), Color(0xFFFFFFFF)],
            ),
          ),
          child: SafeArea(
            child: Column(
              children: [
                // Header
                Padding(
                  padding: const EdgeInsets.all(20.0),
                  child: Row(
                    children: [
                      // Scanner Button
                      _isScannerLoading
                          ? const Padding(
                              padding: EdgeInsets.only(right: 12),
                              child: SizedBox(
                                width: 24, 
                                height: 24, 
                                child: CircularProgressIndicator(strokeWidth: 2, color: Color(0xFFD4AF37))
                              ),
                            )
                          : IconButton(
                              icon: const Icon(Icons.qr_code_scanner, color: Colors.black87),
                              onPressed: _scanLicensePlate,
                              padding: const EdgeInsets.only(right: 12),
                              constraints: const BoxConstraints(), // Remove minimum size
                            ),

                      const Icon(Icons.location_on,
                          color: Color(0xFFFF6B6B), size: 28),
                      const SizedBox(width: 8),
                      const Text(
                        'Bhopal, India',
                        style: TextStyle(
                          fontSize: 18,
                          fontWeight: FontWeight.bold,
                          color: Colors.black87,
                        ),
                      ),
                    ],
                  ),
                ),

                // Map or List View
                Expanded(
                  child: _showMap ? _buildMapView() : _buildListView(),
                ),
              ],
            ),
          ),
        );
      case 1: // Map
        return _buildMapView();
      case 2: // Bookings
        return const Center(child: Text("No bookings yet"));
      case 3: // Profile
        return const ProfileScreen();
      default:
        return const Center(child: Text("Page not found"));
    }
  }

  Widget _buildMapView() {
    return Container(
      margin: const EdgeInsets.symmetric(horizontal: 20),
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(20),
        boxShadow: [
          BoxShadow(
            color: Colors.black.withValues(alpha: 0.1),
            blurRadius: 10,
            offset: const Offset(0, 5),
          ),
        ],
      ),
      clipBehavior: Clip.antiAlias,
      child: GoogleMap(
        initialCameraPosition: CameraPosition(
          target: _bhopalCenter,
          zoom: 12.5,
        ),
        markers: _markers,
        myLocationEnabled: true,
        myLocationButtonEnabled: true,
        zoomControlsEnabled: true,
        mapType: MapType.normal,
        onMapCreated: (controller) {
          // _mapController = controller; // Unused
        },
      ),
    );
  }

  Widget _buildListView() {
    return Container(
      decoration: const BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.only(
          topLeft: Radius.circular(30),
          topRight: Radius.circular(30),
        ),
      ),
      child: ListView.builder(
        padding: const EdgeInsets.all(20),
        itemCount: _bhopalParkingLots.length,
        itemBuilder: (context, index) {
          final lot = _bhopalParkingLots[index];
          return _ParkingLotCard(
            name: lot['name'],
            address: lot['address'],
            rate: lot['rate'],
            slots: lot['slots'],
            onTap: () => _showParkingDetails(lot),
          );
        },
      ),
    );
  }

  Widget _buildBottomNav() {
    return Container(
      decoration: BoxDecoration(
        color: Colors.white,
        boxShadow: [
          BoxShadow(
            color: Colors.black.withValues(alpha: 0.1),
            blurRadius: 10,
            offset: const Offset(0, -5),
          ),
        ],
      ),
      child: SafeArea(
        child: Padding(
          padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 12),
          child: Row(
            mainAxisAlignment: MainAxisAlignment.spaceAround,
            children: [
              _NavItem(
                icon: Icons.home,
                label: 'Home',
                isActive: _currentIndex == 0,
                onTap: () {
                  setState(() {
                    _currentIndex = 0;
                  });
                },
              ),
              _NavItem(
                icon: Icons.map_outlined,
                label: 'Map',
                isActive: _currentIndex == 1,
                onTap: () {
                  setState(() {
                    _currentIndex = 1;
                    _showMap = true;
                  });
                },
              ),
              _NavItem(
                icon: Icons.receipt_long_outlined,
                label: 'Bookings',
                isActive: _currentIndex == 2,
                onTap: () {
                  setState(() {
                    _currentIndex = 2;
                  });
                },
              ),
              _NavItem(
                icon: Icons.person_outline,
                label: 'Profile',
                isActive: _currentIndex == 3,
                onTap: () {
                  setState(() {
                    _currentIndex = 3;
                  });
                  // Navigator.pushNamed(context, AppRoutes.profile); // Removed push
                },
              ),
            ],
          ),
        ),
      ),
    );
  }



}

class _ParkingLotCard extends StatelessWidget {
  final String name;
  final String address;
  final double rate;
  final int slots;
  final VoidCallback onTap;

  const _ParkingLotCard({
    required this.name,
    required this.address,
    required this.rate,
    required this.slots,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return Container(
      margin: const EdgeInsets.only(bottom: 16),
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: const Color(0xFFFFF5F5),
        borderRadius: BorderRadius.circular(20),
        border: Border.all(color: Colors.black12),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Container(
                width: 60,
                height: 60,
                decoration: BoxDecoration(
                  color: Colors.white,
                  borderRadius: BorderRadius.circular(12),
                ),
                child: const Icon(
                  Icons.local_parking,
                  size: 32,
                  color: Color(0xFFFF6B6B),
                ),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      name,
                      style: const TextStyle(
                        fontSize: 16,
                        fontWeight: FontWeight.bold,
                        color: Colors.black87,
                      ),
                    ),
                    const SizedBox(height: 4),
                    Row(
                      children: [
                        const Icon(Icons.location_on,
                            size: 14, color: Colors.black38),
                        const SizedBox(width: 4),
                        Expanded(
                          child: Text(
                            address,
                            style: const TextStyle(
                              fontSize: 12,
                              color: Colors.black54,
                            ),
                            maxLines: 1,
                            overflow: TextOverflow.ellipsis,
                          ),
                        ),
                      ],
                    ),
                  ],
                ),
              ),
              Column(
                crossAxisAlignment: CrossAxisAlignment.end,
                children: [
                  Text(
                    '\u20b9${rate.toStringAsFixed(0)}',
                    style: const TextStyle(
                      fontSize: 20,
                      fontWeight: FontWeight.bold,
                      color: Color(0xFFFF6B6B),
                    ),
                  ),
                  const Text(
                    '/hour',
                    style: TextStyle(
                      fontSize: 12,
                      color: Colors.black54,
                    ),
                  ),
                ],
              ),
            ],
          ),
          const SizedBox(height: 12),
          Row(
            children: [
              Expanded(
                child: ElevatedButton(
                  onPressed: onTap,
                  style: ElevatedButton.styleFrom(
                    backgroundColor: const Color(0xFF4A7FFF),
                    foregroundColor: Colors.white,
                    padding: const EdgeInsets.symmetric(vertical: 12),
                    shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(12),
                    ),
                    elevation: 0,
                  ),
                  child: const Text('Book Now'),
                ),
              ),
              const SizedBox(width: 12),
              Container(
                padding:
                    const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
                decoration: BoxDecoration(
                  color: const Color(0xFF00FFA3).withValues(alpha: 0.1),
                  borderRadius: BorderRadius.circular(8),
                ),
                child: Text(
                  '$slots slots',
                  style: const TextStyle(
                    color: Color(0xFF00AA6C),
                    fontWeight: FontWeight.w600,
                  ),
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }
}

class _NavItem extends StatelessWidget {
  final IconData icon;
  final String label;
  final bool isActive;
  final VoidCallback onTap;

  const _NavItem({
    required this.icon,
    required this.label,
    required this.isActive,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onTap: onTap,
      behavior: HitTestBehavior.opaque,
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(
              icon,
              color: isActive ? const Color(0xFF4A7FFF) : Colors.black38,
              size: 28,
            ),
            const SizedBox(height: 4),
            Text(
              label,
              style: TextStyle(
                fontSize: 12,
                color: isActive ? const Color(0xFF4A7FFF) : Colors.black38,
                fontWeight: isActive ? FontWeight.w600 : FontWeight.normal,
              ),
            ),
          ],
        ),
      ),
    );
  }
}
