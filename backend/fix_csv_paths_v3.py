"""
MammoAssist - Fix CSV Paths (Version 3)
Fixes paths for both training and test data
"""

import pandas as pd
import os

# Configuration
BASE_DIR = "C:/Users/Kyle/Desktop/CBIS-DDSM-Data"
CSV_DIR = "C:/Users/Kyle/Desktop/mammoassist-fullstack/backend/csv"

# Get all existing Mass-* folders (both training and test)
existing_folders = set()
if os.path.exists(BASE_DIR):
    for item in os.listdir(BASE_DIR):
        if (item.startswith('Mass-Training_') or item.startswith('Mass-Test_')) and os.path.isdir(os.path.join(BASE_DIR, item)):
            existing_folders.add(item)

print(f"Found {len(existing_folders)} existing Mass-* folders")
print(f"First 5: {list(existing_folders)[:5]}")

def find_dcm_file(folder_path):
    """Find any .dcm file in a folder"""
    if not os.path.exists(folder_path):
        return None
    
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

def fix_csv_file(csv_path, base_dir, csv_type="training"):
    """Fix paths in a CSV file"""
    print(f"\n📝 Fixing: {os.path.basename(csv_path)} ({csv_type})")
    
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
        
        # Check if folder exists
        if folder_name in existing_folders:
            # Find the .dcm file in this folder
            dcm_filename = find_dcm_file(folder_path)
            
            if dcm_filename:
                new_path = f"{folder_name}/{dcm_filename}"
                new_paths.append(new_path)
                fixed_count += 1
            else:
                new_paths.append(old_path)
                not_found_count += 1
                if idx < 10:
                    print(f"   ⚠️ No .dcm found in: {folder_name}")
        else:
            # Folder doesn't exist - skip this row
            new_paths.append(None)  # Mark as invalid
            not_found_count += 1
            if idx < 10:
                print(f"   ⚠️ Folder not found: {folder_name}")
    
    # Add new column
    df['fixed_file_path'] = new_paths
    
    # Remove rows with None (folders that don't exist)
    df_clean = df.dropna(subset=['fixed_file_path'])
    print(f"   🗑️ Removed {len(df) - len(df_clean)} rows with missing folders")
    
    # Save with fixed paths
    output_path = csv_path.replace('.csv', '_fixed.csv')
    df_clean.to_csv(output_path, index=False)
    
    print(f"   ✅ Fixed: {fixed_count} rows")
    print(f"   ⚠️ Not found: {not_found_count} rows")
    print(f"   📁 Saved to: {output_path}")
    print(f"   📊 Final rows: {len(df_clean)}")
    
    return fixed_count, not_found_count

def main():
    print("=" * 60)
    print("MammoAssist - Fix CSV Paths (V3)")
    print("=" * 60)
    print(f"Base directory: {BASE_DIR}")
    print(f"Existing folders: {len(existing_folders)}")
    print("=" * 60)
    
    # Fix both training and test CSVs
    csv_files = [
        ("mass_case_description_train_set.csv", "training"),
        ("mass_case_description_test_set.csv", "test")
    ]
    
    total_fixed = 0
    total_not_found = 0
    
    for csv_file, csv_type in csv_files:
        csv_path = os.path.join(CSV_DIR, csv_file)
        if os.path.exists(csv_path):
            fixed, not_found = fix_csv_file(csv_path, BASE_DIR, csv_type)
            total_fixed += fixed
            total_not_found += not_found
        else:
            print(f"⚠️ Skipping: {csv_file} (not found)")
    
    print("\n" + "=" * 60)
    print("✅ Summary")
    print("=" * 60)
    print(f"Total fixed: {total_fixed}")
    print(f"Total not found: {total_not_found}")
    print("=" * 60)

if __name__ == "__main__":
    main()