import streamlit as st
import pandas as pd
import numpy as np
import joblib
import os
import json
import plotly.express as px
import plotly.graph_objects as go

# Set page config
st.set_page_config(
    page_title="Student Placement Analytics & Predictor",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Constants
USER_DB_PATH = "data/users.json"

# Initialize default user if not exists
def init_user_db():
    os.makedirs("data", exist_ok=True)
    if not os.path.exists(USER_DB_PATH):
        default_users = {
            "8541898701": {
                "name": "Nawneet Kumar",
                "mobile": "8541898701",
                "password": "password123"
            }
        }
        with open(USER_DB_PATH, "w") as f:
            json.dump(default_users, f, indent=4)

init_user_db()

# Load users helper
def load_users():
    if os.path.exists(USER_DB_PATH):
        with open(USER_DB_PATH, "r") as f:
            return json.load(f)
    return {}

# Save user helper
def save_user(name, mobile, password):
    users = load_users()
    if mobile in users:
        return False
    users[mobile] = {
        "name": name,
        "mobile": mobile,
        "password": password
    }
    with open(USER_DB_PATH, "w") as f:
        json.dump(users, f, indent=4)
    return True

# Load data helper
@st.cache_data
def load_data():
    if os.path.exists("data/student_placement_data_cleaned.csv"):
        return pd.read_csv("data/student_placement_data_cleaned.csv")
    return None

# Load model helper
@st.cache_resource
def load_model():
    if os.path.exists("models/best_model.joblib"):
        return joblib.load("models/best_model.joblib")
    return None

df = load_data()
model = load_model()

# Session State for login management
if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False
if "user_name" not in st.session_state:
    st.session_state["user_name"] = ""
if "user_mobile" not in st.session_state:
    st.session_state["user_mobile"] = ""

# Custom CSS for Premium Design Elements
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&display=swap');
    
    html, body, [class*="css"], .stApp {
        font-family: 'Outfit', sans-serif;
    }
    
    .gradient-title {
        background: linear-gradient(135deg, #1E3A8A 0%, #3B82F6 50%, #10B981 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 38px;
        font-weight: 800;
        margin-bottom: 5px;
        letter-spacing: -0.5px;
    }
    
    .sub-title {
        font-size: 16px;
        color: #64748B;
        margin-bottom: 25px;
        font-weight: 400;
    }
    
    .kpi-card {
        background-color: #FFFFFF;
        padding: 22px;
        border-radius: 16px;
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.05), 0 4px 6px -4px rgba(0, 0, 0, 0.05);
        border: 1px solid #F1F5F9;
        text-align: center;
        transition: all 0.3s ease;
    }
    
    .kpi-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.08), 0 8px 10px -6px rgba(0, 0, 0, 0.08);
    }
    
    .kpi-value {
        font-size: 32px;
        font-weight: 800;
        background: linear-gradient(135deg, #1E293B 0%, #475569 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    .kpi-label {
        font-size: 13px;
        color: #64748B;
        margin-top: 8px;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    .glass-card {
        background: rgba(255, 255, 255, 0.9);
        border-radius: 20px;
        border: 1px solid #E2E8F0;
        padding: 30px;
        box-shadow: 0 10px 25px -5px rgba(0,0,0,0.05), 0 8px 10px -6px rgba(0,0,0,0.05);
    }

    
    /* Custom style for Streamlit Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: #F8FAFC;
        border-radius: 8px 8px 0px 0px;
        padding: 10px 16px;
        border: 1px solid #E2E8F0;
        border-bottom: none;
        font-weight: 600;
        color: #64748B;
        transition: all 0.2s ease;
    }
    .stTabs [aria-selected="true"] {
        background-color: #FFFFFF !important;
        color: #2563EB !important;
        border-top: 3px solid #2563EB !important;
        font-weight: 700 !important;
    }
</style>
""", unsafe_allow_html=True)

# ----------------------------------------------------
# LOGIN / REGISTRATION GATE
# ----------------------------------------------------
if not st.session_state["logged_in"]:
    st.markdown('<div style="text-align: center; margin-top: 20px;">', unsafe_allow_html=True)
    st.image("https://img.icons8.com/color/96/000000/graduation-cap.png", width=80)
    st.markdown('<h2 style="color: #1E2A38; margin-bottom: 5px; font-weight: 800;">Placement Cell Portal</h2>', unsafe_allow_html=True)
    st.markdown('<p style="color: #64748B; font-size:15px;">Authenticate to access predictive dashboards & statistics</p>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
    
    col_l1, col_l2, col_l3 = st.columns([1, 2.2, 1])
    with col_l2:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        tab_login, tab_register, tab_forgot = st.tabs(["🔐 Sign In", "📝 Create Account", "❓ Forgot Password"])
        
        with tab_login:
            # Sub-columns to make form compact
            col_in1, col_in2 = st.columns(2)
            with col_in1:
                login_mobile = st.text_input("Mobile Number", placeholder="Enter Reg. Mobile No.")
            with col_in2:
                login_pass = st.text_input("Password", type="password", placeholder="Enter password")


            if st.button("Authenticate and Enter Portal", use_container_width=True, type="primary"):
                users = load_users()
                if login_mobile in users and users[login_mobile]["password"] == login_pass:
                    st.session_state["logged_in"] = True
                    st.session_state["user_name"] = users[login_mobile]["name"]
                    st.session_state["user_mobile"] = users[login_mobile]["mobile"]
                    st.toast(f"Welcome back, {users[login_mobile]['name']}!")
                    st.rerun()
                else:
                    st.error("Invalid mobile number or password.")
            
        with tab_register:
            st.write("Register a new administrator/counselor profile.")
            
            # Sub-columns for register fields
            col_reg1, col_reg2 = st.columns(2)
            with col_reg1:
                reg_name = st.text_input("Full Name", placeholder="e.g. XYZ")
                reg_mobile = st.text_input("Mobile Number (Unique)", placeholder="e.g. XYZ")
            with col_reg2:
                reg_pass = st.text_input("Password (Enter new)", type="password", placeholder="Enter password")
                
            st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
            if st.button("Register Profile", use_container_width=True, type="primary"):
                if not reg_name or not reg_mobile or not reg_pass:
                    st.warning("Please fill in all details.")
                elif len(reg_mobile) < 10 or not reg_mobile.isdigit():
                    st.error("Please enter a valid 10-digit mobile number.")
                else:
                    success = save_user(reg_name, reg_mobile, reg_pass)
                    if success:
                        st.success("🎉 Account created successfully! Switch to Sign In tab to log in.")
                    else:
                        st.error("Account already exists with this mobile number.")

        with tab_forgot:
            st.write("Recover and reset your account password.")
            forgot_mobile = st.text_input("Mobile Number", placeholder="Enter Registered Mobile No.", key="forgot_mob")
            
            if forgot_mobile:
                users = load_users()
                if forgot_mobile in users:
                    user_info = users[forgot_mobile]
                    st.success(f"Profile found for **{user_info['name']}**!")
                    
                    new_password = st.text_input("Enter New Password", type="password", placeholder="Type new password", key="new_pass_input")
                    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
                    if st.button("Confirm Password Reset", use_container_width=True, type="primary"):
                        if not new_password:
                            st.warning("Please type a new password.")
                        else:
                            # Update password in DB
                            users[forgot_mobile]["password"] = new_password
                            with open(USER_DB_PATH, "w") as f:
                                json.dump(users, f, indent=4)
                            st.success("🎉 Password updated successfully! Switch to 'Sign In' tab to log in with your new password.")
                else:
                    st.error("No counselor profile found with this mobile number.")
        st.markdown('</div>', unsafe_allow_html=True)

# ----------------------------------------------------
# MAIN APPLICATION INTERFACE (IF LOGGED IN)
# ----------------------------------------------------
else:
    # Sidebar logged in details
    with st.sidebar:
        st.image("https://img.icons8.com/color/96/000000/graduation-cap.png", width=70)
        st.title("Placement Analytics")
        
        # User details card
        st.markdown(f"""
        <div style="background-color: #E3F2FD; padding: 15px; border-radius: 8px; border-left: 4px solid #1E88E5; margin-bottom: 20px;">
            <p style="margin: 0; font-size: 13px; color: #555;">Logged In as:</p>
            <p style="margin: 0; font-weight: bold; color: #0D47A1; font-size: 16px;">{st.session_state['user_name']}</p>
            <p style="margin: 0; font-size: 12px; color: #666;">ID/Mobile: {st.session_state['user_mobile']}</p>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("🚪 Logout Portal", use_container_width=True):
            st.session_state["logged_in"] = False
            st.session_state["user_name"] = ""
            st.session_state["user_mobile"] = ""
            st.rerun()
            
        st.divider()
        
        if df is not None:
            st.subheader("Data Filters")
            selected_branch = st.multiselect(
                "Select Branch", 
                options=df["Branch"].unique(),
                default=df["Branch"].unique()
            )
            selected_gender = st.multiselect(
                "Select Gender", 
                options=df["Gender"].unique(),
                default=df["Gender"].unique()
            )
            
            # Filter dataframe
            filtered_df = df[
                (df["Branch"].isin(selected_branch)) & 
                (df["Gender"].isin(selected_gender))
            ]
        else:
            filtered_df = None
            
        st.divider()
        st.caption("Student Placement Prediction System")

    # Main content header
    st.markdown('<div class="gradient-title">Student Performance & Placement Predictor</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="sub-title">Welcome back, <b>{st.session_state["user_name"]}</b>. Management dashboard options are active.</div>', unsafe_allow_html=True)

    if df is None:
        st.error("Dataset not found! Please run the data generation and cleaning scripts first.")
    else:
        # Set up tabs
        tab_kpis, tab_eda, tab_model, tab_predictor = st.tabs([
            "📊 KPI Overview Dashboard", 
            "📈 Exploratory Data Analysis", 
            "🤖 ML Model Report", 
            "🎯 Placement Predictor"
        ])
        
        # ----------------------------------------------------
        # TAB 1: KPI Dashboard
        # ----------------------------------------------------
        with tab_kpis:
            st.subheader("Key Performance Indicators")
            
            # Compute metrics based on filtered dataframe
            total_students = len(filtered_df)
            placed_students = len(filtered_df[filtered_df["Placement_Status"] == "Placed"])
            placement_rate = (placed_students / total_students * 100) if total_students > 0 else 0
            avg_cgpa = filtered_df["CGPA"].mean() if total_students > 0 else 0
            avg_skill = filtered_df["Skill_Score"].mean() if total_students > 0 else 0
            avg_internships = filtered_df["Internships"].mean() if total_students > 0 else 0
            avg_certs = filtered_df["Certifications"].mean() if total_students > 0 else 0
            
            # Branch with highest placement rate
            if total_students > 0:
                branch_rates = filtered_df.groupby("Branch")["Placement_Status"].apply(
                    lambda x: (x == "Placed").sum() / len(x) * 100
                )
                if not branch_rates.empty:
                    top_branch = branch_rates.idxmax()
                    top_branch_rate = branch_rates.max()
                else:
                    top_branch, top_branch_rate = "N/A", 0
            else:
                top_branch, top_branch_rate = "N/A", 0
                
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.markdown(f"""
                <div class="kpi-card" style="border-left: 5px solid #10B981;">
                    <div class="kpi-value">{placement_rate:.1f}%</div>
                    <div class="kpi-label">Placement Rate</div>
                </div>
                """, unsafe_allow_html=True)
                
            with col2:
                st.markdown(f"""
                <div class="kpi-card" style="border-left: 5px solid #3B82F6;">
                    <div class="kpi-value">{avg_cgpa:.2f}</div>
                    <div class="kpi-label">Average CGPA</div>
                </div>
                """, unsafe_allow_html=True)
                
            with col3:
                st.markdown(f"""
                <div class="kpi-card" style="border-left: 5px solid #F59E0B;">
                    <div class="kpi-value">{avg_skill:.1f}</div>
                    <div class="kpi-label">Avg Skill Score</div>
                </div>
                """, unsafe_allow_html=True)
                
            with col4:
                st.markdown(f"""
                <div class="kpi-card" style="border-left: 5px solid #EF4444;">
                    <div class="kpi-value">{top_branch}</div>
                    <div class="kpi-label">Top Branch ({top_branch_rate:.1f}%)</div>
                </div>
                """, unsafe_allow_html=True)
                
            st.markdown("<br>", unsafe_allow_html=True)
            col_int, col_cert = st.columns(2)
            with col_int:
                st.markdown(f"""
                <div class="kpi-card" style="border-left: 5px solid #8B5CF6;">
                    <div class="kpi-value">{avg_internships:.2f}</div>
                    <div class="kpi-label">Average Internships per Student</div>
                </div>
                """, unsafe_allow_html=True)
            with col_cert:
                st.markdown(f"""
                <div class="kpi-card" style="border-left: 5px solid #06B6D4;">
                    <div class="kpi-value">{avg_certs:.2f}</div>
                    <div class="kpi-label">Average Certifications per Student</div>
                </div>
                """, unsafe_allow_html=True)
                
            st.divider()
            
            # Display Overview charts
            col_chart1, col_chart2 = st.columns(2)
            with col_chart1:
                st.markdown("##### Overall Placement Status & Gender Distribution")
                if total_students > 0:
                    c1, c2 = st.columns(2)
                    with c1:
                        # 1. Placement Status Pie
                        placement_counts = filtered_df["Placement_Status"].value_counts().reset_index()
                        placement_counts.columns = ["Placement_Status", "Count"]
                        fig_pie_place = px.pie(
                            placement_counts,
                            values="Count",
                            names="Placement_Status",
                            hole=0.4,
                            color="Placement_Status",
                            color_discrete_map={"Placed": "#10B981", "Not Placed": "#EF4444"},
                            category_orders={"Placement_Status": ["Placed", "Not Placed"]}
                        )
                        fig_pie_place.update_traces(textposition='inside', textinfo='percent+label', marker=dict(line=dict(color='#FFF', width=2)))
                        fig_pie_place.update_layout(
                            margin=dict(t=20, b=10, l=10, r=10),
                            height=250,
                            showlegend=False,
                            paper_bgcolor="rgba(0,0,0,0)",
                            plot_bgcolor="rgba(0,0,0,0)"
                        )
                        st.plotly_chart(fig_pie_place, use_container_width=True)
                        st.caption("<center>Placement Status</center>", unsafe_allow_html=True)
                    with c2:
                        # 2. Gender Distribution (Placed Students)
                        placed_filtered_df = filtered_df[filtered_df["Placement_Status"] == "Placed"]
                        if len(placed_filtered_df) > 0:
                            gender_counts = placed_filtered_df["Gender"].value_counts().reset_index()
                            gender_counts.columns = ["Gender", "Count"]
                            fig_pie_gender = px.pie(
                                gender_counts,
                                values="Count",
                                names="Gender",
                                hole=0.4,
                                color="Gender",
                                color_discrete_map={"Male": "#3B82F6", "Female": "#EC4899"}
                            )
                            fig_pie_gender.update_traces(textposition='inside', textinfo='percent+label', marker=dict(line=dict(color='#FFF', width=2)))
                            fig_pie_gender.update_layout(
                                margin=dict(t=20, b=10, l=10, r=10),
                                height=250,
                                showlegend=False,
                                paper_bgcolor="rgba(0,0,0,0)",
                                plot_bgcolor="rgba(0,0,0,0)"
                            )
                            st.plotly_chart(fig_pie_gender, use_container_width=True)
                            st.caption("<center>Gender (Placed Students)</center>", unsafe_allow_html=True)
                        else:
                            st.info("No placed students in active filter selection.")
                else:
                    st.info("No data matches current filters.")
                    
            with col_chart2:
                st.markdown("##### Placement Rate by Engineering Branch")
                if total_students > 0:
                    branch_stats = filtered_df.groupby("Branch")["Placement_Status"].apply(
                        lambda x: (x == "Placed").sum() / len(x) * 100 if len(x) > 0 else 0
                    ).reset_index()
                    branch_stats.columns = ["Branch", "Placement Rate (%)"]
                    branch_stats = branch_stats.sort_values(by="Placement Rate (%)", ascending=False)

                    fig_branch = px.bar(
                        branch_stats,
                        x="Branch",
                        y="Placement Rate (%)",
                        text=branch_stats["Placement Rate (%)"].apply(lambda x: f"{x:.1f}%"),
                        color="Branch",
                        color_discrete_sequence=px.colors.qualitative.Safe
                    )
                    fig_branch.update_traces(textposition='outside', hovertemplate="<b>%{x}</b><br>Placement Rate: %{y:.1f}%<extra></extra>")
                    fig_branch.update_layout(
                        margin=dict(t=10, b=10, l=10, r=10),
                        height=280,
                        showlegend=False,
                        yaxis=dict(ticksuffix="%", range=[0, 115]),
                        paper_bgcolor="rgba(0,0,0,0)",
                        plot_bgcolor="rgba(0,0,0,0)"
                    )
                    st.plotly_chart(fig_branch, use_container_width=True)
                else:
                    st.info("No data matches current filters.")
                    
        # ----------------------------------------------------
        # TAB 2: EDA
        # ----------------------------------------------------
        with tab_eda:
            st.subheader("Academic, Skill & Attendance Performance")
            
            if total_students > 0:
                col_eda1, col_eda2 = st.columns(2)
                with col_eda1:
                    st.markdown("##### 1. Academic Success vs. Placements")
                    bins = np.arange(5.0, 10.5, 0.5)
                    labels = [f"{bins[i]:.1f}-{bins[i+1]:.1f}" for i in range(len(bins)-1)]
                    eda_df = filtered_df.copy()
                    eda_df["CGPA_Bucket"] = pd.cut(eda_df["CGPA"], bins=bins, labels=labels, include_lowest=True)
                    cgpa_placement = eda_df.groupby("CGPA_Bucket", observed=False)["Placement_Status"].apply(
                        lambda x: (x == "Placed").sum() / len(x) * 100 if len(x) > 0 else 0
                    ).reset_index()
                    cgpa_placement.columns = ["CGPA Range", "Placement Rate (%)"]
                    
                    fig_cgpa_trend = px.line(
                        cgpa_placement,
                        x="CGPA Range",
                        y="Placement Rate (%)",
                        markers=True,
                        text=cgpa_placement["Placement Rate (%)"].apply(lambda x: f"{x:.0f}%")
                    )
                    fig_cgpa_trend.update_traces(
                        line=dict(color="#2563EB", width=3),
                        marker=dict(size=8, color="#1D4ED8"),
                        textposition="top center",
                        hovertemplate="<b>CGPA Range: %{x}</b><br>Placement Rate: %{y:.1f}%<extra></extra>"
                    )
                    fig_cgpa_trend.update_layout(
                        margin=dict(t=20, b=20, l=10, r=10),
                        height=320,
                        yaxis=dict(ticksuffix="%", range=[0, 115]),
                        paper_bgcolor="rgba(0,0,0,0)",
                        plot_bgcolor="rgba(0,0,0,0)"
                    )
                    st.plotly_chart(fig_cgpa_trend, use_container_width=True)
                    st.caption("Notice how placement rate grows exponentially as CGPA rises above 7.0, reaching nearly 100% for students with a CGPA above 9.0.")
                        
                with col_eda2:
                    st.markdown("##### 2. CGPA & Technical Skills Distributions")
                    sub_col1, sub_col2 = st.columns(2)
                    with sub_col1:
                        fig_box_cgpa = px.box(
                            filtered_df,
                            x="Placement_Status",
                            y="CGPA",
                            color="Placement_Status",
                            color_discrete_map={"Placed": "#10B981", "Not Placed": "#EF4444"},
                            points="outliers"
                        )
                        fig_box_cgpa.update_layout(
                            margin=dict(t=10, b=10, l=10, r=10),
                            height=290,
                            showlegend=False,
                            paper_bgcolor="rgba(0,0,0,0)",
                            plot_bgcolor="rgba(0,0,0,0)"
                        )
                        st.plotly_chart(fig_box_cgpa, use_container_width=True)
                        st.caption("<center>CGPA Distribution</center>", unsafe_allow_html=True)
                    with sub_col2:
                        fig_box_skill = px.box(
                            filtered_df,
                            x="Placement_Status",
                            y="Skill_Score",
                            color="Placement_Status",
                            color_discrete_map={"Placed": "#10B981", "Not Placed": "#EF4444"},
                            points="outliers"
                        )
                        fig_box_skill.update_layout(
                            margin=dict(t=10, b=10, l=10, r=10),
                            height=290,
                            showlegend=False,
                            paper_bgcolor="rgba(0,0,0,0)",
                            plot_bgcolor="rgba(0,0,0,0)"
                        )
                        st.plotly_chart(fig_box_skill, use_container_width=True)
                        st.caption("<center>Skill Score Distribution</center>", unsafe_allow_html=True)
                        
                st.divider()
                
                col_eda3, col_eda4 = st.columns(2)
                with col_eda3:
                    st.markdown("##### 3. Experiential Learning Impact")
                    sub_col3, sub_col4 = st.columns(2)
                    with sub_col3:
                        intern_stats = filtered_df.groupby("Internships", observed=False)["Placement_Status"].apply(
                            lambda x: (x == "Placed").sum() / len(x) * 100 if len(x) > 0 else 0
                        ).reset_index()
                        intern_stats.columns = ["Internships", "Placement Rate (%)"]
                        fig_intern = px.bar(
                            intern_stats,
                            x="Internships",
                            y="Placement Rate (%)",
                            text=intern_stats["Placement Rate (%)"].apply(lambda x: f"{x:.0f}%"),
                            color_discrete_sequence=["#10B981"]
                        )
                        fig_intern.update_traces(textposition="outside")
                        fig_intern.update_layout(
                            margin=dict(t=20, b=20, l=10, r=10),
                            height=280,
                            yaxis=dict(ticksuffix="%", range=[0, 115]),
                            paper_bgcolor="rgba(0,0,0,0)",
                            plot_bgcolor="rgba(0,0,0,0)"
                        )
                        st.plotly_chart(fig_intern, use_container_width=True)
                        st.caption("<center>By Internships Done</center>", unsafe_allow_html=True)
                    with sub_col4:
                        cert_stats = filtered_df.groupby("Certifications", observed=False)["Placement_Status"].apply(
                            lambda x: (x == "Placed").sum() / len(x) * 100 if len(x) > 0 else 0
                        ).reset_index()
                        cert_stats.columns = ["Certifications", "Placement Rate (%)"]
                        fig_cert = px.bar(
                            cert_stats,
                            x="Certifications",
                            y="Placement Rate (%)",
                            text=cert_stats["Placement Rate (%)"].apply(lambda x: f"{x:.0f}%"),
                            color_discrete_sequence=["#3B82F6"]
                        )
                        fig_cert.update_traces(textposition="outside")
                        fig_cert.update_layout(
                            margin=dict(t=20, b=20, l=10, r=10),
                            height=280,
                            yaxis=dict(ticksuffix="%", range=[0, 115]),
                            paper_bgcolor="rgba(0,0,0,0)",
                            plot_bgcolor="rgba(0,0,0,0)"
                        )
                        st.plotly_chart(fig_cert, use_container_width=True)
                        st.caption("<center>By Certifications Earned</center>", unsafe_allow_html=True)
                        
                with col_eda4:
                    st.markdown("##### 4. Feature Space Clustering")
                    fig_scatter = px.scatter(
                        filtered_df,
                        x="CGPA",
                        y="Skill_Score",
                        color="Placement_Status",
                        color_discrete_map={"Placed": "#10B981", "Not Placed": "#EF4444"},
                        opacity=0.7,
                        hover_data=["Student_Name", "Branch"]
                    )
                    fig_scatter.update_layout(
                        margin=dict(t=10, b=10, l=10, r=10),
                        height=300,
                        legend=dict(title="Placement Status", yanchor="bottom", y=0.01, xanchor="right", x=0.99),
                        paper_bgcolor="rgba(0,0,0,0)",
                        plot_bgcolor="rgba(0,0,0,0)"
                    )
                    st.plotly_chart(fig_scatter, use_container_width=True)
                    st.caption("A scatter representation shows a clean visual boundary: students with high CGPA and high skill scores are almost universally placed.")
            else:
                st.info("No data matches current filters.")
                    
        # ----------------------------------------------------
        # TAB 3: Model Performance Report
        # ----------------------------------------------------
        with tab_model:
            st.subheader("Machine Learning Prediction Models Comparison")
            
            # Load comparison csv if exists
            metrics_csv_path = "models/model_comparison_metrics.csv"
            if os.path.exists(metrics_csv_path):
                comp_df = pd.read_csv(metrics_csv_path)
                # Display metrics dataframe styled elegantly
                st.dataframe(
                    comp_df.style.format({
                        "Accuracy": "{:.2%}",
                        "Precision": "{:.2%}",
                        "Recall": "{:.2%}",
                        "F1-Score": "{:.2%}"
                    }),
                    use_container_width=True
                )
            else:
                st.warning("Model comparison data file not found.")
                comp_df = None
                
            col_m1, col_m2 = st.columns(2)
            with col_m1:
                st.markdown("##### Model Evaluation Metrics Comparison")
                if comp_df is not None:
                    comp_melted = comp_df.melt(id_vars="Model", var_name="Metric", value_name="Score")
                    comp_melted["Score (%)"] = comp_melted["Score"] * 100
                    fig_model_comp = px.bar(
                        comp_melted,
                        x="Model",
                        y="Score (%)",
                        color="Metric",
                        barmode="group",
                        color_discrete_sequence=px.colors.qualitative.Safe
                    )
                    fig_model_comp.update_traces(hovertemplate="<b>%{x}</b><br>%{customdata}: %{y:.1f}%<extra></extra>", customdata=comp_melted["Metric"])
                    fig_model_comp.update_layout(
                        margin=dict(t=20, b=20, l=10, r=10),
                        height=350,
                        yaxis=dict(ticksuffix="%", range=[0, 110]),
                        paper_bgcolor="rgba(0,0,0,0)",
                        plot_bgcolor="rgba(0,0,0,0)",
                        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
                    )
                    st.plotly_chart(fig_model_comp, use_container_width=True)
                else:
                    st.info("Metrics data not available to render comparison chart.")
                    
            with col_m2:
                st.markdown("##### Confusion Matrix Exploration")
                # Confusion matrix data
                cm_data = {
                    "XGBoost": [[56, 28], [17, 199]],
                    "Random Forest": [[52, 32], [15, 201]],
                    "Logistic Regression": [[57, 27], [20, 196]],
                    "Decision Tree": [[47, 37], [26, 190]]
                }
                selected_cm_model = st.selectbox("Select Model for Confusion Matrix", options=list(cm_data.keys()))
                cm = cm_data[selected_cm_model]
                fig_cm = px.imshow(
                    cm,
                    text_auto=True,
                    labels=dict(x="Predicted Label", y="Actual Label", color="Count"),
                    x=["Not Placed", "Placed"],
                    y=["Not Placed", "Placed"],
                    color_continuous_scale="Blues"
                )
                fig_cm.update_layout(
                    margin=dict(t=30, b=10, l=10, r=10),
                    height=280,
                    coloraxis_showscale=False,
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)"
                )
                st.plotly_chart(fig_cm, use_container_width=True)
                    
            st.divider()
            st.subheader("Key Drivers of Recruitments (Feature Importance)")
            col_fi1, col_fi2 = st.columns([3, 2])
            with col_fi1:
                feat_imp_path = "models/feature_importances.csv"
                if os.path.exists(feat_imp_path):
                    feat_imp = pd.read_csv(feat_imp_path)
                    feat_imp_sorted = feat_imp.sort_values(by="Importance", ascending=True)
                    fig_fi = px.bar(
                        feat_imp_sorted,
                        x="Importance",
                        y="Feature",
                        orientation="h",
                        text=feat_imp_sorted["Importance"].apply(lambda x: f"{x*100:.1f}%"),
                        color="Importance",
                        color_continuous_scale="Viridis"
                    )
                    fig_fi.update_traces(textposition="outside")
                    fig_fi.update_layout(
                        margin=dict(t=10, b=10, l=10, r=10),
                        height=420,
                        xaxis=dict(range=[0, max(feat_imp_sorted["Importance"])*1.25]),
                        coloraxis_showscale=False,
                        paper_bgcolor="rgba(0,0,0,0)",
                        plot_bgcolor="rgba(0,0,0,0)"
                    )
                    st.plotly_chart(fig_fi, use_container_width=True)
                else:
                    st.info("Feature importance data CSV not found.")
            with col_fi2:
                st.markdown("""
                **Key Insights from the Predictive Model:**
                1. **CGPA is the dominant factor** contributing roughly **28%** of the model's decision-making weight.
                2. **Internships** and **Technical Skill Score** follow as the next most significant predictors, highlighting the importance of industrial exposure and domain expertise.
                3. **Branch Specific Demand**: Branch encoding reveals CS and IT branches have direct placement advantages due to higher tech sector hiring.
                4. **Certifications and Aptitude** are vital secondary drivers, helping students clear initial screening filters.
                """)
                
        # ----------------------------------------------------
        # TAB 4: Placement Predictor
        # ----------------------------------------------------
        with tab_predictor:
            st.subheader("Real-Time Student Placement Probability Predictor")
            st.write("Input student parameters below to estimate placement probability using the trained XGBoost model.")
            
            if model is None:
                st.warning("Prediction model not found. Please train models first.")
            else:
                with st.form("prediction_form"):
                    c_p1, c_p2, c_p3 = st.columns(3)
                    
                    with c_p1:
                        input_name = st.text_input("Student Name", value="Jane Doe")
                        input_age = st.slider("Age", min_value=18, max_value=30, value=21)
                        input_gender = st.selectbox("Gender", options=["Male", "Female"])
                        input_branch = st.selectbox("Branch", options=df["Branch"].unique())
                        
                    with c_p2:
                        input_cgpa = st.slider("CGPA (out of 10.0)", min_value=5.0, max_value=10.0, value=7.5, step=0.1)
                        input_attendance = st.slider("Attendance Rate (%)", min_value=50.0, max_value=100.0, value=80.0, step=1.0)
                        input_skill_score = st.slider("Technical Skill Score (out of 100)", min_value=30, max_value=100, value=70)
                        input_projects = st.slider("Number of Projects Done", min_value=0, max_value=5, value=1)
                        
                    with c_p3:
                        input_internships = st.selectbox("Number of Internships Completed", options=[0, 1, 2, 3], index=0)
                        input_certifications = st.selectbox("Number of Certifications Earned", options=[0, 1, 2, 3, 4], index=0)
                        input_aptitude_score = st.slider("Quantitative Aptitude Score (out of 100)", min_value=30, max_value=100, value=65)
                        input_communication_score = st.slider("Communication Skill Score (out of 100)", min_value=30, max_value=100, value=65)
                    
                    submit_button = st.form_submit_button("Analyze Placement Probability")
                    
                if submit_button:
                    # Prepare features DataFrame matching columns exactly
                    input_df = pd.DataFrame([{
                        "Age": input_age,
                        "Gender": input_gender,
                        "Branch": input_branch,
                        "CGPA": input_cgpa,
                        "Attendance": input_attendance,
                        "Skill_Score": input_skill_score,
                        "Projects": input_projects,
                        "Internships": input_internships,
                        "Certifications": input_certifications,
                        "Aptitude_Score": input_aptitude_score,
                        "Communication_Score": input_communication_score
                    }])
                    
                          # Make prediction
                    prob = model.predict_proba(input_df)[0][1]
                    prob_percent = prob * 100
                    is_placed = prob >= 0.5
                    
                    # Layout results
                    st.subheader(f"Analysis Results for {input_name}")
                    col_res1, col_res2 = st.columns([1, 1.2])
                    
                    with col_res1:
                        # Display speedometer gauge chart
                        fig_gauge = go.Figure(go.Indicator(
                            mode="gauge+number+delta",
                            value=prob_percent,
                            domain={'x': [0, 1], 'y': [0, 1]},
                            title={'text': "Placement Index", 'font': {'size': 18, 'family': 'Outfit'}},
                            delta={'reference': 50, 'increasing': {'color': "#10B981"}, 'decreasing': {'color': "#EF4444"}},
                            gauge={
                                'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': "#475569", 'ticksuffix': "%"},
                                'bar': {'color': "#2563EB", 'thickness': 0.3},
                                'bgcolor': "#F1F5F9",
                                'borderwidth': 2,
                                'bordercolor': "#CBD5E1",
                                'steps': [
                                    {'range': [0, 50], 'color': 'rgba(239, 68, 68, 0.15)'},
                                    {'range': [50, 75], 'color': 'rgba(245, 158, 11, 0.15)'},
                                    {'range': [75, 100], 'color': 'rgba(16, 185, 129, 0.15)'}
                                ],
                                'threshold': {
                                    'line': {'color': "#EF4444" if prob_percent < 50 else "#10B981", 'width': 4},
                                    'thickness': 0.8,
                                    'value': prob_percent
                                }
                            }
                        ))
                        fig_gauge.update_layout(
                            margin=dict(t=30, b=10, l=30, r=30),
                            height=250,
                            paper_bgcolor="rgba(0,0,0,0)",
                            plot_bgcolor="rgba(0,0,0,0)"
                        )
                        st.plotly_chart(fig_gauge, use_container_width=True)
                        
                        # Banner alert
                        if is_placed:
                            status_html = """
                            <div style="background: linear-gradient(135deg, #ECFDF5 0%, #D1FAE5 100%); border-left: 5px solid #10B981; padding: 15px; border-radius: 12px; margin-top: 10px;">
                                <h4 style="color: #065F46; margin: 0; font-size: 16px; font-weight: 700;">🎯 PREDICTION: PLACED</h4>
                                <p style="color: #047857; margin: 4px 0 0 0; font-size: 13px;">The student is highly competitive and is likely to clear recruitment filters.</p>
                            </div>
                            """
                        else:
                            status_html = """
                            <div style="background: linear-gradient(135deg, #FEF2F2 0%, #FEE2E2 100%); border-left: 5px solid #EF4444; padding: 15px; border-radius: 12px; margin-top: 10px;">
                                <h4 style="color: #991B1B; margin: 0; font-size: 16px; font-weight: 700;">⚠️ PREDICTION: NOT YET PLACED</h4>
                                <p style="color: #B91C1C; margin: 4px 0 0 0; font-size: 13px;">The profile has score combinations that fall below standard recruitment cutoffs.</p>
                            </div>
                            """
                        st.markdown(status_html, unsafe_allow_html=True)
                            
                    with col_res2:
                        st.markdown("##### 📈 Personalized Improvement Roadmap")
                        
                        recommendations = []
                        if input_cgpa < 7.5:
                            recommendations.append(("📚 Academic Booster", f"Raise CGPA from <b>{input_cgpa:.1f}</b> closer to <b>7.8+</b> to bypass initial screen cutoffs for top employers."))
                        if input_skill_score < 75:
                            recommendations.append(("💻 Develop Technical Skills", f"Boost the Technical Skill Score from <b>{input_skill_score}</b> to <b>80+</b> via programming practice or project work."))
                        if input_internships == 0:
                            recommendations.append(("💼 Complete an Internship", "Moving from 0 to 1 internship completion is the highest ROI action for placements."))
                        if input_certifications == 0:
                            recommendations.append(("📜 Domain Certification", "Earn at least 1 industry certification (AWS, Salesforce, Java, or Google Cloud) to validate skills."))
                        if input_attendance < 75:
                            recommendations.append(("🏫 Academic Regularity", f"Attend classes regularly to keep attendance above 75% (currently <b>{input_attendance:.1f}%</b>)."))
                            
                        if len(recommendations) == 0:
                            recommendations.append(("🚀 Practice & Refine", "Maintain current levels. Work on mock aptitude tests and group communication sessions to boost placement success."))
                            
                        for title, text in recommendations:
                            st.markdown(f"""
                            <div style="background-color: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 10px; padding: 12px 16px; margin-bottom: 10px;">
                                <span style="font-weight: 700; color: #1E293B; font-size: 14px;">{title}</span>
                                <p style="color: #475569; margin: 4px 0 0 0; font-size: 12.5px;">{text}</p>
                            </div>
                            """, unsafe_allow_html=True)

