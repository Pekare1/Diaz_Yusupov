import streamlit as st
import json
import os
import re
from datetime import datetime

# --- CONFIGURATION & WIUT STYLE ---
st.set_page_config(page_title="Gratitude Survey - WIUT", page_icon="🌿")

# Custom CSS to match WIUT colors (Blue and Gold/Green)
st.markdown("""
    <style>
    .main { background-color: #f0f4f8; }
    .stButton>button { background-color: #2e7d32; color: white; width: 100%; }
    .stProgress > div > div > div > div { background-color: #2e7d32; }
    </style>
    """, unsafe_allow_html=True)

# --- DATA STORAGE SETUP ---
RESULTS_DIR = "results"
if not os.path.exists(RESULTS_DIR):
    os.makedirs(RESULTS_DIR)

# --- SURVEY DATA (Your Questions from the project) ---
questions = [
    {"q": "How often do you feel thankful for the small things in your daily life?", "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)]},
    {"q": "Do you express gratitude to others when they help you?", "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)]},
    {"q": "How often do you reflect on the positive events of your day?", "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)]},
    {"q": "Do you feel a sense of appreciation for your health and well-being?", "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)]},
    {"q": "How frequently do you acknowledge the efforts of people around you?", "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)]},
    {"q": "Do you find it easy to identify things you are grateful for?", "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)]},
    {"q": "How often do you feel lucky for the opportunities you have?", "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)]},
    {"q": "Do you practice gratitude even during difficult times?", "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)]},
    {"q": "How often do you notice the beauty in nature or your surroundings?", "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)]},
    {"q": "Do you feel that practicing gratitude improves your overall mood?", "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)]},
    {"q": "How often do you write down things you are grateful for?", "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)]},
    {"q": "Do you feel a deep sense of appreciation for your family and friends?", "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)]},
    {"q": "How frequently do you feel a sense of wonder about life?", "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)]},
    {"q": "Do you believe that focusing on the good helps you stay positive?", "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)]},
    {"q": "How often do you start your day with a grateful thought?", "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)]}
]

# --- STATE LOGIC ---
def get_state(score):
    if score <= 20: return {"state": "Low Gratitude", "desc": "You might benefit from daily gratitude exercises.", "col": "#e53935"}
    elif score <= 45: return {"state": "Moderate Gratitude", "desc": "You have a healthy outlook but can improve.", "col": "#ffa000"}
    else: return {"state": "High Gratitude", "desc": "Excellent! Your positive outlook is very strong.", "col": "#2e7d32"}

# --- APP INTERFACE ---
st.title("🌿 Gratitude Practices Assessment")
st.subheader("WIUT - Fundamentals of Programming Project")

# 1. User Info Section
if 'step' not in st.session_state: st.session_state.step = "info"
if 'answers' not in st.session_state: st.session_state.answers = []

if st.session_state.step == "info":
    with st.form("user_details"):
        surname = st.text_input("Surname")
        given_name = st.text_input("Given Name")
        student_id = st.text_input("Student ID (8 digits)")
        dob = st.text_input("Date of Birth (DD/MM/YYYY)")
        
        submitted = st.form_submit_button("Start Survey")
        if submitted:
            if not re.match(r"^\d{8}$", student_id):
                st.error("Student ID must be exactly 8 digits.")
            elif not surname or not given_name:
                st.error("Please fill in all name fields.")
            else:
                st.session_state.user = {"surname": surname, "name": given_name, "id": student_id, "dob": dob}
                st.session_state.step = "survey"
                st.rerun()

# 2. Survey Section
elif st.session_state.step == "survey":
    q_idx = len(st.session_state.answers)
    if q_idx < len(questions):
        st.progress((q_idx) / len(questions))
        st.write(f"### Question {q_idx + 1}")
        q_data = questions[q_idx]
        choice = st.radio(q_data["q"], [o[0] for o in q_data["opts"]], key=f"q{q_idx}")
        
        if st.button("Next"):
            points = next(o[1] for o in q_data["opts"] if o[0] == choice)
            st.session_state.answers.append({"q": q_data["q"], "ans": choice, "pts": points})
            st.rerun()
    else:
        st.session_state.step = "results"
        st.rerun()

# 3. Results Section
elif st.session_state.step == "results":
    total_score = sum(a['pts'] for a in st.session_state.answers)
    state_info = get_state(total_score)
    
    st.balloons()
    st.header(f"Results for {st.session_state.user['name']} {st.session_state.user['surname']}")
    st.markdown(f"### Your State: <span style='color:{state_info['col']}'>{state_info['state']}</span>", unsafe_allow_html=True)
    st.write(state_info['desc'])
    st.metric("Total Score", f"{total_score} / 60")

    # Auto-save
    res_data = {**st.session_state.user, "total_score": total_score, "timestamp": str(datetime.now())}
    filename = f"{RESULTS_DIR}/{st.session_state.user['id']}_result.json"
    with open(filename, "w") as f:
        json.dump(res_data, f)
    
    st.success(f"Results automatically saved to server! File: {filename}")
    
    if st.button("Restart"):
        st.session_state.clear()
        st.rerun()