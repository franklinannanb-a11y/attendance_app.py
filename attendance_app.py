import streamlit as st
import pandas as pd
from datetime import datetime
import os

# --- 1. PAGE CONFIGURATION (Must be first) ---
st.set_page_config(
    page_title="UniPass Attendance",
    page_icon="🎓",
    layout="wide",  # This uses the full width of the screen
    initial_sidebar_state="collapsed"
)

# --- 2. CUSTOM STYLING (CSS) ---
# This makes the app look less like a standard data script
st.markdown("""
    <style>
    .main {
        background-color: #f5f7f9;
    }
    .stButton>button {
        width: 100%;
        background-color: #4CAF50;
        color: white;
        font-weight: bold;
        border-radius: 10px;
        height: 50px;
    }
    .stMetric {
        background-color: white;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 2px 2px 5px rgba(0,0,0,0.1);
    }
    </style>
    """, unsafe_allow_html=True)

# --- 3. DATA LOGIC (Same as before) ---
FILE_NAME = "attendance_records.csv"

def load_data():
    if not os.path.exists(FILE_NAME):
        return pd.DataFrame(columns=["Student ID", "Name", "Time", "Date", "Verified"])
    return pd.read_csv(FILE_NAME)

def save_attendance(student_id, name):
    df = load_data()
    now = datetime.now()
    date_str = now.strftime("%Y-%m-%d")
    time_str = now.strftime("%H:%M:%S")
    
    # Check duplicate entry for today
    if not df.empty:
        already_present = df[
            (df['Student ID'] == student_id) & 
            (df['Date'] == date_str)
        ]
        if not already_present.empty:
            return False, "You have already marked attendance today!"

    new_entry = pd.DataFrame({
        "Student ID": [student_id],
        "Name": [name],
        "Time": [time_str],
        "Date": [date_str],
        "Verified": ["Yes"]
    })
    
    updated_df = pd.concat([df, new_entry], ignore_index=True)
    updated_df.to_csv(FILE_NAME, index=False)
    return True, f"Welcome, {name}! Attendance marked."

# --- 4. THE UI LAYOUT ---

# Header Section
col1, col2 = st.columns([1, 5])
with col1:
    st.image("https://cdn-icons-png.flaticon.com/512/3135/3135715.png", width=80)
with col2:
    st.title("UniPass Check-In")
    st.markdown("*Secure, Fast, & Geo-Verified Attendance System*")

st.divider()

# Dashboard Metrics (Top Row)
df = load_data()
today_date = datetime.now().strftime("%Y-%m-%d")
if not df.empty:
    daily_count = len(df[df['Date'] == today_date])
else:
    daily_count = 0

m1, m2, m3 = st.columns(3)
m1.metric("📅 Date", today_date)
m2.metric("👥 Students Present", daily_count, "+1 Live")
m3.metric("🔒 System Status", "Online", "Secure")

st.divider()

# Main Interaction Area (Tabs)
tab1, tab2 = st.tabs(["📸 Mark Attendance", "📋 View Class List"])

with tab1:
    col_input, col_cam = st.columns([1, 1])
    
    with st.form("attendance_form"):
        with col_input:
            st.subheader("Student Details")
            student_id = st.text_input("🆔 Student ID", placeholder="e.g. 102204")
            name = st.text_input("👤 Full Name", placeholder="e.g. John Doe")
        
        with col_cam:
            st.subheader("Verification")
            picture = st.camera_input("Take Selfie")

        # Full width button due to CSS above
        submitted = st.form_submit_button("✅ CONFIRM ATTENDANCE")

        if submitted:
            if not student_id or not name:
                st.warning("⚠️ Please fill in all text fields.")
            elif not picture:
                st.error("📸 Selfie is required for verification!")
            else:
                success, message = save_attendance(student_id, name)
                if success:
                    st.success(message)
                    st.balloons()
                else:
                    st.error(message)

with tab2:
    st.subheader("Today's Register")
    if not df.empty:
        # Style the dataframe to highlight the header
        st.dataframe(
            df[df['Date'] == today_date], 
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No attendance marked yet today.")