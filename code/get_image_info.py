import cv2
import sys

def get_image_info(image_path):
    # Read the image
    image = cv2.imread(image_path)
    
    if image is None:
        print(f"Error: Could not read image at {image_path}")
        return
    
    # Get image dimensions
    height, width = image.shape[:2]
    print(f"\nImage dimensions: {width} (width) x {height} (height)")
    
    # Display the image for selecting ROI
    print("\nClick and drag to draw a rectangle around the number plate.")
    print("Press ENTER to confirm or ESC to cancel.")
    
    # Create a copy of the image for display
    clone = image.copy()
    
    # Initialize the list of points for the rectangle
    ref_pt = []
    
    def click_and_crop(event, x, y, flags, param):
        nonlocal ref_pt, clone, image
        
        # If the left mouse button was clicked, record the starting (x, y) coordinates
        if event == cv2.EVENT_LBUTTONDOWN:
            ref_pt = [(x, y)]
        
        # Check if the left mouse button was released
        elif event == cv2.EVENT_LBUTTONUP:
            # Record the ending (x, y) coordinates
            ref_pt.append((x, y))
            
            # Draw a rectangle around the region of interest
            cv2.rectangle(clone, ref_pt[0], ref_pt[1], (0, 255, 0), 2)
            cv2.imshow("Image", clone)
    
    # Set up the mouse callback
    cv2.namedWindow("Image")
    cv2.setMouseCallback("Image", click_and_crop)
    
    # Keep looping until the 'q' key is pressed
    while True:
        # Display the image and wait for a keypress
        cv2.imshow("Image", clone)
        key = cv2.waitKey(1) & 0xFF
        
        # If the 'r' key is pressed, reset the cropping region
        if key == ord("r"):
            clone = image.copy()
            ref_pt = []
        
        # If the 'c' key is pressed, break from the loop
        elif key == 13:  # Enter key
            break
        elif key == 27:  # ESC key
            print("\nOperation cancelled.")
            cv2.destroyAllWindows()
            return
    
    # If there are two reference points, then crop the region of interest
    if len(ref_pt) == 2:
        # Ensure the points are in the correct order (top-left and bottom-right)
        x1, y1 = ref_pt[0]
        x2, y2 = ref_pt[1]
        
        # Make sure x1 < x2 and y1 < y2
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        
        print("\n=== Bounding Box Coordinates ===")
        print(f"xmin: {x1}")
        print(f"ymin: {y1}")
        print(f"xmax: {x2}")
        print(f"ymax: {y2}")
        
        print("\n=== XML Snippet (copy this to your XML file) ===")
        print(f"<width>{width}</width>")
        print(f"<height>{height}</height>")
        print("<depth>3</depth>")
        print(f"<xmin>{x1}</xmin>")
        print(f"<ymin>{y1}</ymin>")
        print(f"<xmax>{x2}</xmax>")
        print(f"<ymax>{y2}</ymax>")
        
        # Show the cropped image
        roi = image[y1:y2, x1:x2]
        cv2.imshow("Number Plate", roi)
        print("\nPress any key to close the windows...")
        cv2.waitKey(0)
    
    # Close all open windows
    cv2.destroyAllWindows()

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python get_image_info.py <path_to_image>")
        sys.exit(1)
    
    image_path = sys.argv[1]
    get_image_info(image_path)
