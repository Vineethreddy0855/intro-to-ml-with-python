"""
Cloud Function to convert XLSB files to XLSX with formatting and colors preserved.

This function can be deployed to:
- Google Cloud Functions
- AWS Lambda
- Azure Functions
"""

import base64
import io
import logging
from typing import Dict, Any, Optional
from pyxlsb import open_workbook
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Border, Side, Alignment, Protection
from openpyxl.utils import get_column_letter

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def rgb_to_hex(rgb: Optional[tuple]) -> Optional[str]:
    """Convert RGB tuple to hex color string."""
    if not rgb or len(rgb) < 3:
        return None
    try:
        return f"{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}"
    except (TypeError, ValueError):
        return None


def convert_xlsb_to_xlsx(xlsb_data: bytes) -> bytes:
    """
    Convert XLSB file to XLSX format while preserving formatting and colors.
    
    Args:
        xlsb_data: Binary content of the XLSB file
        
    Returns:
        Binary content of the converted XLSX file
    """
    logger.info("Starting XLSB to XLSX conversion")
    
    xlsb_stream = io.BytesIO(xlsb_data)
    xlsx_workbook = Workbook()
    
    # Remove default sheet
    if 'Sheet' in xlsx_workbook.sheetnames:
        del xlsx_workbook['Sheet']
    
    try:
        with open_workbook(xlsb_stream) as wb:
            for sheet_name in wb.sheets:
                logger.info(f"Processing sheet: {sheet_name}")
                
                with wb.get_sheet(sheet_name) as sheet:
                    # Create new worksheet
                    ws = xlsx_workbook.create_sheet(title=sheet_name)
                    
                    # Track merged cells
                    merged_cells = []
                    
                    # Process all rows
                    for row_idx, row in enumerate(sheet.rows(), start=1):
                        for col_idx, cell in enumerate(row, start=1):
                            if cell.v is not None:  # Cell has value
                                xlsx_cell = ws.cell(row=row_idx, column=col_idx)
                                
                                # Set cell value
                                xlsx_cell.value = cell.v
                                
                                # Copy formatting if available
                                if hasattr(cell, 'style') and cell.style:
                                    style = cell.style
                                    
                                    # Font formatting
                                    if hasattr(style, 'font'):
                                        font_attrs = {}
                                        if hasattr(style.font, 'name'):
                                            font_attrs['name'] = style.font.name
                                        if hasattr(style.font, 'size'):
                                            font_attrs['size'] = style.font.size
                                        if hasattr(style.font, 'bold'):
                                            font_attrs['bold'] = style.font.bold
                                        if hasattr(style.font, 'italic'):
                                            font_attrs['italic'] = style.font.italic
                                        if hasattr(style.font, 'color'):
                                            color_hex = rgb_to_hex(style.font.color)
                                            if color_hex:
                                                font_attrs['color'] = color_hex
                                        
                                        if font_attrs:
                                            xlsx_cell.font = Font(**font_attrs)
                                    
                                    # Fill/Background color
                                    if hasattr(style, 'fill') and hasattr(style.fill, 'bg_color'):
                                        bg_color = rgb_to_hex(style.fill.bg_color)
                                        if bg_color and bg_color != 'FFFFFF':
                                            xlsx_cell.fill = PatternFill(
                                                start_color=bg_color,
                                                end_color=bg_color,
                                                fill_type='solid'
                                            )
                                    
                                    # Alignment
                                    if hasattr(style, 'alignment'):
                                        align_attrs = {}
                                        if hasattr(style.alignment, 'horizontal'):
                                            align_attrs['horizontal'] = style.alignment.horizontal
                                        if hasattr(style.alignment, 'vertical'):
                                            align_attrs['vertical'] = style.alignment.vertical
                                        if hasattr(style.alignment, 'wrap_text'):
                                            align_attrs['wrap_text'] = style.alignment.wrap_text
                                        
                                        if align_attrs:
                                            xlsx_cell.alignment = Alignment(**align_attrs)
                                    
                                    # Borders
                                    if hasattr(style, 'border'):
                                        border_attrs = {}
                                        for side_name in ['left', 'right', 'top', 'bottom']:
                                            if hasattr(style.border, side_name):
                                                side = getattr(style.border, side_name)
                                                if side:
                                                    border_attrs[side_name] = Side(style='thin')
                                        
                                        if border_attrs:
                                            xlsx_cell.border = Border(**border_attrs)
                                    
                                    # Number format
                                    if hasattr(style, 'number_format'):
                                        xlsx_cell.number_format = style.number_format
                    
                    # Copy column widths
                    if hasattr(sheet, 'cols'):
                        for col in sheet.cols:
                            if hasattr(col, 'width') and col.width:
                                col_letter = get_column_letter(col.index + 1)
                                ws.column_dimensions[col_letter].width = col.width / 256
                    
                    # Copy row heights
                    if hasattr(sheet, 'rows'):
                        for row_idx, row in enumerate(sheet.rows(), start=1):
                            if hasattr(row, 'height') and row.height:
                                ws.row_dimensions[row_idx].height = row.height
        
        # Save to bytes
        output_stream = io.BytesIO()
        xlsx_workbook.save(output_stream)
        output_stream.seek(0)
        
        logger.info("Conversion completed successfully")
        return output_stream.read()
        
    except Exception as e:
        logger.error(f"Error during conversion: {str(e)}")
        raise


