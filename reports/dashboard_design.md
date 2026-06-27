# Power BI Dashboard Design Specification Document

## Project: Student Performance & Placement Prediction
**Author:** Senior Data Analyst & Scientist
**Status:** Completed

---

## 1. Visual Identity & Design System

To ensure a premium, modern user experience, we recommend using a consistent visual theme. This layout avoids generic defaults and focuses on clean typography and harmonized colors.

### Theme Palette (Hex Codes)
*   **Primary Dark (Backgrounds/Headers):** `#1E2A38` (Deep Navy)
*   **Secondary Neutral:** `#37474F` (Slate Grey)
*   **Success Color (Placed):** `#0F9D58` (Forest Green)
*   **Alert Color (Not Placed):** `#DB4437` (Coral Red)
*   **Primary Accent (Data Highlights):** `#4285F4` (Google Blue)
*   **Card Backgrounds:** `#FFFFFF` with a very light border `#E0E0E0` and subtle shadow.
*   **Typography:** Arial / Segoe UI (Clean, high legibility).

---

## 2. Dashboard Structure & Layout Pages

We recommend designing a **3-Page Report Canvas** inside Power BI (16:9 standard ratio).

---

### PAGE 1: Placement KPI Overview (Executive Summary)
**Objective:** Provide a high-level overview of placement rates and candidate volumes for college deans and management.

#### A. Top KPI Cards (Horizontal Ribbon)
*   **Card 1 (Placed Count):** `Count of Placed Students` (Measure: `Total Placed = CALCULATE(COUNT(student[Student_ID]), student[Placement_Status] = "Placed")`)
*   **Card 2 (Placement Rate):** `Placement %` (DAX Measure: `Placement Rate = DIVIDE([Total Placed], COUNT(student[Student_ID]), 0)`)
*   **Card 3 (Average CGPA):** `Average CGPA` (Column: `AVERAGE(student[CGPA])`)
*   **Card 4 (Average Skill Score):** `Average Skill Score` (Column: `AVERAGE(student[Skill_Score])`)

#### B. Visualizations
1.  **Branch-wise Placement Rate (Clustered Bar Chart):**
    *   **Axis:** `Branch`
    *   **Values:** `Placement Rate` (sort descending).
    *   *Formatting:* Use data labels. CS and IT highlighted in Green, core branches in slate blue.
2.  **Placement Status by Gender (Donut Chart):**
    *   **Legend:** `Gender`
    *   **Values:** `Count of Placed Students` (with percentage of total).
3.  **Slicers (Top Right corner):**
    *   `Gender` (Dropdown list)
    *   `Branch` (Multi-select list)

---

### PAGE 2: Academic & Skill Insights (Drilldown)
**Objective:** Dive deep into the relationship between academic scores, practical skills, and recruitment eligibility.

#### A. Visualizations
1.  **Placement Rate by CGPA Buckets (Line Chart):**
    *   **Axis:** `CGPA_Bucket` (Calculated Column in DAX: `CGPA_Bucket = MROUND(student[CGPA], 0.5)`)
    *   **Values:** `Placement Rate`
    *   *Interpretation:* Shows the exponential rise in placement rates above 7.0 CGPA.
2.  **CGPA vs. Skill Score Mapping (Scatter Plot):**
    *   **X-Axis:** `CGPA`
    *   **Y-Axis:** `Skill_Score`
    *   **Legend (Color):** `Placement Status`
    *   *Interpretation:* Highlights the clear clustering in the top right quadrant (High CGPA, High Skill Score = Placed).
3.  **Experiential Learning Impact (Clustered Column Chart):**
    *   **Axis:** `Internships` or `Certifications`
    *   **Legend:** `Placement Status`
    *   **Values:** `Student ID (Count)`
    *   *Interpretation:* Directly displays how the volume of internships and certifications pushes placement odds.

---

### PAGE 3: Student Attendance Analysis & Target Prediction
**Objective:** Focus on student regularity and profile assessment.

#### A. KPI Cards (Sidebar)
*   **Card 1 (Average Attendance):** `Average Attendance %` (Column: `AVERAGE(student[Attendance])`)
*   **Card 2 (Attendance Impact):** Difference in attendance between placed and unplaced. (DAX Measure: `Attendance Impact = CALCULATE(AVERAGE(student[Attendance]), student[Placement_Status] = "Placed") - CALCULATE(AVERAGE(student[Attendance]), student[Placement_Status] = "Not Placed")`)

#### B. Visualizations
1.  **Attendance Distribution (Histogram/Area Chart):**
    *   **Axis:** `Attendance` (grouped in 5% bins).
    *   **Values:** `Count of Students`.
2.  **Placement Predictor Summary Table (Matrix Grid):**
    *   **Rows:** `Branch` -> `Student_Name`
    *   **Columns/Values:** `CGPA`, `Skill_Score`, `Attendance`, `Internships`, `Certifications`, `Placement_Status`
    *   *Conditional Formatting:* Set background color formatting on CGPA (red if < 7.0, green if > 8.0) and Placement Status (green if Placed, red if Not Placed) to help counselors identify at-risk students immediately.

---

## 3. Essential DAX Expressions

Copy and paste these DAX measures into your Power BI model:

```dax
-- Total Student Count
Total Students = COUNT('student_placement_data_cleaned'[Student_ID])

-- Total Placed Students
Total Placed = CALCULATE(
    COUNT('student_placement_data_cleaned'[Student_ID]), 
    'student_placement_data_cleaned'[Placement_Status] = "Placed"
)

-- Placement Rate (%)
Placement Rate = DIVIDE([Total Placed], [Total Students], 0)

-- CGPA Buckets (Calculated Column)
CGPA Bucket = SWITCH(
    TRUE(),
    'student_placement_data_cleaned'[CGPA] < 6.0, "5.0 - 6.0",
    'student_placement_data_cleaned'[CGPA] < 7.0, "6.0 - 7.0",
    'student_placement_data_cleaned'[CGPA] < 8.0, "7.0 - 8.0",
    'student_placement_data_cleaned'[CGPA] < 9.0, "8.0 - 9.0",
    "9.0 - 10.0"
)

-- Attendance Impact (Placed vs Unplaced Difference)
Attendance Impact = 
VAR PlacedAvg = CALCULATE(AVERAGE('student_placement_data_cleaned'[Attendance]), 'student_placement_data_cleaned'[Placement_Status] = "Placed")
VAR UnplacedAvg = CALCULATE(AVERAGE('student_placement_data_cleaned'[Attendance]), 'student_placement_data_cleaned'[Placement_Status] = "Not Placed")
RETURN
PlacedAvg - UnplacedAvg
```
