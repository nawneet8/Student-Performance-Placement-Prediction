# Student Performance & Placement Prediction Project

An end-to-end Data Science and Business Intelligence solution that analyzes student academic metrics, technical skill sets, certifications, internships, projects, aptitude, communication scores, and regularity to predict placement status and identify key drivers of campus recruitment.

---

## 🚀 Project Overview

The objective of this project is to analyze student attributes to identify patterns impacting recruitment, predict the probability of placement, and provide actionable stakeholders recommendations. 

The project includes:
1.  **Synthetic Data Generation:** Generates 1,500 realistic profiles incorporating academic, technical, behavioral, and demographic features with introduced anomalies.
2.  **Data Cleaning Pipeline:** Performs duplicate removal, median imputation of nulls, data type parsing, and outlier treatment (using IQR constraints).
3.  **Exploratory Data Analysis (EDA):** Calculates KPIs and exports high-quality plots highlighting correlations, performance differences, and branch-specific placement trends.
4.  **Machine Learning Predictive Models:** Trains and compares Logistic Regression, Decision Trees, Random Forests, and XGBoost models, selecting the best model based on F1-score.
5.  **Interactive Streamlit Dashboard:** A multi-page web application featuring dynamic KPIs, EDA visuals, model performance metrics, and a real-time placement probability calculator with personalized profile optimization tips.
6.  **Comprehensive Reports:** Standalone markdown guides outlining findings, Power BI layout blueprints, stakeholder recommendations, and a resume project summary.

---

## 🛠️ Technology Stack

*   **Core Logic & Analytics:** Python, Pandas, NumPy
*   **Data Visualization:** Matplotlib, Seaborn
*   **Machine Learning:** Scikit-Learn, XGBoost
*   **Web Application:** Streamlit
*   **Model Serialization:** Joblib
*   **Reporting:** Power BI (Conceptual Layout & DAX Formulations)

---

## 📁 Project Structure

```
├── data/
│   ├── student_placement_data_raw.csv        # Dataset containing missing values & outliers
│   └── student_placement_data_cleaned.csv    # Cleansed dataset post-processing
├── src/
│   ├── generate_dataset.py                    # Generates raw synthetic data
│   ├── data_cleaning.py                      # Handles duplicates, nulls, outliers, and formats
│   ├── eda.py                                # Calculates KPIs and saves visualizations
│   └── train_models.py                        # Trains, compares models, exports feature importances
├── models/
│   ├── best_model.joblib                      # Serialized best classifier (XGBoost)
│   ├── model_comparison_metrics.csv          # Evaluation scores of models
│   └── feature_importances.csv                # XGBoost feature importance rankings
├── visualizations/                            # Exported charts (high-resolution PNGs)
│   ├── branch_placement_rate.png
│   ├── cgpa_vs_placement_trend.png
│   ├── cgpa_skill_boxplots.png
│   ├── placement_and_gender_pies.png
│   ├── internships_and_certifications_impact.png
│   ├── correlation_heatmap.png
│   ├── cgpa_vs_skill_scatter.png
│   ├── model_comparison.png
│   ├── confusion_matrices.png
│   └── feature_importance.png
├── reports/                                   # Domain-specific analytical reports
│   ├── eda_report.md
│   ├── ml_report.md
│   ├── dashboard_design.md                   # Power BI Dashboard design & DAX measures
│   ├── final_conclusion.md                   # 10+ actionable insights for stakeholders
│   └── resume_description.md                 # Ready-to-copy resume bullet points
├── app.py                                     # Interactive Streamlit dashboard app
├── requirements.txt                           # Project package dependencies
└── README.md                                  # Repository documentation
```

---

## ⚙️ Setup & Execution Guide

### Prerequisites
Ensure Python is installed on your machine. You can verify it by running:
```bash
python --version
```

### Installation
1. Clone or download this project repository.
2. Open your terminal in the project directory and install the required dependencies:
```bash
pip install -r requirements.txt
```

### Execution Steps
To execute the complete data pipeline from scratch, run the following commands sequentially:

1.  **Generate Raw Dataset:**
    ```bash
    python src/generate_dataset.py
    ```
2.  **Clean the Data:**
    ```bash
    python src/data_cleaning.py
    ```
3.  **Run Exploratory Data Analysis & Save Visuals:**
    ```bash
    python src/eda.py
    ```
4.  **Train Models & Save the Best Classifier:**
    ```bash
    python src/train_models.py
    ```
5.  **Launch the Interactive Web Dashboard:**
    ```bash
    streamlit run app.py
    ```

---

## 📈 Summary of Machine Learning Results

Four prediction models were trained using an 80/20 train-test split and evaluated on the test set:

| Model | Accuracy | Precision | Recall | F1-Score | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **XGBoost** | **85.00%** | **87.67%** | **92.13%** | **89.84%** | **Best Model (Saved)** |
| **Random Forest** | 84.33% | 86.27% | 93.06% | 89.53% | Contender |
| **Logistic Regression** | 84.33% | 87.89% | 90.74% | 89.29% | Linear Baseline |
| **Decision Tree** | 79.00% | 83.70% | 87.96% | 85.78% | Interpretable Baseline |

### Key Predictors of Recruiter Hiring:
1.  **CGPA (27.92%)** - Serve as primary threshold filters for candidate pools.
2.  **Internship Completed (9.42%)** - Real-world industrial training.
3.  **Technical Skill Score (8.81%)** - Domain competence.
4.  **CS & IT Branches (13.83% combined)** - Branch-specific IT recruitment volumes.
5.  **Professional Certifications (5.59%)** - Profile differentiation.