def xlsb_to_xlsx_http(request):
    """
    HTTP Cloud Function entry point for GCP.
    
    Expected request format:
    {
        "file_content": "base64_encoded_xlsb_file",
        "filename": "optional_filename.xlsb"
    }
    
    Returns:
    {
        "success": true,
        "file_content": "base64_encoded_xlsx_file",
        "filename": "converted_filename.xlsx"
    }
    """
    try:
        request_json = request.get_json(silent=True)
        
        if not request_json or 'file_content' not in request_json:
            return {
                'success': False,
                'error': 'Missing file_content in request body'
            }, 400
        
        # Decode base64 file content
        xlsb_data = base64.b64decode(request_json['file_content'])
        
        # Convert
        xlsx_data = convert_xlsb_to_xlsx(xlsb_data)
        
        # Encode result
        xlsx_base64 = base64.b64encode(xlsx_data).decode('utf-8')
        
        # Generate output filename
        input_filename = request_json.get('filename', 'file.xlsb')
        output_filename = input_filename.rsplit('.', 1)[0] + '.xlsx'
        
        return {
            'success': True,
            'file_content': xlsx_base64,
            'filename': output_filename
        }, 200
        
    except Exception as e:
        logger.error(f"Error processing request: {str(e)}")
        return {
            'success': False,
            'error': str(e)
        }, 500


def lambda_handler(event, context):
    """
    AWS Lambda entry point.
    
    Expected event format:
    {
        "body": "{\"file_content\": \"base64_encoded_xlsb_file\", \"filename\": \"file.xlsb\"}"
    }
    """
    import json
    
    try:
        body = json.loads(event.get('body', '{}'))
        
        if 'file_content' not in body:
            return {
                'statusCode': 400,
                'body': json.dumps({
                    'success': False,
                    'error': 'Missing file_content in request body'
                })
            }
        
        # Decode base64 file content
        xlsb_data = base64.b64decode(body['file_content'])
        
        # Convert
        xlsx_data = convert_xlsb_to_xlsx(xlsb_data)
        
        # Encode result
        xlsx_base64 = base64.b64encode(xlsx_data).decode('utf-8')
        
        # Generate output filename
        input_filename = body.get('filename', 'file.xlsb')
        output_filename = input_filename.rsplit('.', 1)[0] + '.xlsx'
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'success': True,
                'file_content': xlsx_base64,
                'filename': output_filename
            })
        }
        
    except Exception as e:
        logger.error(f"Error processing request: {str(e)}")
        return {
            'statusCode': 500,
            'body': json.dumps({
                'success': False,
                'error': str(e)
            })
        }


def azure_main(req) -> Dict[str, Any]:
    """
    Azure Functions entry point.
    
    Expected request format:
    {
        "file_content": "base64_encoded_xlsb_file",
        "filename": "optional_filename.xlsb"
    }
    """
    import json
    
    try:
        req_body = req.get_json()
        
        if not req_body or 'file_content' not in req_body:
            return {
                'success': False,
                'error': 'Missing file_content in request body'
            }
        
        # Decode base64 file content
        xlsb_data = base64.b64decode(req_body['file_content'])
        
        # Convert
        xlsx_data = convert_xlsb_to_xlsx(xlsb_data)
        
        # Encode result
        xlsx_base64 = base64.b64encode(xlsx_data).decode('utf-8')
        
        # Generate output filename
        input_filename = req_body.get('filename', 'file.xlsb')
        output_filename = input_filename.rsplit('.', 1)[0] + '.xlsx'
        
        return {
            'success': True,
            'file_content': xlsx_base64,
            'filename': output_filename
        }
        
    except Exception as e:
        logger.error(f"Error processing request: {str(e)}")
        return {
            'success': False,
            'error': str(e)
        }


if __name__ == "__main__":
    # Local testing
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python main.py <input_xlsb_file> [output_xlsx_file]")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else input_file.rsplit('.', 1)[0] + '.xlsx'
    
    print(f"Converting {input_file} to {output_file}...")
    
    with open(input_file, 'rb') as f:
        xlsb_data = f.read()
    
    xlsx_data = convert_xlsb_to_xlsx(xlsb_data)
    
    with open(output_file, 'wb') as f:
        f.write(xlsx_data)
    
    print(f"Conversion complete! Output saved to {output_file}")
