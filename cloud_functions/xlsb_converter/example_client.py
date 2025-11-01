"""
Example client for calling the XLSB to XLSX converter cloud function.
"""

import base64
import requests
import json
import sys


def convert_xlsb_file(xlsb_path, output_path, cloud_function_url):
    """
    Convert an XLSB file to XLSX using the cloud function.
    
    Args:
        xlsb_path: Path to input XLSB file
        output_path: Path to save output XLSX file
        cloud_function_url: URL of the deployed cloud function
    """
    print(f"Reading {xlsb_path}...")
    
    # Read and encode the XLSB file
    with open(xlsb_path, 'rb') as f:
        xlsb_data = f.read()
    
    xlsb_base64 = base64.b64encode(xlsb_data).decode('utf-8')
    
    print(f"File size: {len(xlsb_data)} bytes")
    print(f"Encoded size: {len(xlsb_base64)} characters")
    
    # Prepare the request
    payload = {
        'file_content': xlsb_base64,
        'filename': xlsb_path.split('/')[-1]
    }
    
    print(f"\nSending request to {cloud_function_url}...")
    
    try:
        # Call the cloud function
        response = requests.post(
            cloud_function_url,
            json=payload,
            headers={'Content-Type': 'application/json'},
            timeout=300  # 5 minute timeout
        )
        
        print(f"Response status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            
            if result.get('success'):
                # Decode and save the XLSX file
                xlsx_data = base64.b64decode(result['file_content'])
                
                with open(output_path, 'wb') as f:
                    f.write(xlsx_data)
                
                print(f"\n✓ Conversion successful!")
                print(f"✓ Output saved to: {output_path}")
                print(f"✓ Output filename: {result['filename']}")
                print(f"✓ Output size: {len(xlsx_data)} bytes")
                
                return True
            else:
                print(f"\n✗ Conversion failed: {result.get('error', 'Unknown error')}")
                return False
        else:
            print(f"\n✗ HTTP Error: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except requests.exceptions.Timeout:
        print("\n✗ Request timed out. The file may be too large or the function is slow.")
        return False
    except requests.exceptions.RequestException as e:
        print(f"\n✗ Request failed: {str(e)}")
        return False
    except Exception as e:
        print(f"\n✗ Error: {str(e)}")
        return False


def main():
    """Main function."""
    if len(sys.argv) < 3:
        print("Usage: python example_client.py <input.xlsb> <output.xlsx> [cloud_function_url]")
        print("\nExample:")
        print("  python example_client.py input.xlsb output.xlsx https://us-central1-project.cloudfunctions.net/xlsb-converter")
        sys.exit(1)
    
    xlsb_path = sys.argv[1]
    output_path = sys.argv[2]
    
    # Default URL (replace with your actual cloud function URL)
    cloud_function_url = sys.argv[3] if len(sys.argv) > 3 else "https://YOUR_CLOUD_FUNCTION_URL"
    
    if cloud_function_url == "https://YOUR_CLOUD_FUNCTION_URL":
        print("Error: Please provide your cloud function URL as the third argument")
        print("\nExample:")
        print("  python example_client.py input.xlsb output.xlsx https://us-central1-project.cloudfunctions.net/xlsb-converter")
        sys.exit(1)
    
    print("="*60)
    print("XLSB to XLSX Converter - Client")
    print("="*60 + "\n")
    
    success = convert_xlsb_file(xlsb_path, output_path, cloud_function_url)
    
    print("\n" + "="*60)
    
    if success:
        print("Conversion completed successfully!")
        print("\nNext steps:")
        print("1. Open the output file in Excel or LibreOffice")
        print("2. Verify that formatting and colors are preserved")
        print("3. Check that all sheets are present")
    else:
        print("Conversion failed. Please check the error messages above.")
    
    print("="*60 + "\n")
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
