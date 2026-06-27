import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

def perform_eda(data_path, output_dir):
    print("Loading cleaned dataset...")
    df = pd.read_csv(data_path)
    
    # Create output directory for visualizations
    os.makedirs(output_dir, exist_ok=True)
    
    # ----------------------------------------------------
    # 1. Calculate KPI Metrics
    # ----------------------------------------------------
    total_students = len(df)
    placed_students = len(df[df["Placement_Status"] == "Placed"])
    placement_rate = (placed_students / total_students) * 100
    
    avg_cgpa = df["CGPA"].mean()
    avg_skill_score = df["Skill_Score"].mean()
    
    avg_attendance_placed = df[df["Placement_Status"] == "Placed"]["Attendance"].mean()
    avg_attendance_unplaced = df[df["Placement_Status"] == "Not Placed"]["Attendance"].mean()
    
    avg_internships = df["Internships"].mean()
    avg_certifications = df["Certifications"].mean()
    
    # Branch placement rates
    branch_stats = df.groupby("Branch")["Placement_Status"].apply(
        lambda x: (x == "Placed").sum() / len(x) * 100
    ).reset_index()
    branch_stats = branch_stats.sort_values(by="Placement_Status", ascending=False)
    top_branch = branch_stats.iloc[0]["Branch"]
    top_branch_rate = branch_stats.iloc[0]["Placement_Status"]
    
    print("\n" + "="*50)
    print("KEY PERFORMANCE INDICATORS (KPIs)")
    print("="*50)
    print(f"Total Students: {total_students}")
    print(f"Placed Students: {placed_students}")
    print(f"Placement Rate: {placement_rate:.2f}%")
    print(f"Average CGPA: {avg_cgpa:.2f}")
    print(f"Average Skill Score: {avg_skill_score:.2f}")
    print(f"Attendance (Placed Students): {avg_attendance_placed:.2f}%")
    print(f"Attendance (Not Placed Students): {avg_attendance_unplaced:.2f}%")
    print(f"Attendance Impact (Difference): {avg_attendance_placed - avg_attendance_unplaced:.2f}%")
    print(f"Average Internships per Student: {avg_internships:.2f}")
    print(f"Average Certifications per Student: {avg_certifications:.2f}")
    print(f"Top Performing Branch: {top_branch} ({top_branch_rate:.2f}% Placement Rate)")
    print("="*50 + "\n")
    
    # ----------------------------------------------------
    # Set Professional Visual Style
    # ----------------------------------------------------
    # Primary colors: Dark Slate Blue (#1E2A38), Teal (#0F9D58), Coral (#F4511E), Gray (#757575)
    sns.set_theme(style="whitegrid", rc={
        "patch.edgecolor": "none",
        "axes.facecolor": "#FCFCFC",
        "grid.color": "#E5E5E5",
        "font.family": "sans-serif"
    })
    
    palette_placement = {"Placed": "#0F9D58", "Not Placed": "#DB4437"}
    color_primary = "#1E2A38"
    color_accent = "#4285F4"
    
    # 1. Bar Chart: Branch-wise Placement Rate
    plt.figure(figsize=(10, 6))
    ax = sns.barplot(
        data=branch_stats, 
        x="Branch", 
        y="Placement_Status", 
        palette="viridis",
        hue="Branch",
        legend=False
    )
    plt.title("Placement Rate by Engineering Branch", fontsize=14, fontweight="bold", pad=15, color=color_primary)
    plt.xlabel("Branch", fontsize=12, labelpad=10)
    plt.ylabel("Placement Rate (%)", fontsize=12, labelpad=10)
    plt.ylim(0, 100)
    
    # Add values on top of bars
    for p in ax.patches:
        height = p.get_height()
        ax.annotate(f'{height:.1f}%',
                    (p.get_x() + p.get_width() / 2., height + 1),
                    ha='center', va='center', 
                    xytext=(0, 5), 
                    textcoords='offset points',
                    fontsize=10, fontweight="bold", color="#333")
    
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "branch_placement_rate.png"), dpi=300)
    plt.close()
    
    # 2. Line Chart: CGPA Bucket vs. Placement Rate
    df["CGPA_Bucket"] = pd.cut(df["CGPA"], bins=np.arange(5.0, 10.5, 0.5))
    cgpa_placement = df.groupby("CGPA_Bucket", observed=False)["Placement_Status"].apply(
        lambda x: (x == "Placed").sum() / len(x) * 100
    ).reset_index()
    cgpa_placement["CGPA_Bucket_Str"] = cgpa_placement["CGPA_Bucket"].astype(str)
    
    plt.figure(figsize=(10, 6))
    sns.lineplot(
        data=cgpa_placement, 
        x="CGPA_Bucket_Str", 
        y="Placement_Status", 
        marker="o", 
        linewidth=3, 
        color="#4285F4", 
        markersize=8
    )
    plt.title("Placement Rate Trend across CGPA Buckets", fontsize=14, fontweight="bold", pad=15, color=color_primary)
    plt.xlabel("CGPA Range", fontsize=12, labelpad=10)
    plt.ylabel("Placement Rate (%)", fontsize=12, labelpad=10)
    plt.ylim(0, 105)
    plt.xticks(rotation=15)
    
    # Annotate points
    for i, row in cgpa_placement.iterrows():
        plt.annotate(f'{row["Placement_Status"]:.1f}%',
                     (row["CGPA_Bucket_Str"], row["Placement_Status"]),
                     textcoords="offset points", 
                     xytext=(0,10), 
                     ha='center', 
                     fontsize=9, fontweight="bold", color="#333")
                     
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "cgpa_vs_placement_trend.png"), dpi=300)
    plt.close()
    
    # 3. Histograms: Distributions of CGPA, Skill Score, Aptitude Score
    fig, axes = plt.subplots(1, 3, figsize=(18, 5))
    
    sns.histplot(df["CGPA"], kde=True, ax=axes[0], color="#4285F4")
    axes[0].set_title("Distribution of CGPA", fontsize=12, fontweight="bold", color=color_primary)
    axes[0].set_xlabel("CGPA")
    axes[0].set_ylabel("Count")
    
    sns.histplot(df["Skill_Score"], kde=True, ax=axes[1], color="#0F9D58")
    axes[1].set_title("Distribution of Skill Score", fontsize=12, fontweight="bold", color=color_primary)
    axes[1].set_xlabel("Skill Score (out of 100)")
    axes[1].set_ylabel("Count")
    
    sns.histplot(df["Aptitude_Score"], kde=True, ax=axes[2], color="#F4511E")
    axes[2].set_title("Distribution of Aptitude Score", fontsize=12, fontweight="bold", color=color_primary)
    axes[2].set_xlabel("Aptitude Score (out of 100)")
    axes[2].set_ylabel("Count")
    
    plt.suptitle("Distributions of Key Quantitative Metrics", fontsize=16, fontweight="bold", y=1.02, color=color_primary)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "distributions.png"), dpi=300)
    plt.close()
    
    # 4. Pie Charts: Overall Placement & Gender Distribution among Placed
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    
    # Placement Status Pie Chart
    placement_counts = df["Placement_Status"].value_counts()
    axes[0].pie(
        placement_counts, 
        labels=placement_counts.index, 
        autopct='%1.1f%%', 
        startangle=90, 
        colors=["#DB4437", "#0F9D58"], # Not Placed, Placed
        textprops={'fontsize': 12, 'weight': 'bold'},
        explode=(0, 0.05)
    )
    axes[0].set_title("Overall Placement Status Distribution", fontsize=14, fontweight="bold", pad=15, color=color_primary)
    
    # Gender Distribution among Placed Students
    placed_df = df[df["Placement_Status"] == "Placed"]
    gender_counts = placed_df["Gender"].value_counts()
    axes[1].pie(
        gender_counts, 
        labels=gender_counts.index, 
        autopct='%1.1f%%', 
        startangle=90, 
        colors=["#34A853", "#FBBC05"],
        textprops={'fontsize': 12, 'weight': 'bold'},
        explode=(0, 0.05)
    )
    axes[1].set_title("Gender Distribution (Placed Students)", fontsize=14, fontweight="bold", pad=15, color=color_primary)
    
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "placement_and_gender_pies.png"), dpi=300)
    plt.close()
    
    # 5. Box Plots: CGPA & Skill Score by Placement Status
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    
    sns.boxplot(
        data=df, 
        x="Placement_Status", 
        y="CGPA", 
        ax=axes[0], 
        palette=palette_placement,
        hue="Placement_Status",
        legend=False
    )
    axes[0].set_title("CGPA vs. Placement Status", fontsize=13, fontweight="bold", color=color_primary)
    axes[0].set_xlabel("Placement Status")
    axes[0].set_ylabel("CGPA")
    
    sns.boxplot(
        data=df, 
        x="Placement_Status", 
        y="Skill_Score", 
        ax=axes[1], 
        palette=palette_placement,
        hue="Placement_Status",
        legend=False
    )
    axes[1].set_title("Skill Score vs. Placement Status", fontsize=13, fontweight="bold", color=color_primary)
    axes[1].set_xlabel("Placement Status")
    axes[1].set_ylabel("Skill Score")
    
    plt.suptitle("Impact of Academics and Skills on Recruitment", fontsize=16, fontweight="bold", color=color_primary)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "cgpa_skill_boxplots.png"), dpi=300)
    plt.close()
    
    # 6. Correlation Heatmap
    # Keep only numeric columns for correlation
    numeric_cols = ["Age", "CGPA", "Attendance", "Skill_Score", "Projects", "Internships", "Certifications", "Aptitude_Score", "Communication_Score"]
    corr_matrix = df[numeric_cols].corr()
    
    plt.figure(figsize=(10, 8))
    sns.heatmap(
        corr_matrix, 
        annot=True, 
        cmap="coolwarm", 
        fmt=".2f", 
        linewidths=0.5, 
        vmin=-1, vmax=1,
        annot_kws={"size": 10, "weight": "bold"}
    )
    plt.title("Correlation Matrix of Student Profile Features", fontsize=14, fontweight="bold", pad=15, color=color_primary)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "correlation_heatmap.png"), dpi=300)
    plt.close()
    
    # 7. Scatter Plot: CGPA vs Skill Score colored by Placement Status
    plt.figure(figsize=(10, 7))
    sns.scatterplot(
        data=df, 
        x="CGPA", 
        y="Skill_Score", 
        hue="Placement_Status", 
        palette=palette_placement, 
        alpha=0.7, 
        s=50
    )
    plt.title("Placement Mapping: CGPA vs. Skill Score", fontsize=14, fontweight="bold", pad=15, color=color_primary)
    plt.xlabel("CGPA", fontsize=12)
    plt.ylabel("Skill Score (out of 100)", fontsize=12)
    plt.legend(title="Placement Status", frameon=True, facecolor="white")
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "cgpa_vs_skill_scatter.png"), dpi=300)
    plt.close()
    
    # 8. Extra analysis: Internship impact and Certification impact (Bar chart)
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    
    internship_stats = df.groupby("Internships")["Placement_Status"].apply(
        lambda x: (x == "Placed").sum() / len(x) * 100
    ).reset_index()
    
    sns.barplot(
        data=internship_stats, 
        x="Internships", 
        y="Placement_Status", 
        color="#0F9D58", 
        ax=axes[0]
    )
    axes[0].set_title("Placement Rate by Number of Internships", fontsize=13, fontweight="bold", color=color_primary)
    axes[0].set_xlabel("Number of Internships")
    axes[0].set_ylabel("Placement Rate (%)")
    axes[0].set_ylim(0, 100)
    for p in axes[0].patches:
        height = p.get_height()
        axes[0].annotate(f'{height:.1f}%',
                         (p.get_x() + p.get_width() / 2., height + 1),
                         ha='center', va='center', xytext=(0, 5), textcoords='offset points',
                         fontsize=9, fontweight="bold")
    
    cert_stats = df.groupby("Certifications")["Placement_Status"].apply(
        lambda x: (x == "Placed").sum() / len(x) * 100
    ).reset_index()
    
    sns.barplot(
        data=cert_stats, 
        x="Certifications", 
        y="Placement_Status", 
        color="#4285F4", 
        ax=axes[1]
    )
    axes[1].set_title("Placement Rate by Number of Certifications", fontsize=13, fontweight="bold", color=color_primary)
    axes[1].set_xlabel("Number of Certifications")
    axes[1].set_ylabel("Placement Rate (%)")
    axes[1].set_ylim(0, 100)
    for p in axes[1].patches:
        height = p.get_height()
        axes[1].annotate(f'{height:.1f}%',
                         (p.get_x() + p.get_width() / 2., height + 1),
                         ha='center', va='center', xytext=(0, 5), textcoords='offset points',
                         fontsize=9, fontweight="bold")
                         
    plt.suptitle("Impact of Experiential Learning (Internships & Certifications)", fontsize=16, fontweight="bold", color=color_primary)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "internships_and_certifications_impact.png"), dpi=300)
    plt.close()
    
    print("EDA Visualizations generated and saved to:", output_dir)

if __name__ == "__main__":
    clean_csv = "data/student_placement_data_cleaned.csv"
    visualizations_dir = "visualizations"
    perform_eda(clean_csv, visualizations_dir)
