"""
Simple QR Code Generator and Scanner for Parking Payments
Standalone utility for generating and validating QR codes
"""

import qrcode
import cv2
from pyzbar.pyzbar import decode
import json
from datetime import datetime
import os


class SimpleQRSystem:
    """Simple QR Code System for Parking Payments"""
    
    def __init__(self, output_dir='qr_codes'):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def generate_payment_qr(self, booking_id, amount, user_email):
        """Generate QR code for payment"""
        payment_data = {
            'type': 'parking_payment',
            'booking_id': booking_id,
            'amount': amount,
            'user_email': user_email,
            'timestamp': datetime.now().isoformat(),
            'payment_url': f'parkify://pay/{booking_id}',
            'expiry': (datetime.now().timestamp() + 3600)  # 1 hour expiry
        }
        
        # Create QR Code
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_H,
            box_size=10,
            border=4,
        )
        
        qr.add_data(json.dumps(payment_data))
        qr.make(fit=True)
        
        # Generate image
        img = qr.make_image(fill_color="black", back_color="white")
        
        # Save QR code
        filename = f'{self.output_dir}/payment_{booking_id}.png'
        img.save(filename)
        
        print(f"✅ QR Code generated: {filename}")
        print(f"💰 Amount: ${amount}")
        print(f"📧 User: {user_email}")
        
        return {
            'success': True,
            'qr_path': filename,
            'data': payment_data
        }
    
    def generate_booking_qr(self, booking_id, slot_number, lot_name):
        """Generate QR code for booking confirmation"""
        booking_data = {
            'type': 'booking_confirmation',
            'booking_id': booking_id,
            'slot_number': slot_number,
            'lot_name': lot_name,
            'timestamp': datetime.now().isoformat(),
            'entry_url': f'parkify://entry/{booking_id}'
        }
        
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_H,
            box_size=10,
            border=4,
        )
        
        qr.add_data(json.dumps(booking_data))
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        filename = f'{self.output_dir}/booking_{booking_id}.png'
        img.save(filename)
        
        print(f"✅ Booking QR generated: {filename}")
        print(f"🅿️ Slot: {slot_number}")
        print(f"📍 Location: {lot_name}")
        
        return {
            'success': True,
            'qr_path': filename,
            'data': booking_data
        }
    
    def scan_qr_code(self, image_path):
        """Scan and decode QR code from image"""
        try:
            img = cv2.imread(image_path)
            
            if img is None:
                return {'success': False, 'error': 'Could not read image'}
            
            # Decode QR codes
            decoded_objects = decode(img)
            
            if not decoded_objects:
                return {'success': False, 'error': 'No QR code found'}
            
            # Get first QR code
            qr_data = decoded_objects[0].data.decode('utf-8')
            
            try:
                data = json.loads(qr_data)
                
                # Validate expiry if present
                if 'expiry' in data:
                    if datetime.now().timestamp() > data['expiry']:
                        return {
                            'success': False,
                            'error': 'QR code expired',
                            'data': data
                        }
                
                print(f"✅ QR Code scanned successfully")
                print(f"📋 Type: {data.get('type', 'unknown')}")
                print(f"🆔 ID: {data.get('booking_id', 'N/A')}")
                
                return {
                    'success': True,
                    'data': data
                }
            
            except json.JSONDecodeError:
                return {
                    'success': True,
                    'data': {'raw': qr_data}
                }
        
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def validate_payment_qr(self, qr_data):
        """Validate payment QR code"""
        required_fields = ['booking_id', 'amount', 'timestamp']
        
        for field in required_fields:
            if field not in qr_data:
                return {
                    'valid': False,
                    'error': f'Missing required field: {field}'
                }
        
        # Check expiry
        if 'expiry' in qr_data:
            if datetime.now().timestamp() > qr_data['expiry']:
                return {
                    'valid': False,
                    'error': 'Payment QR code expired'
                }
        
        return {
            'valid': True,
            'booking_id': qr_data['booking_id'],
            'amount': qr_data['amount']
        }


def demo_usage():
    """Demonstrate QR system usage"""
    print("=" * 50)
    print("🎫 Simple QR Code System Demo")
    print("=" * 50)
    
    qr_system = SimpleQRSystem()
    
    # Generate payment QR
    print("\n1️⃣ Generating Payment QR Code...")
    payment_qr = qr_system.generate_payment_qr(
        booking_id='BOOK123456',
        amount=15.50,
        user_email='user@example.com'
    )
    
    # Generate booking QR
    print("\n2️⃣ Generating Booking QR Code...")
    booking_qr = qr_system.generate_booking_qr(
        booking_id='BOOK123456',
        slot_number='A15',
        lot_name='Grand Plaza Mall'
    )
    
    # Scan the generated QR
    print("\n3️⃣ Scanning Generated QR Code...")
    scan_result = qr_system.scan_qr_code(payment_qr['qr_path'])
    
    if scan_result['success']:
        print("\n4️⃣ Validating Payment QR...")
        validation = qr_system.validate_payment_qr(scan_result['data'])
        
        if validation['valid']:
            print(f"✅ Valid payment QR")
            print(f"💵 Amount to charge: ${validation['amount']}")
        else:
            print(f"❌ Invalid: {validation['error']}")
    
    print("\n" + "=" * 50)
    print("✅ Demo completed!")
    print("=" * 50)


if __name__ == '__main__':
    demo_usage()
