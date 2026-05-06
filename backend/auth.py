import json
import os
import streamlit as st

USERS_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'users.json')

def load_users():
    if not os.path.exists(USERS_FILE):
        return {}
    with open(USERS_FILE, 'r') as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return {}

def save_users(users):
    with open(USERS_FILE, 'w') as f:
        json.dump(users, f, indent=4)

def init_session():
    """Initializes authentication variables in Streamlit session state."""
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False
    if 'username' not in st.session_state:
        st.session_state.username = None
    if 'is_premium' not in st.session_state:
        st.session_state.is_premium = False

def signup(username, password):
    if " " in username:
        return False, "Username cannot contain spaces."
        
    users = load_users()
    if username in users:
        return False, "Username already exists."
    
    users[username] = {
        "password": password,
        "is_premium": False
    }
    save_users(users)
    return True, "Account created successfully! Please log in."

def login(username, password):
    users = load_users()
    if username not in users or users[username]["password"] != password:
        return False, "Invalid username or password."
    
    st.session_state.logged_in = True
    st.session_state.username = username
    st.session_state.is_premium = users[username].get("is_premium", False)
    return True, "Login successful!"

def logout():
    st.session_state.logged_in = False
    st.session_state.username = None
    st.session_state.is_premium = False

def upgrade_to_premium(username):
    users = load_users()
    if username in users:
        users[username]["is_premium"] = True
        save_users(users)
        st.session_state.is_premium = True
        return True
    return False
