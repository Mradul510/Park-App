import requests
import os
import sys
import json

def extract_number_plate(image_path):
    """
    Extract number plate information from an image using NanoNets OCR
    """
    model_id = os.environ.get('NANONETS_MODEL_ID')
    api_key = os.environ.get('NANONETS_API_KEY')
    
    if not all([model_id, api_key]):
        print("Error: Please set NANONETS_MODEL_ID and NANONETS_API_KEY environment variables")
        sys.exit(1)
    
    url = f'https://app.nanonets.com/api/v2/ObjectDetection/Model/{model_id}/LabelFile/'
    
    try:
        # Make the prediction request
        with open(image_path, 'rb') as image_file:
            data = {'file': image_file, 'modelId': ('', model_id)}
            response = requests.post(
                url, 
                auth=requests.auth.HTTPBasicAuth(api_key, ''), 
                files=data
            )
        
        # Parse the response
        result = response.json()
        
        if result.get('message') == 'Success' and result.get('result'):
            predictions = result['result'][0].get('prediction', [])
            
            if not predictions:
                print("No number plate detected in the image.")
                return
                
            # Get the prediction with highest confidence
            best_prediction = max(predictions, key=lambda x: x.get('score', 0))
            
            # Extract and display the results
            print("\n=== Number Plate Detection Results ===")
            print(f"Detected Text: {best_prediction.get('ocr_text', 'N/A')}")
            print(f"Confidence: {best_prediction.get('score', 0) * 100:.2f}%")
            print(f"Bounding Box: (x1:{best_prediction.get('xmin')}, y1:{best_prediction.get('ymin')}), "
                  f"(x2:{best_prediction.get('xmax')}, y2:{best_prediction.get('ymax')})")
            
            return best_prediction
            
        else:
            print("Error in prediction:", result.get('message', 'Unknown error'))
            
    except Exception as e:
        print(f"An error occurred: {str(e)}")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python extract_number_plate.py <path_to_image>")
        sys.exit(1)
        
    image_path = sys.argv[1]
    if not os.path.isfile(image_path):
        print(f"Error: File not found: {image_path}")
        sys.exit(1)
        
    extract_number_plate(image_path)
