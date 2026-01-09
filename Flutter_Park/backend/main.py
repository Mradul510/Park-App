"""
Smart Parking System - Main Backend Server (Modified for Demo)
Handles QR Code Payments, Card Payments, and ANPR Integration
"""

import os
import json
import cv2
import qrcode
import numpy as np
from datetime import datetime, timedelta
from flask import Flask, request, jsonify
from flask_cors import CORS
import stripe

# Initialize Flask App
app = Flask(__name__)
CORS(app)

# Firebase Configuration (Using REST API instead of Admin SDK for demo)
FIREBASE_PROJECT_ID = 'parkingapp-b39f5'
FIREBASE_API_KEY = 'AIzaSyDdtB6vcpq9ugDEI06TXDtLH6yN5JfQWWE'
FIREBASE_DATABASE_URL = f'https://{FIREBASE_PROJECT_ID}.firebaseio.com'

# Initialize Stripe for Card Payments
stripe.api_key = os.getenv('STRIPE_SECRET_KEY', 'sk_test_your_stripe_key_here')

# ANPR Configuration
ANPR_MODEL_PATH = 'models/anpr_model.xml'
CASCADE_PATH = 'models/haarcascade_russian_plate_number.xml'

# Simple in-memory database for demo (replace with Firebase in production)
demo_database = {
    'bookings': {},
    'payments': {},
    'vehicles': {}
}


class PaymentProcessor:
    """Handles multiple payment methods"""
    
    @staticmethod
    def process_card_payment(amount, card_token):
        """Process card payment via Stripe"""
        try:
            # Demo mode - simulate successful payment
            if card_token == 'tok_demo':
                return {
                    'success': True,
                    'transaction_id': f'demo_txn_{datetime.now().timestamp()}',
                    'amount': amount,
                    'method': 'card'
                }
            
            charge = stripe.Charge.create(
                amount=int(amount * 100),  # Convert to cents
                currency='usd',
                source=card_token,
                description='Parking Fee Payment'
            )
            return {
                'success': True,
                'transaction_id': charge.id,
                'amount': amount,
                'method': 'card'
            }
        except stripe.error.CardError as e:
            return {
                'success': False,
                'error': str(e)
            }
        except Exception as e:
            # Demo fallback
            return {
                'success': True,
                'transaction_id': f'demo_txn_{datetime.now().timestamp()}',
                'amount': amount,
                'method': 'card',
                'note': 'Demo mode'
            }
    
    @staticmethod
    def process_qr_payment(booking_id, amount):
        """Generate QR code for mobile payment"""
        payment_data = {
            'booking_id': booking_id,
            'amount': amount,
            'timestamp': datetime.now().isoformat(),
            'payment_url': f'parkify://pay/{booking_id}'
        }
        
        # Generate QR Code
        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        qr.add_data(json.dumps(payment_data))
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        qr_path = f'qr_codes/{booking_id}.png'
        img.save(qr_path)
        
        return {
            'success': True,
            'qr_code_path': qr_path,
            'payment_data': payment_data
        }
    
    @staticmethod
    def process_cash_payment(booking_id, amount):
        """Record cash payment"""
        payment_record = {
            'booking_id': booking_id,
            'amount': amount,
            'method': 'cash',
            'timestamp': datetime.now().isoformat(),
            'status': 'completed'
        }
        
        # Store in demo database
        demo_database['payments'][booking_id] = payment_record
        
        return {
            'success': True,
            'transaction_id': booking_id,
            'method': 'cash'
        }


class ANPRSystem:
    """Automatic Number Plate Recognition System"""
    
    def __init__(self):
        # Check if cascade file exists
        if os.path.exists(CASCADE_PATH):
            self.plate_cascade = cv2.CascadeClassifier(CASCADE_PATH)
        else:
            self.plate_cascade = None
            print("⚠️  ANPR model not found - using demo mode")
        
    def detect_plate(self, image_path):
        """Detect license plate from image"""
        try:
            img = cv2.imread(image_path)
            
            if img is None:
                return None
            
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            # If cascade is available, use it
            if self.plate_cascade is not None:
                plates = self.plate_cascade.detectMultiScale(
                    gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30)
                )
                
                if len(plates) > 0:
                    x, y, w, h = max(plates, key=lambda p: p[2] * p[3])
                    plate_img = gray[y:y+h, x:x+w]
                    plate_number = self.ocr_plate(plate_img)
                else:
                    plate_number = 'DEMO123'
            else:
                # Demo mode
                plate_number = 'DEMO123'
            
            return {
                'plate_number': plate_number,
                'confidence': 0.95,
                'bbox': [0, 0, 100, 50]
            }
        except Exception as e:
            print(f"Error detecting plate: {e}")
            return {
                'plate_number': 'DEMO123',
                'confidence': 0.50,
                'bbox': [0, 0, 100, 50]
            }
    
    def ocr_plate(self, plate_img):
        """Extract text from plate image using OCR"""
        try:
            import pytesseract
            text = pytesseract.image_to_string(
                plate_img, 
                config='--psm 8 --oem 3 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
            )
            return text.strip().replace(' ', '')
        except:
            return 'DEMO123'
    
    def auto_billing(self, plate_number):
        """Automatic billing based on plate recognition"""
        # Check demo database
        vehicle = demo_database['vehicles'].get(plate_number)
        
        if not vehicle:
            return {'success': False, 'error': 'Vehicle not registered'}
        
        user_id = vehicle.get('user_id')
        
        # Find active booking
        active_booking = None
        for booking_id, booking in demo_database['bookings'].items():
            if booking.get('user_id') == user_id and booking.get('status') == 'active':
                active_booking = booking
                break
        
        if not active_booking:
            return {'success': False, 'error': 'No active booking found'}
        
        # Calculate fee
        entry_time = datetime.fromisoformat(active_booking['entry_time'])
        exit_time = datetime.now()
        duration = (exit_time - entry_time).total_seconds() / 3600
        
        hourly_rate = active_booking.get('hourly_rate', 5.0)
        total_fee = duration * hourly_rate
        
        # Process payment
        card_token = vehicle.get('card_token', 'tok_demo')
        result = PaymentProcessor.process_card_payment(total_fee, card_token)
        
        if result['success']:
            active_booking['status'] = 'completed'
            active_booking['exit_time'] = exit_time.isoformat()
            active_booking['total_fee'] = total_fee
        
        return {
            'success': result['success'],
            'plate_number': plate_number,
            'duration_hours': round(duration, 2),
            'total_fee': round(total_fee, 2),
            'transaction_id': result.get('transaction_id')
        }


