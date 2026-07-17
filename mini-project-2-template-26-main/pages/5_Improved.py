import streamlit as st
import time
import pandas as pd

# Set page to wide mode to give us a proper dashboard layout
st.set_page_config(page_title="Gamified Arena", layout="wide")

filename = "Mini Project 2 - Instructor Database.xlsx"

# 1. Centralized Single-Point Data Read (Improves Code Quality)
users = pd.read_excel(filename, sheet_name='Users')
challenges = pd.read_excel(filename, sheet_name="Challenges")
questions = pd.read_excel(filename, sheet_name="Questions")
assoc_data = pd.read_excel(filename, sheet_name="Challenge-Users")
timerecord = pd.read_excel(filename, sheet_name="Timerecord")

# Initialize Session State Variables
if "start_time" not in st.session_state:
    st.session_state["start_time"] = None
if "current_challenge_id" not in st.session_state:
    st.session_state["current_challenge_id"] = None

# Title
st.title("🧮 The Gamified Math Arena")
st.markdown("---")

# ==========================================
# SIDEBAR / GLOBAL CONTROLS
# ==========================================
current_user = st.selectbox("🎭 Choose Your Avatar (User):", users["username"])
current_user_id = int(users.loc[users["username"] == current_user, "id"].iloc[0])

# Get all challenge IDs assigned to this user
assigned_challenge_ids = assoc_data.loc[assoc_data["user_id"] == current_user_id, "challenge_id"].tolist()

# Find which challenges this user already completed successfully
completed_challenge_ids = timerecord.loc[timerecord["user_id"] == current_user_id, "challenge_id"].tolist()
completed_challenge_ids = list(set(completed_challenge_ids)) # Remove duplicates

# Filter into Pending vs Completed lists
pending_challenges = [c_id for c_id in assigned_challenge_ids if c_id not in completed_challenge_ids]

# Calculate active streak
user_total_completed = len(completed_challenge_ids)
streak_bonus = "🔥" * min(5, user_total_completed) if user_total_completed > 0 else "🥚"

# ==========================================
# MAIN DASHBOARD LAYOUT (2-COLUMN SPLIT)
# ==========================================
col1, col2 = st.columns([1, 2])

# ------------------------------------------
# COLUMN 1: CONTROLS & STATUS BADGES
# ------------------------------------------
with col1:
    st.subheader("📊 Player Profile")
    st.metric(label="Total Score / Completed", value=f"{user_total_completed} Solved", delta=f"{streak_bonus} Streak")
    
    st.subheader("⚔️ Available Quests")
    
    if len(pending_challenges) == 0:
        st.success("🎉 Victory! You've cleared all assigned challenges!")
        selected_quest = None
    else:
        # User selects a challenge. Displaying +1 shifts 0-indexed IDs to human-readable numbers
        quest_options = {c_id: f"🛡️ Challenge #{c_id + 1}" for c_id in pending_challenges}
        selected_quest = st.radio("Pick a target to attack:", options=pending_challenges, format_func=lambda x: quest_options[x])

    # Show History Expeditions
    if completed_challenge_ids:
        st.subheader("📜 Completed Quests")
        for comp_id in completed_challenge_ids:
            st.markdown(f"✅ *Challenge #{comp_id + 1} Cleared*")

# ------------------------------------------
# COLUMN 2: THE MATH BATTLEGROUND
# ------------------------------------------
with col2:
    st.subheader("🌋 Active Battleground")
    
    if selected_quest is None:
        st.info("Select an active quest from the left panel to begin the battle!")
    else:
        challenge_id = selected_quest
        
        # ONE-CLICK AUTO TIMER LOGIC:
        # If the user switches to a new challenge, reset and trigger the start timer immediately
        if st.session_state["current_challenge_id"] != challenge_id:
            st.session_state["current_challenge_id"] = challenge_id
            st.session_state["start_time"] = time.time() # Timer starts right now automatically!
            
        # Retrieve target question expression & answer
        question_id = int(challenges.loc[challenges["id"] == challenge_id, "question_id"].iloc[0])
        expression = questions.loc[questions["id"] == question_id, "expression"].iloc[0]
        correct_answer = questions.loc[questions["id"] == question_id, "answer"].iloc[0]
        
        # Display the question inside a clean visual container card
        with st.container(border=True):
            st.markdown(f"### ⚔️ Solve the Expression:")
            st.markdown(f"## `{expression}`")
            st.info("🕒 **The timer is running!** Type your solution and strike the submit button.")

            # Form for answering the active challenge
            # Form for answering the active challenge
            with st.form(key=f"arena_form_{challenge_id}"):
                user_answer = st.number_input("Your Answer:", value=None, placeholder="Type the number...", key=f"ans_{challenge_id}")

                # REMOVE the disabled=is_input_empty parameter here so the button can be clicked!
                submit_answer = st.form_submit_button("💥 Strike / Submit")
                
                if submit_answer:
                    # Defensive Check: If they click submit but the input is empty, show a warning!
                    if user_answer is None:
                        st.warning("⚠️ Please enter a number before striking!")
                    elif user_answer == correct_answer:
                        end_time = time.time()
                        # Calculate the exact elapsed time duration
                        elapsed_time = int(end_time - st.session_state["start_time"])
                        
                        # Save the record using the pristine challenge_id index directly
                        timerecord_id = len(timerecord)
                        timerecord.loc[timerecord_id] = [timerecord_id, challenge_id, current_user_id, elapsed_time]
                        
                        # Write back to Excel sheets safely
                        with pd.ExcelWriter(filename, mode='a', if_sheet_exists='replace') as f:
                            timerecord.to_excel(f, sheet_name="Timerecord", index=False)
                        
                        # Trigger screen celebrations!
                        st.balloons()
                        st.success(f"🏆 **CRITICAL HIT!** Correct answer smashed in **{elapsed_time}s**!")
                        
                        time.sleep(1.5)
                        st.rerun()
                    else:
                        st.error("❌ **BLOCK!** That answer is incorrect. The timer is still ticking, recalculate!")