import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import joblib

from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix, classification_report

def train_and_evaluate(data_path, models_dir, visualizations_dir):
    print("Loading cleaned dataset...")
    df = pd.read_csv(data_path)
    
    os.makedirs(models_dir, exist_ok=True)
    os.makedirs(visualizations_dir, exist_ok=True)
    
    # ----------------------------------------------------
    # 1. Feature & Target Splitting
    # ----------------------------------------------------
    # Convert target to binary
    df["Target"] = df["Placement_Status"].map({"Placed": 1, "Not Placed": 0})
    
    # Features
    X = df.drop(columns=["Student_ID", "Student_Name", "Placement_Status", "Target"])
    y = df["Target"]
    
    # Identify feature types
    categorical_cols = ["Gender", "Branch"]
    numerical_cols = [col for col in X.columns if col not in categorical_cols]
    
    print(f"Features list: {list(X.columns)}")
    print(f"Numerical features: {numerical_cols}")
    print(f"Categorical features: {categorical_cols}")
    print(f"Target distribution: \n{y.value_counts(normalize=True)}")
    
    # Split data (80% train, 20% test)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    print(f"Train set size: {X_train.shape[0]}, Test set size: {X_test.shape[0]}")
    
    # ----------------------------------------------------
    # 2. Setup Preprocessing Pipeline
    # ----------------------------------------------------
    preprocessor = ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), numerical_cols),
            ("cat", OneHotEncoder(drop="first", handle_unknown="ignore"), categorical_cols)
        ]
    )
    
    # ----------------------------------------------------
    # 3. Model Definition & Training
    # ----------------------------------------------------
    models = {
        "Logistic Regression": LogisticRegression(max_iter=1000, random_state=42),
        "Decision Tree": DecisionTreeClassifier(max_depth=5, random_state=42),
        "Random Forest": RandomForestClassifier(n_estimators=150, max_depth=10, random_state=42),
        "XGBoost": XGBClassifier(n_estimators=100, max_depth=5, learning_rate=0.05, random_state=42, eval_metric="logloss")
    }
    
    results = {}
    pipelines = {}
    
    for name, model in models.items():
        print(f"\nTraining {name}...")
        
        # Build complete pipeline
        pipeline = Pipeline(steps=[
            ("preprocessor", preprocessor),
            ("classifier", model)
        ])
        
        # Train
        pipeline.fit(X_train, y_train)
        pipelines[name] = pipeline
        
        # Predict
        y_pred = pipeline.predict(X_test)
        y_prob = pipeline.predict_proba(X_test)[:, 1]
        
        # Metrics
        acc = accuracy_score(y_test, y_pred)
        prec = precision_score(y_test, y_pred)
        rec = recall_score(y_test, y_pred)
        f1 = f1_score(y_test, y_pred)
        cm = confusion_matrix(y_test, y_pred)
        
        results[name] = {
            "Accuracy": acc,
            "Precision": prec,
            "Recall": rec,
            "F1-Score": f1,
            "Confusion_Matrix": cm
        }
        
        print(f"Test Set Evaluation for {name}:")
        print(f"  Accuracy:  {acc:.4f}")
        print(f"  Precision: {prec:.4f}")
        print(f"  Recall:    {rec:.4f}")
        print(f"  F1-Score:  {f1:.4f}")
        
    # ----------------------------------------------------
    # 4. Compare Models
    # ----------------------------------------------------
    metrics_df = pd.DataFrame(results).T.reset_index().rename(columns={"index": "Model"})
    print("\nModel Comparison Table:")
    print(metrics_df[["Model", "Accuracy", "Precision", "Recall", "F1-Score"]])
    
    # Save comparison data to CSV
    metrics_df[["Model", "Accuracy", "Precision", "Recall", "F1-Score"]].to_csv(
        os.path.join(models_dir, "model_comparison_metrics.csv"), index=False
    )
    
    # Plot Model Comparison
    melted_df = pd.melt(
        metrics_df, 
        id_vars="Model", 
        value_vars=["Accuracy", "Precision", "Recall", "F1-Score"],
        var_name="Metric", 
        value_name="Score"
    )
    
    plt.figure(figsize=(12, 7))
    sns.barplot(data=melted_df, x="Model", y="Score", hue="Metric", palette="muted")
    plt.title("Model Performance Comparison (Test Set)", fontsize=14, fontweight="bold", pad=15)
    plt.ylabel("Score", fontsize=12)
    plt.ylim(0, 1.1)
    plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.tight_layout()
    plt.savefig(os.path.join(visualizations_dir, "model_comparison.png"), dpi=300)
    plt.close()
    
    # Plot Confusion Matrices
    fig, axes = plt.subplots(2, 2, figsize=(14, 12))
    axes = axes.flatten()
    for idx, (name, res) in enumerate(results.items()):
        cm = res["Confusion_Matrix"]
        sns.heatmap(
            cm, 
            annot=True, 
            fmt="d", 
            cmap="Blues", 
            ax=axes[idx],
            cbar=False,
            xticklabels=["Not Placed", "Placed"],
            yticklabels=["Not Placed", "Placed"],
            annot_kws={"size": 14, "weight": "bold"}
        )
        axes[idx].set_title(f"{name} Confusion Matrix", fontsize=12, fontweight="bold")
        axes[idx].set_xlabel("Predicted")
        axes[idx].set_ylabel("Actual")
        
    plt.suptitle("Confusion Matrices of Machine Learning Models", fontsize=16, fontweight="bold", y=0.98)
    plt.tight_layout()
    plt.savefig(os.path.join(visualizations_dir, "confusion_matrices.png"), dpi=300)
    plt.close()
    
    # ----------------------------------------------------
    # 5. Best Model Selection & Saving
    # ----------------------------------------------------
    # Choose model with highest F1-Score
    best_model_name = metrics_df.sort_values(by="F1-Score", ascending=False).iloc[0]["Model"]
    best_pipeline = pipelines[best_model_name]
    print(f"\nBest Model selected based on F1-Score: {best_model_name}")
    
    # Save the complete pipeline
    model_save_path = os.path.join(models_dir, "best_model.joblib")
    joblib.dump(best_pipeline, model_save_path)
    print(f"Saved best model pipeline to {model_save_path}")
    
    # ----------------------------------------------------
    # 6. Feature Importance extraction
    # ----------------------------------------------------
    print("\nExtracting feature importance from best model...")
    # Get feature names from preprocessor
    # Categorical column encoder output names
    cat_encoder = best_pipeline.named_steps["preprocessor"].named_transformers_["cat"]
    cat_feature_names = list(cat_encoder.get_feature_names_out(categorical_cols))
    all_feature_names = numerical_cols + cat_feature_names
    
    # Access best model classifier
    classifier = best_pipeline.named_steps["classifier"]
    
    importances = None
    if hasattr(classifier, "feature_importances_"):
        importances = classifier.feature_importances_
    elif hasattr(classifier, "coef_"):
        # For Logistic regression (absolute value of coefficients)
        importances = np.abs(classifier.coef_[0])
        # normalize
        importances = importances / np.sum(importances)
        
    if importances is not None:
        feat_imp_df = pd.DataFrame({
            "Feature": all_feature_names,
            "Importance": importances
        }).sort_values(by="Importance", ascending=False)
        
        print("\nFeature Importances:")
        print(feat_imp_df)
        
        # Save feature importances to CSV
        feat_imp_df.to_csv(os.path.join(models_dir, "feature_importances.csv"), index=False)
        
        # Plot Feature Importance
        plt.figure(figsize=(10, 6))
        sns.barplot(data=feat_imp_df, x="Importance", y="Feature", palette="viridis", hue="Feature", legend=False)
        plt.title(f"Feature Importance (Model: {best_model_name})", fontsize=14, fontweight="bold", pad=15)
        plt.xlabel("Importance Score", fontsize=12)
        plt.ylabel("Student Profile Features", fontsize=12)
        plt.tight_layout()
        plt.savefig(os.path.join(visualizations_dir, "feature_importance.png"), dpi=300)
        plt.close()
        print("Feature importance chart saved to:", os.path.join(visualizations_dir, "feature_importance.png"))
    else:
        print("Could not extract feature importances from this classifier.")
        
    print("\nModel Training and Evaluation Completed!")

if __name__ == "__main__":
    clean_csv = "data/student_placement_data_cleaned.csv"
    models_path = "models"
    viz_path = "visualizations"
    train_and_evaluate(clean_csv, models_path, viz_path)
