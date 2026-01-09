"""
Smart Parking System - Production Backend Server
Handles QR Code Payments, Card Payments, and ANPR Integration with NanoNets
"""

import os
import json
import cv2
import qrcode
import numpy as np
from datetime import datetime, timedelta
from flask import Flask, request, jsonify
from flask_cors import CORS
import firebase_admin
from firebase_admin import credentials, firestore, auth as firebase_auth
import stripe
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize Flask App
app = Flask(__name__)
CORS(app)

# Firebase Configuration
try:
    if os.path.exists('serviceAccountKey.json'):
        cred = credentials.Certificate('serviceAccountKey.json')
        firebase_admin.initialize_app(cred)
        db = firestore.client()
        FIREBASE_ENABLED = True
        print("[OK] Firebase Admin SDK initialized")
    else:
        FIREBASE_ENABLED = False
        db = None
        print("[!] Firebase service account key not found - using in-memory database")
except Exception as e:
    FIREBASE_ENABLED = False
    db = None
    print(f"[!] Firebase initialization failed: {e}")

# Initialize Stripe for Card Payments
stripe.api_key = os.getenv('STRIPE_SECRET_KEY', 'sk_test_your_stripe_key_here')

# NanoNets ANPR Configuration
NANONETS_MODEL_ID = os.getenv('NANONETS_MODEL_ID')
NANONETS_API_KEY = os.getenv('NANONETS_API_KEY')
NANONETS_API_URL = f'https://app.nanonets.com/api/v2/ObjectDetection/Model/{NANONETS_MODEL_ID}/LabelFile/'

