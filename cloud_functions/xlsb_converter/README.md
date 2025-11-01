# XLSB to XLSX Converter Cloud Function

A cloud function that converts Excel Binary Workbook (.xlsb) files to Excel Open XML Workbook (.xlsx) format while preserving formatting, colors, fonts, borders, and other styling.

## Features

- ✅ Converts XLSB to XLSX format
- ✅ Preserves cell formatting (fonts, colors, borders, alignment)
- ✅ Maintains background/fill colors
- ✅ Keeps font colors and styles (bold, italic)
- ✅ Preserves column widths and row heights
- ✅ Supports multiple sheets
- ✅ Compatible with Google Cloud Functions, AWS Lambda, and Azure Functions

## Supported Cloud Platforms

### Google Cloud Functions (GCP)
- Runtime: Python 3.11
- Entry point: `xlsb_to_xlsx_http`
- Trigger: HTTP

### AWS Lambda
- Runtime: Python 3.11
- Handler: `main.lambda_handler`
- Trigger: API Gateway or direct invocation

### Azure Functions
- Runtime: Python 3.11
- Entry point: `azure_main`
- Trigger: HTTP

## Installation

### Prerequisites
- Python 3.11 or higher
- Cloud platform CLI tools (gcloud, aws-cli, or azure-cli)

### Local Setup

```bash
cd cloud_functions/xlsb_converter
pip install -r requirements.txt
```

## Deployment

### Google Cloud Functions

```bash
# Make the script executable
chmod +x deploy_gcp.sh

# Deploy (replace with your project ID and region)
./deploy_gcp.sh your-project-id us-central1
```

Or manually:

```bash
gcloud functions deploy xlsb-to-xlsx-converter \
  --gen2 \
  --runtime=python311 \
  --region=us-central1 \
  --source=. \
  --entry-point=xlsb_to_xlsx_http \
  --trigger-http \
  --allow-unauthenticated \
  --memory=512MB \
  --timeout=540s
```

### AWS Lambda

```bash
# Make the script executable
chmod +x deploy_aws.sh

# Deploy (replace with your function name, region, and role ARN)
./deploy_aws.sh xlsb-to-xlsx-converter us-east-1 arn:aws:iam::YOUR_ACCOUNT_ID:role/lambda-role
```

### Azure Functions

```bash
# Create a function app (one-time setup)
az functionapp create \
  --resource-group your-resource-group \
  --consumption-plan-location eastus \
  --runtime python \
  --runtime-version 3.11 \
  --functions-version 4 \
  --name xlsb-converter-app \
  --storage-account yourstorageaccount

# Deploy
func azure functionapp publish xlsb-converter-app
```

## Usage

### API Request Format

Send a POST request with JSON body:

```json
{
  "file_content": "base64_encoded_xlsb_file_content",
  "filename": "example.xlsb"
}
```

### API Response Format

Success response:

```json
{
  "success": true,
  "file_content": "base64_encoded_xlsx_file_content",
  "filename": "example.xlsx"
}
```

Error response:

```json
{
  "success": false,
  "error": "Error message"
}
```

### Example: Python Client

```python
import base64
import requests
import json

# Read XLSB file
with open('input.xlsb', 'rb') as f:
    xlsb_data = f.read()

# Encode to base64
xlsb_base64 = base64.b64encode(xlsb_data).decode('utf-8')

# Prepare request
payload = {
    'file_content': xlsb_base64,
    'filename': 'input.xlsb'
}

# Call cloud function
response = requests.post(
    'https://YOUR_CLOUD_FUNCTION_URL',
    json=payload,
    headers={'Content-Type': 'application/json'}
)

# Process response
if response.status_code == 200:
    result = response.json()
    if result['success']:
        # Decode and save XLSX file
        xlsx_data = base64.b64decode(result['file_content'])
        with open('output.xlsx', 'wb') as f:
            f.write(xlsx_data)
        print(f"Conversion successful! Saved as {result['filename']}")
    else:
        print(f"Error: {result['error']}")
else:
    print(f"HTTP Error: {response.status_code}")
```

### Example: cURL

