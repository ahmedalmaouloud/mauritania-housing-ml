import pandas as pd
import json
import os
import numpy as np

data_dir = "data"

standard_columns = [
    'url', 'titre', 'type_bien', 'type_annonce', 'prix', 'devise', 
    'surface_m2', 'nb_chambres', 'nb_salons', 'nb_sdb', 
    'quartier', 'ville', 'description', 'caracteristiques', 
    'source', 'date_publication'
]

def load_csv_file(filepath):
    """Load a CSV file and return a DataFrame"""
    try:
        df = pd.read_csv(filepath, encoding='utf-8')
        return df
    except Exception as e:
        print(f"Error loading {filepath}: {e}")
        return pd.DataFrame()

def load_json_file(filepath):
    """Load a JSON file and return a DataFrame"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        df = pd.DataFrame(data)
        return df
    except Exception as e:
        print(f"Error loading {filepath}: {e}")
        return pd.DataFrame()

def standardize_columns(df, source_name):
    """Standardize column names and add source if not present"""
    standardized = pd.DataFrame()
    
    column_mapping = {
        'url': 'url',
        'titre': 'titre',
        'type_bien': 'type_bien',
        'type_annonce': 'type_annonce',
        'prix': 'prix',
        'prix_mru': 'prix',
        'devise': 'devise',
        'surface_m2': 'surface_m2',
        'nb_chambres': 'nb_chambres',
        'nb_salons': 'nb_salons',
        'nb_sdb': 'nb_sdb',
        'quartier': 'quartier',
        'ville': 'ville',
        'description': 'description',
        'caracteristiques': 'caracteristiques',
        'source': 'source',
        'date_publication': 'date_publication',
        'type': 'type_bien',
        'subcategory': 'subcategory'
    }
    
    for old_col, new_col in column_mapping.items():
        if old_col in df.columns:
            standardized[new_col] = df[old_col]
    
    # Add source if not present
    if 'source' not in standardized.columns or standardized['source'].isna().all():
        standardized['source'] = source_name
    
    # Ensure all standard columns exist
    for col in standard_columns:
        if col not in standardized.columns:
            standardized[col] = None

    if 'prix' in standardized.columns:
        standardized['prix'] = pd.to_numeric(standardized['prix'], errors='coerce').astype(float)

        if 'devise' in standardized.columns:
            mro_mask = standardized['devise'].astype(str).str.upper() == 'MRO'
            standardized.loc[mro_mask, 'prix'] = standardized.loc[mro_mask, 'prix'] / 10
            standardized.loc[mro_mask, 'devise'] = 'MRU'

    return standardized[standard_columns]

def merge_all_datasets():
    """Merge all data files into a single dataset"""
    all_dataframes = []
    
    files = [
        ('afribaba.csv', 'csv', 'afribaba'),
        ('lagence.csv', 'csv', 'lagence'),
        ('mauri_home_properties.csv', 'csv', 'mauri_home'),
        ('untoit_50.csv', 'csv', 'untoitenrim'),
        ('voursa.csv', 'csv', 'voursa'),
        ('lagence_mr_properties.json', 'json', 'lagence_mr'),
    ]
    
    for filename, file_type, source_name in files:
        filepath = os.path.join(data_dir, filename)
        
        if not os.path.exists(filepath):
            print(f"File not found: {filepath}")
            continue
            
        print(f"Processing: {filename}")
        
        if file_type == 'csv':
            df = load_csv_file(filepath)
        else:
            df = load_json_file(filepath)
        
        if not df.empty:
            df_std = standardize_columns(df, source_name)
            all_dataframes.append(df_std)
            print(f"  - Loaded {len(df_std)} rows")
        else:
            print(f"  - Failed to load or empty")
    
    # Merge all dataframes
    if all_dataframes:
        merged_df = pd.concat(all_dataframes, ignore_index=True)
        print(f"\nTotal rows before deduplication: {len(merged_df)}")
        
        # Remove duplicates based on URL
        # Keep the firstt occurrencee (which may have more complete data)
        merged_df = merged_df.drop_duplicates(subset=['url'], keep='first')
        print(f"Total rows after removing duplicates: {len(merged_df)}")
        
        output_path = os.path.join(data_dir, 'merged_dataset.csv')
        merged_df.to_csv(output_path, index=False, encoding='utf-8')
        print(f"\nMerged dataset saved to: {output_path}")
        
        print("\n=== Summary ===")
        print(f"Total properties: {len(merged_df)}")
        print(f"\nProperties by source:")
        print(merged_df['source'].value_counts())
        print(f"\nProperty types:")
        print(merged_df['type_bien'].value_counts().head(10))
        
        return merged_df
    else:
        print("No data to merge!")
        return None

if __name__ == "__main__":
    merged_df = merge_all_datasets()
