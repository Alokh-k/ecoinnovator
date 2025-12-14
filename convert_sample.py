"""
Convert sample CSV to Excel format for testing
"""
import pandas as pd

# Read CSV
df = pd.read_csv('sample_input.csv')

# Write to Excel
df.to_excel('sample_input.xlsx', index=False)

print("✓ Converted sample_input.csv to sample_input.xlsx")
print(f"  {len(df)} samples ready for processing")
