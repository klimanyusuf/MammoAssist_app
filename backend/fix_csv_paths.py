"""
MammoAssist - Fix CSV Paths
Maps CSV image paths to actual DICOM files in the CBIS-DDSM-Data folder
"""

import pandas as pd
import os
import glob

# Configuration
BASE_DIR = "C:/Users/Kyle/Desktop/CBIS-DDSM-Data"
CSV_DIR = "C:/Users/Kyle/Desktop/mammoassist-fullstack/backend/csv"

# List of CSV files to fix
csv_files = [
    "mass_case_description_train_set.csv",
    "mass_case_description_test_set.csv",
    "calc_case_description_train_set.csv",
    "calc_case_description_test_set.csv"
]

def find_dicom_file(folder_path):
    """Find the first .dcm file in a folder"""
    if not os.path.exists(folder_path):
        return None
    
    # Look for .dcm files
    dcm_files = [f for f in os.listdir(folder_path) if f.endswith('.dcm')]
    
    if dcm_files:
        return dcm_files[0]
    
    # Try common names
    common_names = ['1-1.dcm', '000000.dcm', '1.dcm']
    for name in common_names:
        test_path = os.path.join(folder_path, name)
        if os.path.exists(test_path):
            return name
    
    return None

def fix_csv_file(csv_path, base_dir):
    """Fix paths in a single CSV file"""
    print(f"\n📝 Fixing: {csv_path}")
    
    # Load CSV
    df = pd.read_csv(csv_path)
    print(f"   Total rows: {len(df)}")
    
    # Track stats
    fixed_count = 0
    not_found_count = 0
    
    # Create new column for fixed paths
    new_paths = []
    
    for idx, row in df.iterrows():
        old_path = row['image file path']
        
        # Extract folder name (first part before '/')
        folder_name = old_path.split('/')[0]
        folder_path = os.path.join(base_dir, folder_name)
        
        # Find the actual DICOM file
        dcm_filename = find_dicom_file(folder_path)
        
        if dcm_filename:
            # Build new path: folder_name/dcm_filename
            new_path = f"{folder_name}/{dcm_filename}"
            new_paths.append(new_path)
            fixed_count += 1
        else:
            # Keep old path if not found
            new_paths.append(old_path)
            not_found_count += 1
            print(f"   ⚠️ No .dcm found in: {folder_name}")
    
    # Add new column
    df['fixed_file_path'] = new_paths
    
    # Save with fixed paths
    output_path = csv_path.replace('.csv', '_fixed.csv')
    df.to_csv(output_path, index=False)
    
    print(f"   ✅ Fixed: {fixed_count} rows")
    print(f"   ⚠️ Not found: {not_found_count} rows")
    print(f"   📁 Saved to: {output_path}")
    
    return fixed_count, not_found_count

def main():
    print("=" * 60)
    print("MammoAssist - Fix CSV Paths")
    print("=" * 60)
    print(f"Base directory: {BASE_DIR}")
    print(f"CSV directory: {CSV_DIR}")
    print("=" * 60)
    
    total_fixed = 0
    total_not_found = 0
    
    for csv_file in csv_files:
        csv_path = os.path.join(CSV_DIR, csv_file)
        
        if not os.path.exists(csv_path):
            print(f"⚠️ Skipping: {csv_file} (not found)")
            continue
        
        fixed, not_found = fix_csv_file(csv_path, BASE_DIR)
        total_fixed += fixed
        total_not_found += not_found
    
    print("\n" + "=" * 60)
    print("✅ Summary")
    print("=" * 60)
    print(f"Total fixed: {total_fixed}")
    print(f"Total not found: {total_not_found}")
    print("=" * 60)

if __name__ == "__main__":
    main()