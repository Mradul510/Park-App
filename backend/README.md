# Smart Parking System - Backend Services

Complete backend system for the Parkify smart parking application with payment processing, QR code generation, and ANPR (Automatic Number Plate Recognition).

## 🚀 Features

### 💳 Payment Processing
- **Card Payments**: Integrated with Stripe for secure card transactions
- **QR Code Payments**: Generate QR codes for mobile payment apps
- **Cash Payments**: Manual cash payment recording
- **Multi-method Support**: Seamless switching between payment methods

### 🎫 QR Code System
- **Payment QR Codes**: Generate unique QR codes for each transaction
- **Booking QR Codes**: Confirmation codes for parking reservations
- **QR Scanning**: Validate and process scanned QR codes
- **Expiry Management**: Automatic expiration of payment QR codes

### 🎥 ANPR (Automatic Number Plate Recognition)
- **AI-Powered Detection**: Automatic license plate detection from camera feeds
- **OCR Processing**: Extract plate numbers using Tesseract OCR
- **Auto-Billing**: Automatic payment processing when vehicle exits
- **No Manual Scanning**: Completely automated entry/exit system

## 📋 Prerequisites

### System Requirements
- Python 3.8 or higher
- OpenCV for image processing
- Firebase Admin SDK
- Stripe account for payments

### Python Dependencies
```bash
pip install -r requirements.txt
```

## 🛠️ Installation

### 1. Clone and Setup
```bash
cd Flutter_Park/backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Firebase Configuration
1. Download `serviceAccountKey.json` from Firebase Console
2. Place it in the `backend/` directory
3. Update Firebase project ID in the code

### 3. Stripe Configuration
1. Get your Stripe API keys from https://dashboard.stripe.com/apikeys
2. Set environment variable:
```bash
export STRIPE_SECRET_KEY='sk_test_your_key_here'
```

### 4. ANPR Models
Download the required models:
```bash
# Haar Cascade for plate detection
wget https://github.com/opencv/opencv/raw/master/data/haarcascades/haarcascade_russian_plate_number.xml -P models/

# Install Tesseract OCR
# Ubuntu/Debian: sudo apt-get install tesseract-ocr
# macOS: brew install tesseract
# Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki
```

## 🚀 Usage

### Start the Backend Server
```bash
python main.py
```

Server will start on `http://localhost:5000`

### API Endpoints

#### Payment APIs

**Card Payment**
```bash
POST /api/payment/card
Content-Type: application/json

{
  "amount": 15.50,
  "card_token": "tok_visa"
}
```

**QR Payment**
```bash
POST /api/payment/qr
Content-Type: application/json

{
  "booking_id": "BOOK123456",
  "amount": 15.50
}
```

**Cash Payment**
```bash
POST /api/payment/cash
Content-Type: application/json

{
  "booking_id": "BOOK123456",
  "amount": 15.50
}
```

#### ANPR APIs

**Detect Plate**
```bash
POST /api/anpr/detect
Content-Type: multipart/form-data

image: <image_file>
```

**Auto-Billing**
```bash
POST /api/anpr/auto-billing
Content-Type: application/json

{
  "plate_number": "ABC1234"
}
```

**Register Vehicle**
```bash
POST /api/vehicle/register
Content-Type: application/json

{
  "user_id": "user123",
  "plate_number": "ABC1234",
  "card_token": "tok_visa"
}
```

### Simple QR Code Usage

```python
from simple_qr import SimpleQRSystem

# Initialize
qr_system = SimpleQRSystem()

# Generate payment QR
qr_system.generate_payment_qr(
    booking_id='BOOK123',
    amount=15.50,
    user_email='user@example.com'
)

# Scan QR code
result = qr_system.scan_qr_code('qr_codes/payment_BOOK123.png')
print(result)
```

## 🏗️ Architecture

```
backend/
├── main.py              # Main Flask server
├── simple_qr.py         # QR code utilities
├── requirements.txt     # Python dependencies
├── serviceAccountKey.json  # Firebase credentials
├── models/              # ANPR models
│   └── haarcascade_russian_plate_number.xml
├── qr_codes/           # Generated QR codes
└── uploads/            # Uploaded images for ANPR
```

## 🔧 Configuration

### Environment Variables
```bash
# Stripe
STRIPE_SECRET_KEY=sk_test_your_key

# Flask
FLASK_ENV=development
FLASK_DEBUG=1

# Firebase
GOOGLE_APPLICATION_CREDENTIALS=serviceAccountKey.json
```

## 📊 Payment Flow

1. **User books parking slot** → Flutter app
2. **Generate QR code** → `POST /api/payment/qr`
3. **User scans QR** → Mobile payment app
4. **Payment processed** → Stripe/Cash/QR
5. **Receipt generated** → Thermal printer
6. **Booking confirmed** → Firebase update

## 🎥 ANPR Flow

1. **Vehicle enters** → Camera captures image
2. **Plate detected** → `POST /api/anpr/detect`
3. **Plate recognized** → OCR processing
4. **User identified** → Firebase lookup
5. **Booking created** → Automatic
6. **Vehicle exits** → Camera captures
7. **Auto-billing** → `POST /api/anpr/auto-billing`
8. **Payment processed** → Registered card
9. **Receipt sent** → Email/SMS

## 🔒 Security

- All API endpoints use HTTPS in production
- Firebase authentication for user verification
- Stripe PCI compliance for card payments
- QR codes expire after 1 hour
- Plate numbers encrypted in database

## 🧪 Testing

```bash
# Test payment endpoint
curl -X POST http://localhost:5000/api/payment/qr \
  -H "Content-Type: application/json" \
  -d '{"booking_id":"TEST123","amount":10.00}'

# Test ANPR
curl -X POST http://localhost:5000/api/anpr/detect \
  -F "image=@test_car.jpg"

# Health check
curl http://localhost:5000/health
```

## 📝 Requirements.txt

```
Flask==3.0.0
flask-cors==4.0.0
firebase-admin==6.3.0
stripe==7.8.0
opencv-python==4.8.1.78
qrcode[pil]==7.4.2
pyzbar==0.1.9
pytesseract==0.3.10
numpy==1.26.2
Pillow==10.1.0
```

## 🐛 Troubleshooting

**QR codes not generating**
- Check `qr_codes/` directory exists
- Verify PIL/Pillow installation

**ANPR not detecting plates**
- Ensure good image quality
- Check Tesseract installation
- Verify model files in `models/` directory

**Payment failing**
- Verify Stripe API key
- Check internet connection
- Validate card token format

## 📞 Support

For issues or questions:
- Create an issue in the repository
- Email: support@parkify.com
- Documentation: https://docs.parkify.com

## 📄 License

MIT License - see LICENSE file for details

---

**Built with ❤️ for Smart Parking Solutions**
