import os
import json
import glob
from extract_number_plate import extract_number_plate as detect_number_plate

def test_bulk_images(input_folder, output_file='bulk_test_results.json'):
    """
    Test multiple images and save results to a JSON file.
    
    Args:
        input_folder: Path to folder containing test images
        output_file: Path to save test results
    """
    # Get all image files
    image_files = glob.glob(os.path.join(input_folder, '*.jpg')) + \
                 glob.glob(os.path.join(input_folder, '*.jpeg')) + \
                 glob.glob(os.path.join(input_folder, '*.png'))
    
    if not image_files:
        print(f"No images found in {input_folder}")
        return
    
    results = []
    
    for img_path in image_files:
        print(f"\nProcessing: {os.path.basename(img_path)}")
        
        try:
            # Get detection result
            result = detect_number_plate(img_path)
            
            if result:
                # Add image path to result
                result['image'] = os.path.basename(img_path)
                results.append(result)
                
                # Print summary
                print(f"  Detected: {result.get('ocr_text', 'N/A')}")
                print(f"  Confidence: {result.get('score', 0) * 100:.1f}%")
            else:
                print("  No detection")
                
        except Exception as e:
            print(f"  Error processing {img_path}: {str(e)}")
    
    # Save all results
    if results:
        with open(output_file, 'w') as f:
            json.dump(results, f, indent=2)
        print(f"\nSaved results to {output_file}")
    
    return results

if __name__ == "__main__":
    # Set your test images folder path
    TEST_IMAGES_FOLDER = "../test_images"  # Update this path
    
    if not os.path.exists(TEST_IMAGES_FOLDER):
        print(f"Error: Folder '{TEST_IMAGES_FOLDER}' not found")
        print("Please create a 'test_images' folder and add your test images there")
        exit(1)
        
    print(f"Starting bulk test on images in: {TEST_IMAGES_FOLDER}")
    test_bulk_images(TEST_IMAGES_FOLDER)