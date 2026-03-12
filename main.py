import streamlit as st
from streamlit_gsheets import GSheetsConnection
import pandas as pd
import time

# --- CONFIGURATION ---
# Replace this with your actual Google Sheet URL
SHEET_URL = "https://docs.google.com/spreadsheets/d/your-id-here/edit#gid=0"

st.set_page_config(page_title="Cloud Quiz Pro", page_icon="☁️")

# Create Connection
conn = st.connection("gsheets", type=GSheetsConnection)

# --- HELPER FUNCTIONS ---
def fetch_data(worksheet):
    return conn.read(spreadsheet=SHEET_URL, worksheet=worksheet)

def update_leaderboard(name, score):
    # Fetch existing, add new row, and update
    existing_data = fetch_data("Leaderboard")
    new_entry = pd.DataFrame([{"Name": name, "Score": score}])
    updated_df = pd.concat([existing_data, new_entry], ignore_index=True)
    conn.update(spreadsheet=SHEET_URL, worksheet="Leaderboard", data=updated_df)

# --- APP LOGIC ---
st.title("☁️ Cloud-Synced Quiz")

menu = ["Take Test", "Leaderboard", "Admin Panel"]
choice = st.sidebar.selectbox("Menu", menu)

if choice == "Admin Panel":
    pwd = st.text_input("Admin Password", type="password")
    if pwd == "admin123":
        st.info("Directly edit your Google Sheet 'Questions' tab to add MCQs!")
        st.link_button("Open Google Sheet", SHEET_URL)

elif choice == "Leaderboard":
    st.header("🏆 Live Rankings")
    data = fetch_data("Leaderboard")
    if not data.empty:
        st.dataframe(data.sort_values(by="Score", ascending=False), use_container_width=True)
    else:
        st.write("No scores yet.")

else:
    st.header("📝 Start Assessment")
    questions = fetch_data("Questions")
    
    if questions.empty:
        st.warning("No questions found in the cloud.")
    else:
        name = st.text_input("Enter Name")
        if name:
            with st.form("quiz"):
                answers = []
                for i, row in questions.iterrows():
                    st.write(f"**{row['Question']}**")
                    ans = st.radio("Select:", [row['A'], row['B'], row['C'], row['D']], key=f"q{i}")
                    answers.append(ans)
                
                if st.form_submit_button("Submit"):
                    score = 0
                    for i, row in questions.iterrows():
                        if answers[i] == row['Correct']:
                            score += 1
                    
                    update_leaderboard(name, score)
                    st.success(f"Score Saved! You got {score} points.")
                    st.balloons()
