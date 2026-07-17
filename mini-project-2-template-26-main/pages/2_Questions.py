import streamlit as st
import pandas as pd
import library
import importlib

# Force reload the library module every time the page reruns
importlib.reload(library)
from library import EvaluateExpression

# ... rest of your code ...
print("Methods in EvaluateExpression:", dir(library.EvaluateExpression))

filename = "Mini Project 2 - Instructor Database.xlsx"

# Read user table
users = pd.read_excel(filename, sheet_name="Users")

# ==========================================
# TODO: Task 1 - Read the "Questions" sheet
# ==========================================
question_data = pd.read_excel(filename, sheet_name="Questions")

st.header("Questions List")
st.write(question_data)

st.header("Create New Question")
with st.form("new_question"):
    expression = st.text_input("Write a Math expression:")
    
    # Only calculate if there is an expression
    answer = None
    if expression:
        evaluator = EvaluateExpression(expression)
        # Only evaluate if the expression is valid
        if evaluator.is_valid_expression():
            answer = evaluator.evaluate()
        else:
            st.error("Invalid expression. Please check your math characters.")

    # Display the result
    if answer is not None:
        st.write("Answer:", answer)
    
    selected_users = st.multiselect("Select Users to answer this challenge.", users["username"])
    submit = st.form_submit_button("Create Question")

# Process submissions
if submit and expression and expression != "" and selected_users != []:
    
    # ==========================================================
    # TODO: Task 4 - Read Challenges & Challenge-Users tables
    # ==========================================================
    challenge_data = pd.read_excel(filename, sheet_name="Challenges")
    assoc_data = pd.read_excel(filename, sheet_name="Challenge-Users")

    # Set up row indexes/IDs for new data entries
    question_id = len(question_data)
    challenge_id = len(challenge_data)
    assoc_id = len(assoc_data)
    
    # Append the new row entries to our tracking DataFrames
    question_data.loc[question_id] = [question_id, expression, answer]
    challenge_data.loc[challenge_id] = [challenge_id, question_id]

    # Map the challenge to every chosen recipient user
    for user in selected_users:
        user_id = int(users.loc[users["username"] == user, "id"].iloc[0])
        assoc_data.loc[assoc_id] = [assoc_id, challenge_id, user_id]
        assoc_id += 1  # Increment ID safely to avoid row overwrites

    # ==========================================================
    # TODO: Task 5 - Update the Excel file sheets with new data
    # ==========================================================
    with pd.ExcelWriter(filename, mode='a', if_sheet_exists='replace') as f:
        question_data.to_excel(f, sheet_name="Questions", index=False)
        challenge_data.to_excel(f, sheet_name="Challenges", index=False)
        assoc_data.to_excel(f, sheet_name="Challenge-Users", index=False)

    # Force Streamlit to rerun and refresh the main display tables instantly
    st.rerun()