```bash
# Encode file to base64
FILE_CONTENT=$(base64 -w 0 input.xlsb)

# Call cloud function
curl -X POST https://YOUR_CLOUD_FUNCTION_URL \
  -H "Content-Type: application/json" \
  -d "{\"file_content\": \"$FILE_CONTENT\", \"filename\": \"input.xlsb\"}" \
  -o response.json

# Extract and decode the result
python3 -c "
import json
import base64

with open('response.json', 'r') as f:
    result = json.load(f)

if result['success']:
    xlsx_data = base64.b64decode(result['file_content'])
    with open('output.xlsx', 'wb') as f:
        f.write(xlsx_data)
    print('Conversion successful!')
else:
    print(f\"Error: {result['error']}\")
"
```

### Example: JavaScript/Node.js

```javascript
const fs = require('fs');
const axios = require('axios');

async function convertXlsb(inputPath, outputPath) {
  // Read and encode file
  const xlsbData = fs.readFileSync(inputPath);
  const xlsbBase64 = xlsbData.toString('base64');
  
  // Call cloud function
  const response = await axios.post('https://YOUR_CLOUD_FUNCTION_URL', {
    file_content: xlsbBase64,
    filename: 'input.xlsb'
  });
  
  if (response.data.success) {
    // Decode and save result
    const xlsxData = Buffer.from(response.data.file_content, 'base64');
    fs.writeFileSync(outputPath, xlsxData);
    console.log(`Conversion successful! Saved as ${response.data.filename}`);
  } else {
    console.error(`Error: ${response.data.error}`);
  }
}

convertXlsb('input.xlsb', 'output.xlsx');
```

## Local Testing

You can test the converter locally without deploying:

```bash
python main.py input.xlsb output.xlsx
```

## Formatting Preservation

The converter preserves the following formatting elements:

### Cell Formatting
- ✅ Font name, size, bold, italic
- ✅ Font color
- ✅ Background/fill color
- ✅ Cell borders (top, bottom, left, right)
- ✅ Text alignment (horizontal, vertical)
- ✅ Text wrapping
- ✅ Number formats

### Sheet Formatting
- ✅ Column widths
- ✅ Row heights
- ✅ Multiple sheets/worksheets

### Limitations
- Merged cells: Partial support (values preserved, merge ranges may need adjustment)
- Charts and images: Not preserved (XLSB limitation)
- Macros: Not supported (security restriction)
- Complex formulas: May need validation after conversion

## Configuration

### Memory and Timeout

Adjust based on your file sizes:

**Google Cloud Functions:**
```bash
--memory=512MB    # Increase for larger files (up to 8GB)
--timeout=540s    # Maximum 540s for HTTP functions
```

**AWS Lambda:**
```bash
--memory-size 512  # Increase for larger files (up to 10240 MB)
--timeout 300      # Maximum 900s
```

**Azure Functions:**
- Edit `host.json` to adjust timeout
- Memory is automatically scaled

## Troubleshooting

### Error: "Missing file_content in request body"
- Ensure your request includes the `file_content` field with base64-encoded data

### Error: "Timeout"
- Increase function timeout settings
- Increase memory allocation
- Consider splitting large files

### Error: "Memory limit exceeded"
- Increase memory allocation in deployment settings
- Process files in smaller batches

### Formatting not preserved
- Check that the source XLSB file contains the formatting
- Some complex formatting may not be fully supported by pyxlsb library

## Dependencies

- `pyxlsb==1.0.10` - Read XLSB files
- `openpyxl==3.1.2` - Write XLSX files with formatting
- `functions-framework==3.5.0` - Local testing framework

## License

This cloud function is provided as-is for use in your projects.

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review cloud platform logs
3. Test locally with `python main.py input.xlsb output.xlsx`
4. Verify input file is valid XLSB format

## Performance Tips

1. **Optimize file size**: Remove unnecessary sheets or data before conversion
2. **Batch processing**: For multiple files, consider parallel invocations
3. **Caching**: Cache converted files if the same files are converted frequently
4. **Memory allocation**: Start with 512MB and increase if needed
5. **Regional deployment**: Deploy in regions close to your users

## Security Considerations

- Use authentication for production deployments
- Validate file sizes before processing
- Implement rate limiting
- Scan uploaded files for malware
- Use environment variables for sensitive configuration
- Enable logging and monitoring

## Next Steps

1. Deploy to your preferred cloud platform
2. Test with sample XLSB files
3. Integrate into your application
4. Set up monitoring and alerts
5. Configure authentication and authorization
