import os
import numpy as np
import pandas as pd
import random

def generate_synthetic_data(num_samples=1500, seed=42):
    np.random.seed(seed)
    random.seed(seed)
    
    # Realistic name pools
    first_names_m = ["Aarav", "Vihaan", "Aditya", "Arjun", "Sai", "Ishaan", "Arav", "Kabir", "Rohan", "Rahul", "Amit", "Nikhil", "Vikram", "Aniket", "Siddharth", "Pranav"]
    first_names_f = ["Aanya", "Diya", "Ananya", "Ira", "Kavya", "Riya", "Sanya", "Pooja", "Neha", "Aditi", "Shruti", "Sneha", "Tanvi", "Prisha", "Ishika", "Meera"]
    last_names = ["Sharma", "Verma", "Kumar", "Singh", "Patel", "Mehra", "Gupta", "Joshi", "Rao", "Nair", "Mishra", "Reddy", "Choudhury", "Das", "Sen", "Chatterjee"]
    
    branches = ["Computer Science", "Information Technology", "Electronics & Communication", "Mechanical", "Civil"]
    branch_weights = [0.35, 0.20, 0.20, 0.15, 0.10]
    
    data = []
    
    for i in range(num_samples):
        student_id = f"S{1000 + i + 1}"
        gender = random.choices(["Male", "Female"], weights=[0.55, 0.45])[0]
        
        if gender == "Male":
            name = f"{random.choice(first_names_m)} {random.choice(last_names)}"
        else:
            name = f"{random.choice(first_names_f)} {random.choice(last_names)}"
            
        age = int(np.clip(np.random.normal(21.5, 0.8), 19, 25))
        branch = random.choices(branches, weights=branch_weights)[0]
        
        # CGPA (normally distributed around 7.8, capped between 5.0 and 10.0)
        cgpa = round(float(np.clip(np.random.normal(7.8, 1.1), 5.0, 10.0)), 2)
        
        # Attendance: correlated slightly with CGPA
        base_attendance = 60 + (cgpa - 5) * 6  # scales from 60 to 90
        attendance = round(float(np.clip(np.random.normal(base_attendance, 8), 50, 100)), 2)
        
        # Skill Score: correlated with CGPA and Branch
        branch_modifier = 10 if branch in ["Computer Science", "Information Technology"] else 0
        skill_score = int(np.clip(np.random.normal(55 + (cgpa - 5) * 6 + branch_modifier, 12), 30, 100))
        
        # Projects: correlated with CGPA and skill score
        projects = int(np.clip(np.random.poisson(1.5 + (cgpa - 5.0) * 0.3 + (skill_score - 50) * 0.02), 0, 5))
        
        # Internships: 0 to 3
        internships = int(np.clip(random.choices([0, 1, 2, 3], weights=[0.60, 0.28, 0.09, 0.03])[0], 0, 3))
        
        # Certifications: 0 to 4
        certifications = int(np.clip(random.choices([0, 1, 2, 3, 4], weights=[0.45, 0.35, 0.12, 0.06, 0.02])[0], 0, 4))
        
        # Aptitude Score: out of 100, correlated with CGPA
        aptitude_score = int(np.clip(np.random.normal(50 + (cgpa - 5) * 8, 12), 30, 100))
        
        # Communication Score: out of 100
        communication_score = int(np.clip(np.random.normal(65, 12), 30, 100))
        
        # Placement calculation score (a combination of skills, cgpa, attendance, etc.)
        # Range is roughly 0 to 1
        pl_score = (
            0.32 * ((cgpa - 5) / 5) + 
            0.18 * ((skill_score - 30) / 70) + 
            0.12 * (attendance / 100) + 
            0.12 * (internships / 3) + 
            0.08 * (certifications / 4) + 
            0.10 * ((aptitude_score - 30) / 70) + 
            0.05 * ((communication_score - 30) / 70) +
            0.03 * (projects / 5)
        )
        
        # Add random noise
        pl_score += np.random.normal(0, 0.06)
        
        # Determine placement status
        # CSS & IT branches have slightly higher chance (industry demand)
        branch_threshold = 0.44 if branch in ["Computer Science", "Information Technology"] else 0.48
        
        if pl_score >= branch_threshold:
            placement_status = "Placed"
        else:
            placement_status = "Not Placed"
            
        data.append({
            "Student_ID": student_id,
            "Student_Name": name,
            "Age": age,
            "Gender": gender,
            "Branch": branch,
            "CGPA": cgpa,
            "Attendance": attendance,
            "Skill_Score": skill_score,
            "Projects": projects,
            "Internships": internships,
            "Certifications": certifications,
            "Aptitude_Score": aptitude_score,
            "Communication_Score": communication_score,
            "Placement_Status": placement_status
        })
        
    df = pd.DataFrame(data)
    
    # ----------------------------------------------------
    # Injecting Anomalies (Nulls, Outliers, Typo types, Duplicates)
    # ----------------------------------------------------
    
    # 1. Missing Values (~2%)
    null_cgpa_indices = np.random.choice(num_samples, size=30, replace=False)
    df.loc[null_cgpa_indices, "CGPA"] = np.nan
    
    null_attendance_indices = np.random.choice(num_samples, size=25, replace=False)
    df.loc[null_attendance_indices, "Attendance"] = np.nan
    
    null_skill_indices = np.random.choice(num_samples, size=20, replace=False)
    df.loc[null_skill_indices, "Skill_Score"] = np.nan
    
    # 2. Outliers
    # Impossible CGPAs
    df.loc[5, "CGPA"] = 12.5
    df.loc[120, "CGPA"] = -1.2
    df.loc[345, "CGPA"] = 15.0
    
    # Impossible Attendance
    df.loc[45, "Attendance"] = 175.5
    df.loc[882, "Attendance"] = 120.0
    df.loc[1105, "Attendance"] = -10.0
    
    # Age outlier
    df.loc[12, "Age"] = 45
    df.loc[500, "Age"] = 17
    df.loc[1111, "Age"] = 62
    
    # 3. Data type anomalies
    # Make Skill_Score a mix of strings (e.g. '85%', ' 72', '55') in some records
    skill_score_list = df["Skill_Score"].tolist()
    for idx in range(100):
        val = skill_score_list[idx]
        if not np.isnan(val):
            if idx % 3 == 0:
                skill_score_list[idx] = f"{int(val)}%"
            elif idx % 3 == 1:
                skill_score_list[idx] = f" {int(val)} "
            else:
                skill_score_list[idx] = str(int(val))
    df["Skill_Score"] = skill_score_list
    
    # 4. Duplicates (append 15 rows from the head)
    duplicates = df.head(15).copy()
    df = pd.concat([df, duplicates], ignore_index=True)
    
    # Shuffle slightly to mix duplicates
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    
    return df

if __name__ == "__main__":
    print("Generating raw student performance dataset...")
    df_raw = generate_synthetic_data()
    
    # Ensure data directory exists
    os.makedirs("data", exist_ok=True)
    
    # Save to CSV
    raw_path = "data/student_placement_data_raw.csv"
    df_raw.to_csv(raw_path, index=False)
    
    print(f"Dataset generated and saved to {raw_path}")
    print(f"Total Rows: {df_raw.shape[0]}, Columns: {df_raw.shape[1]}")
    print("\nSample Data:")
    print(df_raw.head())
    print("\nNull Value Counts:")
    print(df_raw.isnull().sum())
