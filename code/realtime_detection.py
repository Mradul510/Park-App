import cv2
import requests
import os
import time
import numpy as np
from datetime import datetime

# Configuration
MODEL_ID = os.environ.get('NANONETS_MODEL_ID')
API_KEY = os.environ.get('NANONETS_API_KEY')
API_URL = f'https://app.nanonets.com/api/v2/ObjectDetection/Model/{MODEL_ID}/LabelFile/'

def detect_number_plate(frame):
    """Send frame to NanoNets API for detection with retry mechanism"""
    # Save the frame temporarily
    temp_img = 'temp_frame.jpg'
    
    # Resize frame to reduce size and improve performance
    frame = cv2.resize(frame, (800, 600))
    cv2.imwrite(temp_img, frame, [cv2.IMWRITE_JPEG_QUALITY, 90])
    
    max_retries = 3
    retry_delay = 2  # seconds
    
    for attempt in range(max_retries):
        try:
            # Prepare the API request
            with open(temp_img, 'rb') as img_file:
                data = {'file': img_file, 'modelId': ('', MODEL_ID)}
                if attempt > 0:
                    print(f"Retrying API call (Attempt {attempt + 1}/{max_retries})...")
                else:
                    print("Sending request to NanoNets API...")
                
                # Increase timeout to 30 seconds
                response = requests.post(
                    API_URL,
                    auth=requests.auth.HTTPBasicAuth(API_KEY, ''),
                    files=data,
                    timeout=30  # Increased timeout to 30 seconds
                )
                
                # Check if the request was successful
                if response.status_code == 200:
                    return response.json()
                else:
                    print(f"API request failed with status code: {response.status_code}")
                    if response.text:
                        print(f"Response: {response.text[:200]}...")  # Print first 200 chars of response
        
        except requests.exceptions.Timeout:
            print(f"Request timed out (attempt {attempt + 1}/{max_retries})")
            if attempt == max_retries - 1:  # Last attempt
                print("Max retries reached. Please check your internet connection.")
                return None
            time.sleep(retry_delay)
            
        except requests.exceptions.RequestException as e:
            print(f"Request failed: {str(e)}")
            if attempt == max_retries - 1:  # Last attempt
                return None
            time.sleep(retry_delay)
            
        except Exception as e:
            print(f"Unexpected error: {str(e)}")
            if attempt == max_retries - 1:  # Last attempt
                return None
            time.sleep(retry_delay)
    
    # Clean up
    if os.path.exists(temp_img):
        os.remove(temp_img)
    
    return None

def draw_detections(frame, detections):
    """Draw bounding boxes and text on the frame and print to console"""
    if not detections or not detections.get('result'):
        return frame
    
    # Get current timestamp
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    for pred in detections['result'][0].get('prediction', []):
        if pred['score'] > 0.5:  # Confidence threshold
            x1, y1 = int(pred['xmin']), int(pred['ymin'])
            x2, y2 = int(pred['xmax']), int(pred['ymax'])
            
            # Get the detected text and confidence
            detected_text = pred.get('ocr_text', '').strip()
            confidence = pred['score']
            
            # Only print if we have detected text
            if detected_text:
                # Print to console with timestamp and confidence
                print(f"[{timestamp}] Detected: {detected_text} (Confidence: {confidence*100:.1f}%)")
            
            # Draw rectangle
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            
            # Add text to the frame
            display_text = f"{detected_text} ({confidence:.2f})" if detected_text else f"({confidence:.2f})"
            cv2.putText(frame, display_text, (x1, y1-10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
    
    return frame

def process_frame(frame, frame_skip=5, frame_count=0, last_detections=None):
    """Process frame with detection (skip frames to reduce API calls)"""
    if frame_count % (frame_skip + 1) == 0:
        detections = detect_number_plate(frame)
        if detections:
            frame = draw_detections(frame.copy(), detections)
            return frame, frame_count + 1, detections
        return frame, frame_count + 1, last_detections
    elif last_detections:
        # Reuse last detections
        frame = draw_detections(frame.copy(), last_detections)
    
    return frame, frame_count + 1, last_detections

def main():
    # Check if environment variables are set
    if not MODEL_ID or not API_KEY:
        print("Error: Please set NANONETS_MODEL_ID and NANONETS_API_KEY environment variables")
        print("Example:")
        print('set NANONETS_API_KEY="your_api_key_here"')
        print('set NANONETS_MODEL_ID="your_model_id_here"')
        return
    
    # Initialize webcam
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("Error: Could not open webcam")
        return
    
    print("Starting webcam...")
    print("Press 'q' to quit")
    
    frame_count = 0
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                print("Error: Could not read frame")
                break
            
            # Process frame
            processed_frame, frame_count, last_detections = process_frame(
                frame, 
                frame_count=frame_count, 
                last_detections=last_detections if 'last_detections' in locals() else None
            )
            
            # Show FPS and status
            fps = int(cap.get(cv2.CAP_PROP_FPS))
            status = "Detecting..." if frame_count % 6 == 0 else ""
            cv2.putText(processed_frame, f"FPS: {fps} | Status: {status}", 
                       (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            # Show the frame
            cv2.imshow('Number Plate Detection', processed_frame)
            
            # Break the loop on 'q' key
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
                
    except KeyboardInterrupt:
        print("\nStopping...")
    finally:
        # Release resources
        cap.release()
        cv2.destroyAllWindows()
        print("Webcam released")

if __name__ == "__main__":
    main()
