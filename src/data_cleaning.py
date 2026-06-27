import os
import numpy as np
import pandas as pd

def parse_skill_score(val):
    if pd.isna(val) or val is None:
        return np.nan
    if isinstance(val, (int, float)):
        return float(val)
    # If string, clean it
    val_str = str(val).strip()
    if val_str.endswith('%'):
        val_str = val_str[:-1].strip()
    try:
        return float(val_str)
    except ValueError:
        return np.nan

def clean_data(raw_path, clean_path):
    print("Loading raw dataset...")
    df = pd.read_csv(raw_path)
    initial_shape = df.shape
    print(f"Initial Shape: {initial_shape}")
    
    # ----------------------------------------------------
    # 1. Handle Duplicates
    # ----------------------------------------------------
    duplicates_count = df.duplicated().sum()
    print(f"Found {duplicates_count} duplicate rows.")
    df = df.drop_duplicates()
    print(f"Shape after removing duplicates: {df.shape}")
    
    # ----------------------------------------------------
    # 2. Fix Data Types & Parsing Inconsistencies
    # ----------------------------------------------------
    # Parse Skill_Score to numeric floats first
    df["Skill_Score"] = df["Skill_Score"].apply(parse_skill_score)
    
    # ----------------------------------------------------
    # 3. Detect and Treat Outliers
    # ----------------------------------------------------
    print("\nTreating Outliers...")
    
    # Age: Undergrads should be between 18 and 30.
    # Count outliers
    age_outliers = df[(df["Age"] < 18) | (df["Age"] > 30)].index
    print(f"Found {len(age_outliers)} Age outliers. Replacing with median.")
    # Calculate median of valid ages
    median_age = df.loc[(df["Age"] >= 18) & (df["Age"] <= 30), "Age"].median()
    df.loc[age_outliers, "Age"] = median_age
    
    # CGPA: Must be between 0.0 and 10.0
    cgpa_outliers = df[(df["CGPA"] < 0) | (df["CGPA"] > 10)].index
    print(f"Found {len(cgpa_outliers)} CGPA outliers. Replacing with median of valid values.")
    median_cgpa = df.loc[(df["CGPA"] >= 0) & (df["CGPA"] <= 10), "CGPA"].median()
    df.loc[cgpa_outliers, "CGPA"] = median_cgpa
    
    # Attendance: Must be between 0 and 100
    att_outliers = df[(df["Attendance"] < 0) | (df["Attendance"] > 100)].index
    print(f"Found {len(att_outliers)} Attendance outliers. Replacing with median of valid values.")
    median_att = df.loc[(df["Attendance"] >= 0) & (df["Attendance"] <= 100), "Attendance"].median()
    df.loc[att_outliers, "Attendance"] = median_att
    
    # Skill Score: Must be between 0 and 100
    skill_outliers = df[(df["Skill_Score"] < 0) | (df["Skill_Score"] > 100)].index
    print(f"Found {len(skill_outliers)} Skill_Score outliers. Replacing with median of valid values.")
    median_skill = df.loc[(df["Skill_Score"] >= 0) & (df["Skill_Score"] <= 100), "Skill_Score"].median()
    df.loc[skill_outliers, "Skill_Score"] = median_skill

    # ----------------------------------------------------
    # 4. Handle Missing Values
    # ----------------------------------------------------
    print("\nHandling Missing Values...")
    print("Null counts before imputation:")
    print(df.isnull().sum()[df.isnull().sum() > 0])
    
    # Calculate medians on the cleaner datasets (without extreme outliers)
    impute_values = {
        "CGPA": df["CGPA"].median(),
        "Attendance": df["Attendance"].median(),
        "Skill_Score": df["Skill_Score"].median()
    }
    
    for col, val in impute_values.items():
        missing_count = df[col].isnull().sum()
        if missing_count > 0:
            df[col] = df[col].fillna(val)
            print(f"Imputed {missing_count} missing values in {col} with median: {val:.2f}")
            
    # ----------------------------------------------------
    # 5. Fix/Enforce Final Data Types
    # ----------------------------------------------------
    # Ensure ID and categorical are strings
    df["Student_ID"] = df["Student_ID"].astype(str)
    df["Student_Name"] = df["Student_Name"].astype(str)
    df["Gender"] = df["Gender"].astype(str)
    df["Branch"] = df["Branch"].astype(str)
    df["Placement_Status"] = df["Placement_Status"].astype(str)
    
    # Cast numericals
    df["Age"] = df["Age"].astype(int)
    df["CGPA"] = df["CGPA"].astype(float)
    df["Attendance"] = df["Attendance"].astype(float)
    df["Skill_Score"] = df["Skill_Score"].astype(int)
    df["Projects"] = df["Projects"].astype(int)
    df["Internships"] = df["Internships"].astype(int)
    df["Certifications"] = df["Certifications"].astype(int)
    df["Aptitude_Score"] = df["Aptitude_Score"].astype(int)
    df["Communication_Score"] = df["Communication_Score"].astype(int)
    
    # Verify cleaning results
    print("\nVerifying cleaned dataset...")
    print(f"Final Shape: {df.shape}")
    print(f"Any remaining missing values? {df.isnull().any().any()}")
    print("\nData Summary:")
    print(df.describe())
    
    # Save the cleaned dataset
    os.makedirs(os.path.dirname(clean_path), exist_ok=True)
    df.to_csv(clean_path, index=False)
    print(f"\nCleaned dataset saved successfully to {clean_path}")

if __name__ == "__main__":
    raw_csv = "data/student_placement_data_raw.csv"
    clean_csv = "data/student_placement_data_cleaned.csv"
    clean_data(raw_csv, clean_csv)
