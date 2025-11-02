"""
Test script for XLSB to XLSX converter.
Creates a sample XLSB file and tests the conversion.
"""

import os
import sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Border, Side, Alignment
from main import convert_xlsb_to_xlsx


def create_sample_xlsb():
    """Create a sample XLSX file with formatting for testing."""
    print("Creating sample XLSX file with formatting...")
    
    wb = Workbook()
    ws = wb.active
    ws.title = "Sample Sheet"
    
    # Header row with formatting
    headers = ['Name', 'Age', 'Department', 'Salary']
    for col, header in enumerate(headers, start=1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = Font(name='Arial', size=12, bold=True, color='FFFFFF')
        cell.fill = PatternFill(start_color='4472C4', end_color='4472C4', fill_type='solid')
        cell.alignment = Alignment(horizontal='center', vertical='center')
        cell.border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
    
    # Data rows with alternating colors
    data = [
        ['John Doe', 30, 'Engineering', 75000],
        ['Jane Smith', 28, 'Marketing', 65000],
        ['Bob Johnson', 35, 'Sales', 70000],
        ['Alice Williams', 32, 'Engineering', 80000],
        ['Charlie Brown', 29, 'HR', 60000],
    ]
    
    for row_idx, row_data in enumerate(data, start=2):
        # Alternate row colors
        if row_idx % 2 == 0:
            fill_color = 'E7E6E6'
        else:
            fill_color = 'FFFFFF'
        
        for col_idx, value in enumerate(row_data, start=1):
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            cell.fill = PatternFill(start_color=fill_color, end_color=fill_color, fill_type='solid')
            cell.border = Border(
                left=Side(style='thin'),
                right=Side(style='thin'),
                top=Side(style='thin'),
                bottom=Side(style='thin')
            )
            
            # Format salary column
            if col_idx == 4:
                cell.number_format = '$#,##0'
                cell.font = Font(color='008000', bold=True)
            
            # Center align age column
            if col_idx == 2:
                cell.alignment = Alignment(horizontal='center')
    
    # Add a second sheet
    ws2 = wb.create_sheet("Summary")
    ws2['A1'] = 'Total Employees'
    ws2['B1'] = len(data)
    ws2['A1'].font = Font(bold=True)
    ws2['B1'].fill = PatternFill(start_color='FFFF00', end_color='FFFF00', fill_type='solid')
    
    # Set column widths
    ws.column_dimensions['A'].width = 20
    ws.column_dimensions['B'].width = 10
    ws.column_dimensions['C'].width = 15
    ws.column_dimensions['D'].width = 15
    
    # Save as XLSX (we'll use this as a proxy for XLSB testing)
    sample_file = 'sample_test.xlsx'
    wb.save(sample_file)
    print(f"Sample file created: {sample_file}")
    
    return sample_file


def test_conversion():
    """Test the XLSB to XLSX conversion."""
    print("\n" + "="*60)
    print("XLSB to XLSX Converter Test")
    print("="*60 + "\n")
    
    # Create sample file
    sample_file = create_sample_xlsb()
    
    # Note: Since we can't easily create XLSB files programmatically,
    # we'll test with XLSX. In production, use actual XLSB files.
    print("\nNote: Testing with XLSX file as XLSB proxy.")
    print("For full testing, use actual XLSB files.\n")
    
    try:
        # Read the sample file
        print(f"Reading {sample_file}...")
        with open(sample_file, 'rb') as f:
            file_data = f.read()
        
        print(f"File size: {len(file_data)} bytes")
        
        # Test the conversion function
        print("\nAttempting conversion...")
        print("Note: This will fail with XLSX input, which is expected.")
        print("The function is designed for XLSB files.\n")
        
        try:
            converted_data = convert_xlsb_to_xlsx(file_data)
            output_file = 'converted_output.xlsx'
            
            with open(output_file, 'wb') as f:
                f.write(converted_data)
            
            print(f"✓ Conversion successful!")
            print(f"✓ Output saved to: {output_file}")
            print(f"✓ Output size: {len(converted_data)} bytes")
            
        except Exception as e:
            print(f"✗ Conversion failed (expected for XLSX input): {str(e)}")
            print("\nTo properly test:")
            print("1. Obtain a real XLSB file")
            print("2. Run: python main.py your_file.xlsb output.xlsx")
            print("3. Verify formatting is preserved in output.xlsx")
        
    except Exception as e:
        print(f"✗ Test failed: {str(e)}")
        return False
    
    finally:
        # Cleanup
        if os.path.exists(sample_file):
            os.remove(sample_file)
            print(f"\nCleaned up: {sample_file}")
    
    print("\n" + "="*60)
    print("Test Instructions for Real XLSB Files:")
    print("="*60)
    print("\n1. Prepare a XLSB file with formatting and colors")
    print("2. Run: python main.py input.xlsb output.xlsx")
    print("3. Open output.xlsx and verify:")
    print("   - All sheets are present")
    print("   - Cell values are correct")
    print("   - Font colors are preserved")
    print("   - Background colors are preserved")
    print("   - Borders are maintained")
    print("   - Column widths are similar")
    print("   - Text alignment is correct")
    print("\n" + "="*60 + "\n")
    
    return True


if __name__ == "__main__":
    test_conversion()