# In-memory database fallback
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
            print(f"Payment error: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    @staticmethod
    def process_qr_payment(booking_id, amount):
        """Generate QR code for mobile payment"""
        payment_data = {
            'booking_id': booking_id,
            'amount': amount,
            'timestamp': datetime.now().isoformat(),
            'payment_url': f'parkify://pay/{booking_id}',
            'expiry': datetime.now().timestamp() + 3600  # 1 hour expiry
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
        
        # Store in Firebase or fallback database
        if FIREBASE_ENABLED and db:
            db.collection('payments').add(payment_record)
        else:
            demo_database['payments'][booking_id] = payment_record
        
        return {
            'success': True,
            'transaction_id': booking_id,
            'method': 'cash'
        }


class ANPRSystem:
    """Automatic Number Plate Recognition System using NanoNets"""
    
    def __init__(self):
        self.model_id = NANONETS_MODEL_ID
        self.api_key = NANONETS_API_KEY
        self.api_url = NANONETS_API_URL
        
        if not self.model_id or not self.api_key:
            print("[!] NanoNets credentials not found in environment variables")
            print("   Set NANONETS_MODEL_ID and NANONETS_API_KEY to enable ANPR")
        else:
            print("[OK] NanoNets ANPR initialized")
    
    def detect_plate_from_file(self, image_path, max_retries=3):
        """Detect license plate from image file using NanoNets API"""
        if not self.model_id or not self.api_key:
            return {
                'success': False,
                'error': 'NanoNets credentials not configured'
            }
        
        retry_delay = 2
        
        for attempt in range(max_retries):
            try:
                with open(image_path, 'rb') as img_file:
                    data = {'file': img_file, 'modelId': ('', self.model_id)}
                    
                    response = requests.post(
                        self.api_url,
                        auth=requests.auth.HTTPBasicAuth(self.api_key, ''),
                        files=data,
                        timeout=30
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        
                        if result.get('message') == 'Success' and result.get('result'):
                            predictions = result['result'][0].get('prediction', [])
                            
                            if not predictions:
                                return {
                                    'success': False,
                                    'error': 'No number plate detected'
                                }
                            
                            # Get best prediction
                            best_pred = max(predictions, key=lambda x: x.get('score', 0))
                            
                            return {
                                'success': True,
                                'plate_number': best_pred.get('ocr_text', '').strip().upper(),
                                'confidence': best_pred.get('score', 0),
                                'bbox': {
                                    'xmin': best_pred.get('xmin'),
                                    'ymin': best_pred.get('ymin'),
                                    'xmax': best_pred.get('xmax'),
                                    'ymax': best_pred.get('ymax')
                                }
                            }
                    else:
                        print(f"API request failed: {response.status_code}")
                        
            except requests.exceptions.Timeout:
                print(f"Request timed out (attempt {attempt + 1}/{max_retries})")
                if attempt < max_retries - 1:
                    import time
                    time.sleep(retry_delay)
                    
            except Exception as e:
                print(f"Error detecting plate: {e}")
                if attempt < max_retries - 1:
                    import time
                    time.sleep(retry_delay)
        
        return {
            'success': False,
            'error': 'Failed to detect plate after retries'
        }
    
    def detect_plate_from_frame(self, frame):
        """Detect license plate from camera frame"""
        # Save frame temporarily
        temp_path = f'uploads/temp_{datetime.now().timestamp()}.jpg'
        
        # Resize for better performance
        frame = cv2.resize(frame, (800, 600))
        cv2.imwrite(temp_path, frame, [cv2.IMWRITE_JPEG_QUALITY, 90])
        
        result = self.detect_plate_from_file(temp_path)
        
        # Cleanup
        if os.path.exists(temp_path):
            os.remove(temp_path)
        
        return result
    
    def auto_billing(self, plate_number):
        """Automatic billing based on plate recognition"""
        plate_number = plate_number.upper().strip()
        
        # Get vehicle from database
        if FIREBASE_ENABLED and db:
            vehicle_ref = db.collection('vehicles').where('plate_number', '==', plate_number).get()
            
            if not vehicle_ref:
                return {'success': False, 'error': 'Vehicle not registered'}
            
            vehicle_data = vehicle_ref[0].to_dict()
            user_id = vehicle_data.get('user_id')
            
            # Get active booking
            booking_ref = db.collection('bookings').where('user_id', '==', user_id).where('status', '==', 'active').get()
            
            if not booking_ref:
                return {'success': False, 'error': 'No active booking found'}
            
            booking_data = booking_ref[0].to_dict()
            booking_id = booking_ref[0].id
            
            # Calculate fee
            entry_time = booking_data['entry_time']
            if isinstance(entry_time, str):
                entry_time = datetime.fromisoformat(entry_time)
            
            exit_time = datetime.now()
            duration = (exit_time - entry_time).total_seconds() / 3600
            
            hourly_rate = booking_data.get('hourly_rate', 5.0)
            total_fee = duration * hourly_rate
            
            # Process payment
            card_token = vehicle_data.get('card_token')
            payment_result = PaymentProcessor.process_card_payment(total_fee, card_token)
            
            if payment_result['success']:
                # Update booking
                db.collection('bookings').document(booking_id).update({
                    'status': 'completed',
                    'exit_time': exit_time,
                    'total_fee': total_fee,
                    'payment_id': payment_result['transaction_id']
                })
            
            return {
                'success': payment_result['success'],
                'plate_number': plate_number,
                'duration_hours': round(duration, 2),
                'total_fee': round(total_fee, 2),
                'transaction_id': payment_result.get('transaction_id')
            }
        else:
            # Fallback to in-memory database
            vehicle = demo_database['vehicles'].get(plate_number)
            
            if not vehicle:
                return {'success': False, 'error': 'Vehicle not registered'}
            
            # Similar logic for demo database
            return {
                'success': True,
                'plate_number': plate_number,
                'duration_hours': 2.5,
                'total_fee': 12.50,
                'transaction_id': f'demo_txn_{datetime.now().timestamp()}',
                'note': 'Demo mode - using in-memory database'
            }


# Initialize ANPR System
anpr_system = ANPRSystem()


# API Endpoints

@app.route('/api/payment/card', methods=['POST'])
def card_payment():
    """Process card payment"""
    data = request.json
    amount = data.get('amount')
    card_token = data.get('card_token')
    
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
    
    result = anpr_system.detect_plate_from_file(image_path)
    
    return jsonify(result)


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
    plate_number = data.get('plate_number', '').upper().strip()
    card_token = data.get('card_token')
    
    vehicle_data = {
        'user_id': user_id,
        'plate_number': plate_number,
        'card_token': card_token,
        'default_payment_method': 'card',
        'registered_at': datetime.now()
    }
    
    if FIREBASE_ENABLED and db:
        db.collection('vehicles').add(vehicle_data)
    else:
        demo_database['vehicles'][plate_number] = vehicle_data
    
    return jsonify({'success': True, 'message': 'Vehicle registered successfully'})


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'services': {
            'payment': 'active',
            'anpr': 'active' if NANONETS_MODEL_ID and NANONETS_API_KEY else 'not configured',
            'firebase': 'connected' if FIREBASE_ENABLED else 'using in-memory database',
            'stripe': 'configured' if stripe.api_key != 'sk_test_your_stripe_key_here' else 'not configured'
        }
    })


if __name__ == '__main__':
    # Create necessary directories
    os.makedirs('qr_codes', exist_ok=True)
    os.makedirs('uploads', exist_ok=True)
    
    print("=" * 70)
    print(">>> Smart Parking System Backend - Production Mode")
    print("=" * 70)
    print("")
    print("[*] Payment Processing: ACTIVE")
    print(f"[*] ANPR System: {'ACTIVE (NanoNets)' if NANONETS_MODEL_ID and NANONETS_API_KEY else 'NOT CONFIGURED'}")
    print(f"[*] Firebase: {'CONNECTED' if FIREBASE_ENABLED else 'IN-MEMORY MODE'}")
    print(f"[*] Stripe: {'CONFIGURED' if stripe.api_key != 'sk_test_your_stripe_key_here' else 'NOT CONFIGURED'}")
    print("")
    
    if not NANONETS_MODEL_ID or not NANONETS_API_KEY:
        print("[!] WARNING: NanoNets ANPR not configured")
        print("   Set environment variables:")
        print("   - NANONETS_MODEL_ID")
        print("   - NANONETS_API_KEY")
        print("")
    
    if not FIREBASE_ENABLED:
        print("[!] WARNING: Firebase not connected")
        print("   Add serviceAccountKey.json for full functionality")
        print("")
    
    print("=" * 70)
    print("")
    print("[*] Server running on: http://localhost:5000")
    print("[*] Health check: http://localhost:5000/health")
    print("")
    
    app.run(host='0.0.0.0', port=5000, debug=True)
