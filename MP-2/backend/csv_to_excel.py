import pandas as pd
import os

# Read CSV file
csv_path = "dataset/plant_recommendation_full.csv"
excel_path = "dataset/plant_recommendation_full.xlsx"

# Read CSV
df = pd.read_csv(csv_path)

# Create Excel file with formatting
with pd.ExcelWriter(excel_path, engine='openpyxl') as writer:
    df.to_excel(writer, sheet_name='Plants', index=False)
    
    # Get the workbook and worksheet
    workbook = writer.book
    worksheet = writer.sheets['Plants']
    
    # Auto-adjust column widths
    for column in worksheet.columns:
        max_length = 0
        column_letter = column[0].column_letter
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = min(max_length + 2, 50)
        worksheet.column_dimensions[column_letter].width = adjusted_width

print(f"✅ Excel file created: {excel_path}")
print(f"📊 Total plants: {len(df)}")
print(f"📋 Columns: {', '.join(df.columns.tolist())}")
