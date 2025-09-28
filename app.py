import os
os.environ["TRANSFORMERS_NO_TF"] = "1"
import streamlit as st
import sqlite3
import hashlib
import re
import base64
import time

from utils.extract import extract_text_from_pdf, extract_text_from_image
from utils.classify import load_classifier
from utils.summarize import load_summarizer, summarize_text, simplify_text
# Ensure any previously cached models are cleared so updated safetensors models load
st.cache_resource.clear()
# -------------------- CACHED MODEL LOADERS -------------------- #
@st.cache_resource(show_spinner=True)
def get_classifier():
    return load_classifier()

@st.cache_resource(show_spinner=True)
def get_summarizer():
    return load_summarizer()
from utils.storage import create_table, insert_policy, fetch_all_policies, delete_policy
from utils.tts import text_to_speech
from utils.translate import translate_to_hindi, translate_to_marathi

# -------------------- DATABASE -------------------- #
DB_NAME = "policy_app.db"
conn = sqlite3.connect(DB_NAME, check_same_thread=False)
c = conn.cursor()

def create_user_table():
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            email TEXT,
            password TEXT
        )
    """)
    conn.commit()

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def add_user(username, email, password):
    c.execute("INSERT INTO users (username,email,password) VALUES (?,?,?)",
              (username, email, hash_password(password)))
    conn.commit()

def login_user(username, password):
    c.execute("SELECT * FROM users WHERE username=? AND password=?",
              (username, hash_password(password)))
    return c.fetchone()

# -------------------- INITIALIZATION -------------------- #
create_table()
create_user_table()
st.set_page_config(page_title="PolicyMitr", page_icon="📜", layout="wide")

# -------------------- LOCAL BACKGROUND IMAGES -------------------- #
backgrounds = {
    "🏠 Home": "backgrounds/home.jpg",
    "🔐 Login": "backgrounds/login.jpg",
    "🆕 Signup": "backgrounds/signup.jpg",
    "📂 Policy Processor": "backgrounds/processor.jpg",
    "📁 My Policies": "backgrounds/policies.jpg",
    "🤖 Chatbot": "backgrounds/chatbot.jpg"
}

def get_base64_image(image_path):
    try:
        with open(image_path, "rb") as img_file:
            return base64.b64encode(img_file.read()).decode()
    except FileNotFoundError:
        return None

if "current_page" not in st.session_state:
    st.session_state.current_page = "🏠 Home"

current_bg_path = backgrounds.get(st.session_state.current_page, backgrounds["🏠 Home"])
current_bg_base64 = get_base64_image(current_bg_path)

# -------------------- CUSTOM CSS -------------------- #
text_color = "white" if st.session_state.current_page == "🏠 Home" else "black"

if current_bg_base64:
    st.markdown(f"""
    <style>
    html, body, .stApp {{
        background: url("data:image/jpg;base64,{current_bg_base64}") no-repeat center center fixed;
        background-size: cover;
        min-height: 100vh;
        margin: 0;
        padding: 0;
        color: {text_color} !important;
    }}
    .stApp::before {{
        content: "";
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: rgba(0,0,0,0.45);
        z-index: -1;
    }}
    [data-testid="stSidebar"] {{
        background: white !important;
        color: black !important;
        box-shadow: 0 0 10px rgba(0,0,0,0.15);
    }}
    [data-testid="stSidebar"] * {{
        color: black !important;
        font-weight: 500;
    }}
    .stButton button {{
        background: linear-gradient(90deg, #6a11cb, #2575fc);
        color: white;
        border: none;
        border-radius: 30px;
        padding: 0.6rem 1.2rem;
        font-weight: bold;
        transition: all 0.3s ease;
    }}
    .stButton button:hover {{
        background: linear-gradient(90deg, #2575fc, #6a11cb);
        transform: scale(1.07);
    }}
    .chat-bubble {{
        border-radius: 15px;
        padding: 12px;
        margin: 6px 0;
        max-width: 75%;
    }}
    .user-msg {{
        background: #6a11cb;
        color: white;
        border-radius: 15px 15px 0 15px;
        margin-left: auto;
    }}
    .bot-msg {{
        background: rgba(255, 255, 255, 0.85);
        color: #2c3e50;
        border-radius: 15px 15px 15px 0;
        margin-right: auto;
    }}
    h1, h2, h3, h4, h5, p, .stMarkdown {{
        color: {text_color} !important;
    }}
    </style>
    """, unsafe_allow_html=True)

# -------------------- NAVIGATION -------------------- #
menu = ["🏠 Home", "🔐 Login", "🆕 Signup", "📂 Policy Processor", "📁 My Policies", "🤖 Chatbot"]
choice = st.sidebar.radio("🌈 Explore", menu, index=menu.index(st.session_state.current_page))

if choice != st.session_state.current_page:
    st.session_state.current_page = choice
    time.sleep(0.4)
    st.rerun()

# -------------------- HOME -------------------- #
if choice == "🏠 Home":
    st.title("🎉 Welcome to PolicyMitr!")
    st.markdown("""
    **Hi there! 👋 I'm your friendly policy buddy.**  
    Let's make policies **easy, colorful & fun!**

    - 🔐 Login & Signup easily  
    - 📂 Upload PDFs or Images  
    - 🧠 AI-Powered Summarization  
    - 🌏 Translate in Hindi/Marathi  
    - 🎧 Listen in multiple voices  
    - 💾 Save & revisit anytime  
    - 🤖 Chat with me for help!  
    """)

# -------------------- SIGNUP -------------------- #
elif choice == "🆕 Signup":
    st.subheader("Create Your Account 🚀")
    username = st.text_input("Choose Username")
    email = st.text_input("Your Email")
    password = st.text_input("Create Password", type="password")

    if st.button("Sign Up"):
        if not username or not email or not password:
            st.error("⚠️ Fill in all fields!")
        else:
            try:
                add_user(username, email, password)
                st.success("🎊 Account created! Redirecting to Login...")
                st.session_state.current_page = "🔐 Login"
                st.rerun()
            except sqlite3.IntegrityError:
                st.error("⚠️ Username already exists!")

# -------------------- LOGIN -------------------- #
elif choice == "🔐 Login":
    st.subheader("Welcome Back!")
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        user = login_user(username, password)
        if user:
            st.session_state["logged_in"] = True
            st.session_state["username"] = username
            st.success(f"Welcome, {username}!")
            st.session_state.current_page = "📂 Policy Processor"
            st.rerun()
        else:
            st.error("❌ Invalid username or password.")

# -------------------- POLICY PROCESSOR -------------------- #
elif choice == "📂 Policy Processor":
    if not st.session_state.get("logged_in"):
        st.warning("⚠️ Login first to process policies!")
        st.stop()

    classifier = get_classifier()
    summarizer = get_summarizer()

    st.subheader("Upload & Process Policy")
    uploaded_file = st.file_uploader("Upload PDF/Image", type=["pdf", "png", "jpg", "jpeg"])

    if uploaded_file:
        text = extract_text_from_pdf(uploaded_file) if uploaded_file.type == "application/pdf" else extract_text_from_image(uploaded_file)
        if not text:
            st.error("❌ Couldn't read your file. Try again!")
            st.stop()

        
        categories = [
            # Core Government Functions
            "Defense and Security",
            "Law and Order",
            "Judiciary and Legal Affairs",
            "Administrative Reforms",
            "Foreign Policy and Relations",
            
            # Economic and Financial
            "Taxation and Revenue",
            "Banking and Finance",
            "Trade and Commerce",
            "Industrial Policy",
            "Economic Development",
            "Budget and Public Finance",
            
            # Social and Welfare
            "Education and Skill Development",
            "Healthcare and Medical Services", 
            "Social Welfare and Protection",
            "Women and Child Development",
            "Elderly Care and Pensions",
            "Disability Rights and Support",
            
            # Infrastructure and Development
            "Transportation and Roads",
            "Urban Development and Planning",
            "Rural Development",
            "Housing and Construction",
            "Telecommunications and IT",
            "Energy and Power",
            
            # Environment and Resources
            "Environment and Climate Change",
            "Water Resources and Management",
            "Forest and Wildlife Conservation",
            "Pollution Control",
            "Natural Disaster Management",
            
            # Agriculture and Food
            "Agriculture and Farming",
            "Food Security and Distribution",
            "Animal Husbandry and Dairy",
            "Fisheries and Marine Resources",
            
            # Employment and Labor
            "Employment Generation",
            "Labor Rights and Welfare",
            "Industrial Relations",
            "Skill Development and Training",
            
            # Special Focus Areas
            "Tribal Affairs and Development",
            "Minority Affairs",
            "Sports and Recreation",
            "Arts and Culture",
            "Science and Technology",
            "Space and Research"
        ]

        category = classifier(text[:1000], candidate_labels=categories, multi_label=False)["labels"][0]
        summary = summarize_text(summarizer, text, max_words=150)
        simplified = simplify_text(summary)

        insert_policy(category, summary, simplified)

        st.success(f"Detected Category: {category}")
        st.write(f"### Summary\n{summary}")
        st.write(f"### Simplified\n{simplified}")

        # -------------------- Translation -------------------- #
        language = st.radio("Translate to:", ["Hindi", "Marathi"])
        translated_text = None
        if st.button("Translate"):
            translated_text = translate_to_hindi(summary) if language == "Hindi" else translate_to_marathi(summary)
            st.text_area(f"{language} Translation", translated_text, height=150)

        # -------------------- Listen -------------------- #
        st.subheader("Listen")
        listen_version = st.radio("Listen to:", ["Original", "Translated"])
        listen_lang = st.radio("Choose Voice:", ["English", "Hindi", "Marathi"])

        if st.button("Play"):
            text_to_read = summary if listen_version == "Original" else (
                translated_text or translate_to_hindi(summary) if listen_lang == "Hindi" else translate_to_marathi(summary)
            )
            lang_code = {"English": "en", "Hindi": "hi", "Marathi": "mr"}[listen_lang]
            audio = text_to_speech(text_to_read, lang=lang_code)
            if audio:
                st.audio(audio, format="audio/mp3")
            else:
                st.error("Couldn’t generate audio.")

# -------------------- MY POLICIES -------------------- #
elif choice == "📁 My Policies":
    if not st.session_state.get("logged_in"):
        st.warning("⚠️ Please login first!")
        st.stop()

    st.subheader("Your Saved Policies")
    policies = fetch_all_policies()
    if policies:
        for pid, category, summary, simplified in policies:
            with st.expander(f"{category}"):
                st.markdown(f"**Summary:** {summary}")
                st.markdown(f"**Simplified:** {simplified}")
                if st.button(f"Delete {category}", key=f"del_{pid}"):
                    delete_policy(pid)
                    st.success(f"Deleted policy {category}")
                    st.rerun()
    else:
        st.info("No saved policies yet!")

# -------------------- CHATBOT -------------------- #
elif choice == "🤖 Chatbot":
    st.subheader("🤖 Your Friendly Policy Chatbot ")
    st.markdown("Hi 👋! I’m **Mitra**, your AI-powered assistant. Ask me anything about **this app, its features, or government policies**!")

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    # -------------------- Gemini API Setup -------------------- #
    import google.generativeai as genai

    # Configure with your Gemini API key
    genai.configure(api_key="AIzaSyAQvS-ekzITq7eZQw-8dq4ObSXOjRT66A0")

    # Create model
    model = genai.GenerativeModel("gemini-2.5-flash")

    # User input
    user_input = st.text_input("💬 Type your question:")

    if st.button("Send") and user_input:
        # Save user message
        st.session_state.chat_history.append(("user", user_input))

        try:
            # Prepare chat history as context
            history_text = "\n".join(
                [f"User: {u}\nBot: {b}" for u, b in zip(
                    [m for r, m in st.session_state.chat_history if r == "user"],
                    [m for r, m in st.session_state.chat_history if r == "bot"] + [""]
                )]
            )

            # Generate response
            prompt = f"""
You are Mitra, a friendly AI chatbot inside the PolicyMitr app. 
Your job is to help users understand how this app works, its features, and provide 
information about government policies in a simple, friendly way.

Here is the chat history so far:
{history_text}

The user just asked: {user_input}

Reply in a helpful, engaging way.
"""

            response = model.generate_content(prompt)
            bot_reply = response.text.strip()

        except Exception as e:
            bot_reply = f"⚠️ Oops! Error: {str(e)}"

        # Save bot message
        st.session_state.chat_history.append(("bot", bot_reply))

    # -------------------- Display Conversation -------------------- #
    for role, msg in st.session_state.chat_history:
        if role == "user":
            st.markdown(f"<div class='chat-bubble user-msg'>{msg}</div>", unsafe_allow_html=True)
        else:
            st.markdown(f"<div class='chat-bubble bot-msg'>{msg}</div>", unsafe_allow_html=True)
