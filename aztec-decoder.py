"""
Aztec Code Decoder using zxing (better Aztec support)
Aztec codes are 2D barcodes used in transport, ticketing, and identification
"""

import cv2
import os

try:
    import zxingcpp
    DECODER = "zxingcpp"
except ImportError:
    print("zxingcpp not found. Install with: pip install zxing-cpp")
    DECODER = None

def decode_aztec_code(image_path):
    """Decode Aztec code from image"""
    
    if DECODER is None:
        print("❌ No suitable decoder library found!")
        print("\nInstall zxing-cpp:")
        print("  pip install zxing-cpp")
        return None
    
    # Validate file exists
    if not os.path.exists(image_path):
        print(f"Error: Image file '{image_path}' not found!")
        return None
    
    print("="*70)
    print("AZTEC CODE DECODER")
    print("="*70)
    print(f"Processing: {image_path}\n")
    
    try:
        # Load image
        image = cv2.imread(image_path)
        
        if image is None:
            print(f"❌ Error: Could not load image '{image_path}'")
            return None
        
        # Convert to grayscale for better detection
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Try to decode using zxingcpp
        results = zxingcpp.read_barcodes(gray)
        
        # Filter for Aztec codes
        aztec_codes = [r for r in results if r.format.name == 'Aztec']
        
        if not aztec_codes:
            print("❌ No Aztec code detected!")
            print("\nTips:")
            print("  - Ensure the bulls-eye center is clearly visible")
            print("  - Check if the image has good contrast")
            print("  - Try improving image quality/resolution")
            print("  - Ensure proper lighting and focus")
            
            # Show what was detected
            if results:
                print(f"\nDetected {len(results)} other barcode(s):")
                for r in results:
                    print(f"  - {r.format.name}")
            
            return None
        
        print(f"✅ Found {len(aztec_codes)} Aztec code(s)\n")
        
        decoded_data_list = []
        
        for i, aztec in enumerate(aztec_codes, 1):
            # Extract data
            aztec_data = aztec.text
            aztec_type = aztec.format.name
            
            # Get position - Position object has top_left, top_right, bottom_left, bottom_right
            position = aztec.position
            points = []
            x, y, w, h = 0, 0, 0, 0
            
            if position:
                # Extract corner points
                tl = (int(position.top_left.x), int(position.top_left.y))
                tr = (int(position.top_right.x), int(position.top_right.y))
                br = (int(position.bottom_right.x), int(position.bottom_right.y))
                bl = (int(position.bottom_left.x), int(position.bottom_left.y))
                
                points = [tl, tr, br, bl]
                
                # Calculate bounding box
                x = min(p[0] for p in points)
                y = min(p[1] for p in points)
                w = max(p[0] for p in points) - x
                h = max(p[1] for p in points) - y
            
            decoded_data_list.append(aztec_data)
            
            # Print details
            print(f"🎯 Aztec Code #{i}")
            print(f"   Data: {aztec_data}")
            print(f"   Type: {aztec_type}")
            print(f"   Position: (x={x}, y={y})")
            print(f"   Size: {w}x{h} pixels")
            print(f"   Data Length: {len(aztec_data)} characters")
            
            # Detect content type
            if aztec_data.startswith('http://') or aztec_data.startswith('https://'):
                print(f"   Content Type: 🌐 URL")
            elif '@' in aztec_data and '.' in aztec_data:
                print(f"   Content Type: 📧 Email/Contact")
            elif aztec_data.isdigit():
                print(f"   Content Type: 🔢 Numeric ID")
            else:
                print(f"   Content Type: 📝 Text/Data")
            
            print("-" * 70)
            
            # Draw on image if position available
            if points and len(points) >= 4:
                # Draw polygon
                for j in range(len(points)):
                    cv2.line(image, points[j], points[(j+1) % len(points)], (0, 255, 0), 3)
                
                # Draw rectangle
                cv2.rectangle(image, (x, y), (x + w, y + h), (255, 0, 0), 2)
                
                # Add text label
                label = f"AZTEC-{i}"
                cv2.putText(image, label, (x, y - 10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
        
        # Save annotated image
        output_path = "aztec_code_decoded.png"
        cv2.imwrite(output_path, image)
        print(f"\n💾 Annotated image saved: {output_path}")
        
        # Display
        cv2.imshow("Aztec Code Detection", image)
        print("\n👁️  Press any key to close the window...")
        cv2.waitKey(0)
        cv2.destroyAllWindows()
        
        return decoded_data_list
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    # Change this to your image path
    image_file = "aztec-code.png"
    
    # Decode the Aztec code
    results = decode_aztec_code(image_file)
    
    if results:
        print("\n" + "="*70)
        print("SUMMARY - ALL DECODED DATA")
        print("="*70)
        for i, data in enumerate(results, 1):
            print(f"{i}. {data}")