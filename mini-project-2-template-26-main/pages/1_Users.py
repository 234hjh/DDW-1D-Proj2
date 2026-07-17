import streamlit as st
import pandas as pd
from library import EvaluateExpression 

filename = "Mini Project 2 - Instructor Database.xlsx"
users = pd.read_excel(filename, sheet_name="Users")
users

with st.form("new_user", clear_on_submit=True):
    new_username = st.text_input("New Username:")
    new_name = st.text_input("Full Name:")

    submit = st.form_submit_button("Update User Table")

if submit:
    # 1. Check if both fields are filled
    if new_username and new_name:
        
        # 2. Check for duplicates: See if new_username is already in the 'username' column
        if new_username in users['username'].values:
            st.error(f"Error: The username '{new_username}' already exists!")
            
        else:
            # 3. If no duplicate, proceed to add the user
            users.loc[len(users)] = [len(users), new_username, new_name]
            
            with pd.ExcelWriter(filename, mode='a', if_sheet_exists='replace') as f:
                users.to_excel(f, sheet_name="Users", index=False)
            
            st.success(f"User '{new_username}' added successfully!")
            st.rerun()
    else:
        st.warning("Please fill in both fields.")