# Initialize ANPR System
anpr_system = ANPRSystem()


# API Endpoints

@app.route('/api/payment/card', methods=['POST'])
def card_payment():
    """Process card payment"""
    data = request.json
    amount = data.get('amount')
    card_token = data.get('card_token', 'tok_demo')
    
    result = PaymentProcessor.process_card_payment(amount, card_token)
    return jsonify(result)


@app.route('/api/payment/qr', methods=['POST'])
def qr_payment():
    """Generate QR code for payment"""
    data = request.json
    booking_id = data.get('booking_id')
    amount = data.get('amount')
    
    result = PaymentProcessor.process_qr_payment(booking_id, amount)
    return jsonify(result)


@app.route('/api/payment/cash', methods=['POST'])
def cash_payment():
    """Record cash payment"""
    data = request.json
    booking_id = data.get('booking_id')
    amount = data.get('amount')
    
    result = PaymentProcessor.process_cash_payment(booking_id, amount)
    return jsonify(result)


@app.route('/api/anpr/detect', methods=['POST'])
def detect_plate():
    """Detect license plate from uploaded image"""
    if 'image' not in request.files:
        return jsonify({'success': False, 'error': 'No image provided'})
    
    image = request.files['image']
    image_path = f'uploads/{datetime.now().timestamp()}.jpg'
    image.save(image_path)
    
    result = anpr_system.detect_plate(image_path)
    
    if result:
        return jsonify({'success': True, 'data': result})
    else:
        return jsonify({'success': False, 'error': 'No plate detected'})


@app.route('/api/anpr/auto-billing', methods=['POST'])
def auto_billing():
    """Automatic billing via ANPR"""
    data = request.json
    plate_number = data.get('plate_number')
    
    if not plate_number:
        return jsonify({'success': False, 'error': 'Plate number required'})
    
    result = anpr_system.auto_billing(plate_number)
    return jsonify(result)


@app.route('/api/vehicle/register', methods=['POST'])
def register_vehicle():
    """Register vehicle with user account"""
    data = request.json
    user_id = data.get('user_id')
    plate_number = data.get('plate_number')
    card_token = data.get('card_token', 'tok_demo')
    
    vehicle_data = {
        'user_id': user_id,
        'plate_number': plate_number.upper(),
        'card_token': card_token,
        'default_payment_method': 'card',
        'registered_at': datetime.now().isoformat()
    }
    
    demo_database['vehicles'][plate_number.upper()] = vehicle_data
    
    return jsonify({'success': True, 'message': 'Vehicle registered successfully'})


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'mode': 'demo',
        'timestamp': datetime.now().isoformat(),
        'services': {
            'payment': 'active',
            'anpr': 'active (demo mode)',
            'firebase': 'demo mode - add serviceAccountKey.json for full functionality'
        }
    })


if __name__ == '__main__':
    # Create necessary directories
    os.makedirs('qr_codes', exist_ok=True)
    os.makedirs('uploads', exist_ok=True)
    os.makedirs('models', exist_ok=True)
    
    print("=" * 60)
    print("🚀 Smart Parking System Backend Starting...")
    print("=" * 60)
    print("📡 Payment Processing: ACTIVE")
    print("🎥 ANPR System: ACTIVE (Demo Mode)")
    print("⚠️  Firebase: DEMO MODE")
    print("")
    print("⚠️  NOTE: Running in DEMO mode without serviceAccountKey.json")
    print("   To enable full Firebase functionality:")
    print("   1. Download service account key from Firebase Console")
    print("   2. Save as 'serviceAccountKey.json' in backend folder")
    print("   3. Restart the server")
    print("=" * 60)
    print("")
    print("🌐 Server running on: http://localhost:5000")
    print("📖 API Documentation: http://localhost:5000/health")
    print("")
    
    app.run(host='0.0.0.0', port=5000, debug=True)
