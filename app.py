
import streamlit as st
import pandas as pd
import numpy as np
import hashlib
import importlib
import database
import re
import altair as alt

from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

st.set_page_config(
    page_title="Data Cleaner Agent",
    page_icon="🧹",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# PREMIUM RESPONSIVE CSS
# ==========================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --primary: #5269e8;
    --secondary: #8067e9;
    --dark: #17243b;
    --bg: #f5f7fc;
    --muted: #77839a;
    --border: #e7ebf3;
}

.stApp {
    background: var(--bg);
    font-family: 'Inter', sans-serif;
}

.block-container {
    max-width: 1500px;
    padding: 2rem 2.5rem 3rem;
}

/* SIDEBAR */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #17243b, #263b60);
}

[data-testid="stSidebar"] * {
    color: #f5f7ff;
}

[data-testid="stSidebar"] hr {
    border-color: #405273;
}

[data-testid="stSidebar"] [role="radiogroup"] {
    gap: 7px;
}

[data-testid="stSidebar"] [role="radiogroup"] label {
    padding: 10px;
    border-radius: 11px;
    transition: .2s ease;
}

[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background: #34496d;
}

/* HEADINGS */
h1, h2, h3 {
    color: #1b2942;
    font-weight: 800;
    letter-spacing: -.6px;
}

h1 {
    font-size: clamp(1.8rem, 3vw, 2.4rem) !important;
}

/* HERO */
.hero-card {
    background: linear-gradient(115deg, #344fce, #6378ed 55%, #8267e8);
    padding: 32px;
    border-radius: 21px;
    color: white;
    margin-bottom: 25px;
    position: relative;
    overflow: hidden;
    box-shadow: 0 12px 30px rgba(67, 86, 205, .17);
}

.hero-card:after {
    content: "";
    position: absolute;
    height: 240px;
    width: 240px;
    border-radius: 50%;
    background: rgba(255,255,255,.09);
    right: -70px;
    top: -100px;
}

.hero-card h2 {
    color: white !important;
    font-size: 27px !important;
    margin: 12px 0;
}

.hero-card p {
    color: #e6eaff !important;
    font-size: 14px;
    margin: 0;
}

.hero-tag {
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1.5px;
    background: rgba(255,255,255,.17);
    border: 1px solid rgba(255,255,255,.22);
    padding: 7px 13px;
    border-radius: 30px;
    color: white;
}

/* METRICS */
[data-testid="stMetric"] {
    background: white;
    padding: 19px;
    border: 1px solid var(--border);
    border-radius: 16px;
    box-shadow: 0 5px 18px rgba(25,45,80,.045);
    transition: .2s ease;
}

[data-testid="stMetric"]:hover {
    transform: translateY(-3px);
    box-shadow: 0 9px 22px rgba(25,45,80,.09);
}

[data-testid="stMetricLabel"] {
    color: var(--muted);
    font-weight: 600;
}

[data-testid="stMetricValue"] {
    color: #1b2942;
    font-weight: 800;
}

/* BUTTONS */
.stButton > button,
.stDownloadButton > button {
    border-radius: 11px;
    min-height: 43px;
    font-weight: 650;
    transition: .2s ease;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    transform: translateY(-2px);
    border-color: var(--primary);
    color: var(--primary);
}

.stButton > button[kind="primary"] {
    background: linear-gradient(110deg, #405bd8, #7865e7);
    color: white;
    border: none;
    box-shadow: 0 5px 15px rgba(70,90,210,.18);
}

.stButton > button[kind="primary"]:hover {
    color: white;
}

/* INPUTS */
.stTextInput input,
.stTextArea textarea {
    border-radius: 10px;
    background: white;
}

div[data-baseweb="select"] > div {
    border-radius: 10px;
}

/* UPLOADER */
[data-testid="stFileUploader"] {
    background: white;
    border: 1.5px dashed #aab9e5;
    border-radius: 15px;
    padding: 16px;
}

/* TABLES */
[data-testid="stDataFrame"] {
    border: 1px solid var(--border);
    border-radius: 13px;
    overflow: hidden;
}

/* CONTAINERS */
[data-testid="stVerticalBlockBorderWrapper"] {
    border: 1px solid var(--border);
    border-radius: 17px;
    background: white;
    box-shadow: 0 5px 18px rgba(25,45,80,.04);
}

/* CHAT */
[data-testid="stChatMessage"] {
    background: white;
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 13px;
}

/* LOGIN */
.login-shell {
    background: linear-gradient(145deg, #182a4e, #3c5599 60%, #725ed0);
    border-radius: 23px;
    padding: 35px;
    min-height: 550px;
    height: 100%;
    color: white;
    position: relative;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}

.login-shell:before {
    content: "";
    position: absolute;
    width: 250px;
    height: 250px;
    right: -85px;
    top: -90px;
    background: rgba(255,255,255,.09);
    border-radius: 50%;
}

.login-shell:after {
    content: "";
    position: absolute;
    width: 190px;
    height: 190px;
    right: 70px;
    bottom: -100px;
    background: rgba(255,255,255,.08);
    border-radius: 50%;
}

.login-brand, .login-bottom {
    position: relative;
    z-index: 1;
}

.login-logo {
    width: 62px;
    height: 62px;
    border-radius: 18px;
    background: rgba(255,255,255,.16);
    border: 1px solid rgba(255,255,255,.22);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 31px;
    margin-bottom: 28px;
}

.login-shell h1 {
    color: white !important;
    font-size: clamp(28px, 3vw, 40px) !important;
    line-height: 1.2;
}

.login-shell p {
    color: #e3eaff !important;
    font-size: 14px;
    line-height: 1.7;
}

.login-feature {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-top: 20px;
    font-size: 13px;
    color: #f4f6ff;
}

.login-feature span {
    width: 31px;
    height: 31px;
    background: rgba(255,255,255,.15);
    border-radius: 9px;
    display: flex;
    align-items: center;
    justify-content: center;
}

.login-form-heading {
    font-size: 26px;
    font-weight: 800;
    color: #1b2942;
}

.login-form-subtitle {
    color: #7b879b;
    font-size: 13px;
    margin-bottom: 22px;
}

.login-note {
    background: #f1f4ff;
    padding: 13px;
    border-radius: 11px;
    color: #52658d;
    font-size: 12px;
    margin-top: 16px;
}

/* PROGRESS */
.stProgress > div > div {
    background: linear-gradient(90deg, #4263eb, #8267e9);
}

/* RESPONSIVE */
@media (max-width: 900px) {
    .block-container {
        padding: 1.5rem 1.2rem 2rem;
    }
    .login-shell {
        min-height: 450px;
    }
}

@media (max-width: 700px) {
    .block-container {
        padding: 1rem .8rem 2rem;
    }
    [data-testid="stHorizontalBlock"] {
        flex-wrap: wrap;
        gap: 12px;
    }
    [data-testid="column"] {
        min-width: 100%;
    }
    .login-shell {
        min-height: 350px;
        padding: 25px;
    }
    .login-shell h1 {
        font-size: 28px !important;
    }
    .hero-card {
        padding: 23px;
        border-radius: 16px;
    }
    .hero-card h2 {
        font-size: 22px !important;
    }
    [data-testid="stMetric"] {
        padding: 13px;
    }
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# UI HELPERS
# ==========================================

def show_hero(title, subtitle, tag="DATA CLEANER AGENT"):
    st.markdown(f"""
    <div class="hero-card">
        <span class="hero-tag">{tag}</span>
        <h2>{title}</h2>
        <p>{subtitle}</p>
    </div>
    """, unsafe_allow_html=True)


def show_section(title, subtitle=None):
    st.subheader(title)
    if subtitle:
        st.caption(subtitle)


# ==========================================
# DATABASE
# ==========================================

importlib.reload(database)

initialize_database = database.initialize_database
register_user = database.register_user
login_user = database.login_user
get_total_users = database.get_total_users
get_all_users = database.get_all_users
save_dataset = database.save_dataset
get_user_datasets = database.get_user_datasets
get_user_cleaning_history = database.get_user_cleaning_history
save_cleaning_history = database.save_cleaning_history

# The optimized database module uses make_admin/remove_admin and
# ensure_super_admin. These wrappers preserve the app's existing UI calls.
def promote_user_to_admin(email):
    return database.make_admin(email, performed_by=st.session_state.user[2])


def demote_admin_to_user(email):
    return database.remove_admin(email, performed_by=st.session_state.user[2])


initialize_database()


def get_super_admin_email():
    """Read the trusted Super Admin email from Streamlit secrets."""
    try:
        return str(st.secrets.get("SUPER_ADMIN_EMAIL", "")).strip().lower()
    except Exception:
        return ""


SUPER_ADMIN_EMAIL = get_super_admin_email()
if SUPER_ADMIN_EMAIL:
    database.ensure_super_admin(SUPER_ADMIN_EMAIL)


# ==========================================
# SESSION STATE
# ==========================================

defaults = {
    "logged_in": False,
    "user": None,
    "raw_df": None,
    "cleaned_df": None,
    "file_key": None,
    "dataset_id": None,
    "quick_clean_summary": None,
    "chat_messages": []
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ==========================================
# CLEANING SCORE
# ==========================================

def calculate_cleaning_score(df):
    if df.empty or df.size == 0:
        return 100

    missing = int(df.isnull().sum().sum())

    text_cols = df.select_dtypes(include=["object", "string"])

    spaces = int(
        text_cols.apply(
            lambda col: col.map(
                lambda x: isinstance(x, str) and x != x.strip()
            ).sum()
        ).sum()
    )

    return max(0, round((1 - (missing + spaces) / df.size) * 100))


# ==========================================
# PDF REPORT
# ==========================================

def create_pdf_report(original_rows, cleaned_rows, removed_rows, fixed_missing):
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)

    pdf.setFont("Helvetica-Bold", 21)
    pdf.drawString(50, 800, "DATA CLEANER AGENT")

    pdf.setFont("Helvetica-Bold", 15)
    pdf.drawString(50, 755, "Data Cleaning Summary Report")

    pdf.setFont("Helvetica", 12)
    pdf.drawString(50, 700, f"Original Rows: {original_rows}")
    pdf.drawString(50, 670, f"Cleaned Rows: {cleaned_rows}")
    pdf.drawString(50, 640, f"Rows Removed: {removed_rows}")
    pdf.drawString(50, 610, f"Missing Values Fixed: {fixed_missing}")

    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(50, 550, "Cleaning Status: Completed")

    pdf.save()
    buffer.seek(0)
    return buffer


# ==========================================
# CHAT ASSISTANT LOGIC
# ==========================================

def get_chat_answer(question):
    df = st.session_state.raw_df
    cleaned = st.session_state.cleaned_df
    q = question.lower().strip()

    if df is None:
        return "Please upload a dataset from Dashboard first."

    if any(x in q for x in ["hello", "hi", "hey", "namaste"]):
        return "Hello! 👋 Ask me anything about your uploaded dataset."

    if "help" in q or "what can you do" in q:
        return """
I can help you explore your dataset:

- Rows and columns
- Missing values
- Duplicate records
- Column names and data types
- Average, minimum, maximum and sum
- Unique values
- Before and after cleaning comparison
"""

    if any(x in q for x in ["row", "records", "entries"]):
        return f"Your dataset contains **{len(df):,} rows**."

    if "column" in q or "fields" in q:
        return (
            f"Your dataset contains **{len(df.columns)} columns**.\n\n"
            + ", ".join(map(str, df.columns))
        )

    if "missing" in q or "null" in q:
        original_missing = int(df.isnull().sum().sum())
        current_missing = (
            int(cleaned.isnull().sum().sum())
            if cleaned is not None else original_missing
        )
        return (
            f"Original missing values: **{original_missing}**\n\n"
            f"Current missing values: **{current_missing}**"
        )

    if "duplicate" in q:
        return f"Your dataset contains **{int(df.duplicated().sum())} duplicate rows**."

    if "shape" in q or "size" in q:
        return f"Your dataset has **{len(df)} rows** and **{len(df.columns)} columns**."

    if "dtype" in q or "data type" in q or "datatype" in q:
        return "\n".join(
            f"- **{col}:** {dtype}"
            for col, dtype in df.dtypes.items()
        )

    if "cleaning" in q or "after cleaning" in q:
        if cleaned is None:
            return "No cleaned dataset available yet."
        return (
            f"Original rows: **{len(df)}**\n\n"
            f"Cleaned rows: **{len(cleaned)}**\n\n"
            f"Rows removed: **{max(0, len(df)-len(cleaned))}**\n\n"
            f"Remaining missing values: **{int(cleaned.isnull().sum().sum())}**"
        )

    matched = None
    for col in df.columns:
        if str(col).lower() in q:
            matched = col
            break

    if matched is not None:
        series = df.loc[:, matched]
        if isinstance(series, pd.DataFrame):
            series = series.iloc[:, 0]

        if "unique" in q or "distinct" in q:
            return f"**{matched}** has **{series.nunique()} unique values**."

        if "missing" in q or "null" in q:
            return f"**{matched}** has **{int(series.isnull().sum())} missing values**."

        if pd.api.types.is_numeric_dtype(series):
            if "average" in q or "mean" in q:
                return f"Average of **{matched}** is **{series.mean():.2f}**."
            if "maximum" in q or "highest" in q or "max" in q:
                return f"Maximum value of **{matched}** is **{series.max()}**."
            if "minimum" in q or "lowest" in q or "min" in q:
                return f"Minimum value of **{matched}** is **{series.min()}**."
            if "sum" in q or "total" in q:
                return f"Total of **{matched}** is **{series.sum():.2f}**."

        if "top" in q or "frequent" in q:
            return series.value_counts().head(5).to_string()

        return (
            f"Column: **{matched}**\n\n"
            f"Data type: **{series.dtype}**\n\n"
            f"Unique values: **{series.nunique()}**\n\n"
            f"Missing values: **{int(series.isnull().sum())}**"
        )

    if "average" in q or "mean" in q:
        numeric = df.select_dtypes(include=np.number)
        if numeric.empty:
            return "No numeric columns found."
        return numeric.mean().round(2).to_string()

    return (
        "Sorry, I couldn't understand that question. "
        "Try asking about rows, columns, missing values, duplicates, "
        "or a specific column."
    )


# ==========================================
# LOGIN AND SIGNUP PAGE
# ==========================================

def authentication_page():

    st.markdown("""
    <div style="text-align:center;margin:8px 0 25px;">
        <span style="
            background:#e9edff;
            color:#405cce;
            padding:8px 16px;
            border-radius:30px;
            font-size:11px;
            font-weight:800;
            letter-spacing:1px;">
            ✨ SMART DATA WORKSPACE
        </span>
    </div>
    """, unsafe_allow_html=True)

    left, right = st.columns([1.08, .92], gap="large")

    with left:

        st.html("""
        <div class="login-shell">

            <div class="login-brand">

                <div class="login-logo">🧹</div>

                <div style="
                    color:#dce5ff;
                    font-size:11px;
                    font-weight:800;
                    letter-spacing:2px;
                    margin-bottom:12px;">
                    DATA CLEANER AGENT
                </div>

                <h1>
                    Clean Data.<br>
                    Clear Insights.
                </h1>

                <p>
                    Transform messy datasets into clean,
                    structured and analysis-ready data
                    with your smart data workspace.
                </p>

                <div class="login-feature">
                    <span>📂</span>
                    Upload CSV & Excel files
                </div>

                <div class="login-feature">
                    <span>⚡</span>
                    Smart data cleaning
                </div>

                <div class="login-feature">
                    <span>📊</span>
                    Quality reports and insights
                </div>

                <div class="login-feature">
                    <span>🤖</span>
                    Explore data with Chat Assistant
                </div>

            </div>

            <div class="login-bottom">
                <p style="font-size:12px;margin-top:30px;">
                    Your data. Your workspace. Your control.
                </p>
            </div>

        </div>
        """)

    with right:

        with st.container(border=True):

            st.markdown(
                '<div class="login-form-heading">Welcome back 👋</div>',
                unsafe_allow_html=True
            )

            st.markdown(
                '<div class="login-form-subtitle">'
                'Sign in or create your account to continue.'
                '</div>',
                unsafe_allow_html=True
            )

            choice = st.radio(
                "Choose account option",
                ["Login", "Sign Up"],
                horizontal=True,
                key="account_choice"
            )

            if choice == "Login":

                st.markdown("#### Sign in to your workspace")

                login_type = st.radio(
                    "Account type",
                    ["User Login", "Admin Login", "Super Admin Login"],
                    horizontal=True,
                    key="login_type"
                )

                email = st.text_input(
                    "Email Address",
                    placeholder="Enter your email",
                    key="login_email"
                )

                password = st.text_input(
                    "Password",
                    type="password",
                    placeholder="Enter your password",
                    key="login_password"
                )

                if st.button(
                    "Sign In →",
                    type="primary",
                    use_container_width=True
                ):

                    if not email.strip() or not password:
                        st.warning("Please enter email and password.")

                    else:

                        success, result = login_user(
                            email.strip().lower(),
                            password
                        )

                        if success:

                            if login_type == "Super Admin Login" and result[3] != "super_admin":
                                st.error("This account is not configured as Super Admin.")

                            elif login_type == "Admin Login" and result[3] not in ("admin", "super_admin"):
                                st.error("Admin account required. Ask the Super Admin to grant admin access.")

                            elif login_type == "User Login" and result[3] != "user":
                                st.error("Please select the correct account type.")

                            else:

                                st.session_state.logged_in = True
                                st.session_state.user = result
                                st.session_state.raw_df = None
                                st.session_state.cleaned_df = None
                                st.session_state.file_key = None
                                st.session_state.dataset_id = None
                                st.session_state.quick_clean_summary = None
                                st.session_state.chat_messages = []

                                st.rerun()

                        else:
                            st.error(result)

                st.markdown("""
                <div class="login-note">
                    🔐 Your account is protected with password verification.
                </div>
                """, unsafe_allow_html=True)

            else:

                st.markdown("#### Create your account")

                name = st.text_input(
                    "Full Name",
                    placeholder="Enter your full name",
                    key="signup_name"
                )

                email = st.text_input(
                    "Email Address",
                    placeholder="Enter your email",
                    key="signup_email"
                )

                password = st.text_input(
                    "Create Password",
                    type="password",
                    placeholder="Create a password",
                    key="signup_password"
                )

                if st.button(
                    "Create Account →",
                    type="primary",
                    use_container_width=True
                ):

                    if not name.strip() or not email.strip() or not password:
                        st.warning("Please fill all fields.")

                    elif len(password) < 8:
                        st.warning("Password must contain at least 8 characters.")

                    elif not re.match(
                        r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
                        email.strip()
                    ):
                        st.warning("Please enter a valid email address.")

                    else:

                        success, message = register_user(
                            name.strip(),
                            email.strip().lower(),
                            password
                        )

                        if success:
                            st.success(message)
                        else:
                            st.error(message)

                st.markdown("""
                <div class="login-note">
                    ✨ Create your account and start managing your data.
                </div>
                """, unsafe_allow_html=True)


# ==========================================
# LOGIN PROTECTION
# ==========================================

if not st.session_state.logged_in:
    authentication_page()
    st.stop()

user = st.session_state.user

# Refresh permissions from the database on every rerun.
current_role = database.get_user_role(user[2])
if current_role is None:
    st.session_state.logged_in = False
    st.session_state.user = None
    st.rerun()
if current_role != user[3]:
    user = (user[0], user[1], user[2], current_role)
    st.session_state.user = user


# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.markdown("""
<div style="padding:8px 4px 15px;">
    <div style="font-size:30px;">🧹</div>
    <div style="font-size:20px;font-weight:800;color:white;">
        Data Cleaner
    </div>
    <div style="font-size:10px;letter-spacing:1.5px;color:#b8c7df;">
        SMART DATA WORKSPACE
    </div>
</div>
""", unsafe_allow_html=True)

st.sidebar.divider()

st.sidebar.markdown(f"### 👋 {user[1]}")
st.sidebar.caption("Super Admin Account" if user[3] == "super_admin" else f"{user[3].title()} Account")

if st.sidebar.button("🚪 Logout", use_container_width=True):

    for key, value in defaults.items():
        st.session_state[key] = value.copy() if isinstance(value, (list, dict)) else value

    for key in (
        "login_email", "login_password", "signup_name", "signup_email",
        "signup_password", "account_choice", "login_type", "main_navigation",
        "promote_user_select", "demote_admin_select"
    ):
        st.session_state.pop(key, None)

    st.rerun()

st.sidebar.divider()

if user[3] in ("admin", "super_admin"):
    menu_options = [
        "Admin Dashboard",
        "User Management",
        "Dashboard",
        "Data Cleaning",
        "Quick Clean",
        "Reports",
        "Chat Assistant"
    ]
else:
    menu_options = [
        "Dashboard",
        "Data Cleaning",
        "Quick Clean",
        "Reports",
        "Chat Assistant"
    ]

menu = st.sidebar.radio(
    "WORKSPACE MENU",
    menu_options,
    key="main_navigation"
)

st.sidebar.divider()

st.sidebar.markdown("""
<div style="background:#304565;padding:14px;border-radius:12px;">
    <div style="font-weight:700;color:white;">💡 Quick Tip</div>
    <div style="font-size:12px;color:#d1dced;margin-top:5px;">
        Upload a dataset to unlock your cleaning workspace.
    </div>
</div>
""", unsafe_allow_html=True)


# ==========================================
# ADMIN DASHBOARD
# ==========================================

if menu == "Admin Dashboard":

    show_hero(
        "Admin Control Center",
        "Monitor registered users and platform activity.",
        "ADMIN WORKSPACE"
    )

    users = get_all_users()

    total_users = len(users)
    normal_users = sum(1 for x in users if x[3] == "user")
    admin_users = sum(1 for x in users if x[3] == "admin")

    c1, c2, c3 = st.columns(3)

    c1.metric("👥 Total Users", total_users)
    c2.metric("🙋 Normal Users", normal_users)
    c3.metric("🛡️ Admin Users", admin_users)

    st.divider()
    show_section("📊 Registered Users")

    if users:

        user_df = pd.DataFrame(
            users,
            columns=["User ID", "Name", "Email", "Role"]
        )

        st.dataframe(
            user_df,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No registered users found.")


# ==========================================
# USER MANAGEMENT
# ==========================================

elif menu == "User Management":

    show_hero(
        "User Management",
        "View and search registered platform users.",
        "ADMIN WORKSPACE"
    )

    users = get_all_users()

    # Only the configured Super Admin can change other users' roles.
    if user[3] == "super_admin":
        st.markdown("### 🛡️ Admin Access Management")
        st.caption("Only the Super Admin can grant or remove Admin access.")

        normal_user_options = [
            f"{row[1]} ({row[2]})" for row in users if row[3] == "user"
        ]
        admin_user_options = [
            f"{row[1]} ({row[2]})" for row in users if row[3] == "admin"
        ]

        manage_col1, manage_col2 = st.columns(2)

        with manage_col1:
            st.markdown("**Promote User to Admin**")
            if normal_user_options:
                selected_to_promote = st.selectbox(
                    "Select a normal user", normal_user_options, key="promote_user_select"
                )
                if st.button("Promote to Admin", type="primary", use_container_width=True):
                    selected_email = selected_to_promote.rsplit("(", 1)[-1].rstrip(")").strip().lower()
                    if promote_user_to_admin(selected_email):
                        st.success("User promoted to Admin successfully.")
                        st.rerun()
                    else:
                        st.error("Could not promote this user. Refresh and try again.")
            else:
                st.info("No normal users available to promote.")

        with manage_col2:
            st.markdown("**Remove Admin Access**")
            if admin_user_options:
                selected_to_demote = st.selectbox(
                    "Select an admin", admin_user_options, key="demote_admin_select"
                )
                if st.button("Remove Admin Access", use_container_width=True):
                    selected_email = selected_to_demote.rsplit("(", 1)[-1].rstrip(")").strip().lower()
                    if demote_admin_to_user(selected_email):
                        st.success("Admin access removed successfully.")
                        st.rerun()
                    else:
                        st.error("Could not remove admin access. Refresh and try again.")
            else:
                st.info("No additional Admin accounts available.")

        st.divider()
    elif user[3] == "admin":
        st.info("You have Admin access. Only the Super Admin can manage account roles.")
        st.divider()

    if users:

        user_df = pd.DataFrame(
            users,
            columns=["User ID", "Name", "Email", "Role"]
        )

        c1, c2 = st.columns(2)

        c1.metric("👥 Registered Users", len(user_df))
        c2.metric(
            "🛡️ Admin Accounts",
            int((user_df["Role"] == "admin").sum())
        )

        st.divider()

        st.dataframe(
            user_df,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        search = st.text_input(
            "🔍 Search by email",
            placeholder="Enter email address..."
        )

        if search:

            filtered = user_df[
                user_df["Email"].str.contains(
                    search,
                    case=False,
                    na=False
                )
            ]

            st.dataframe(
                filtered,
                use_container_width=True,
                hide_index=True
            )

            if filtered.empty:
                st.warning("No matching user found.")

    else:
        st.info("No users available.")


# ==========================================
# DASHBOARD
# ==========================================

elif menu == "Dashboard":

    show_hero(
        f"Welcome back, {user[1]}! 👋",
        "Your data workspace is ready. Upload a dataset and start improving its quality.",
        "YOUR DATA WORKSPACE"
    )

    show_section(
        "📂 Upload Your Dataset",
        "Choose a CSV or Excel file to get started."
    )

    uploaded_file = st.file_uploader(
        "Drag and drop your dataset here",
        type=["csv", "xlsx"]
    )

    if uploaded_file is not None:

        try:

            file_bytes = uploaded_file.getvalue()

            file_key = (
                uploaded_file.name,
                hashlib.sha256(file_bytes).hexdigest()
            )

            if st.session_state.file_key != file_key:

                if uploaded_file.name.lower().endswith(".csv"):
                    df = pd.read_csv(BytesIO(file_bytes))
                else:
                    df = pd.read_excel(BytesIO(file_bytes))

                st.session_state.raw_df = df.copy()
                st.session_state.cleaned_df = df.copy()
                st.session_state.file_key = file_key

                dataset_id = save_dataset(
                    user[0],
                    uploaded_file.name
                )

                st.session_state.dataset_id = dataset_id
                st.session_state.quick_clean_summary = None
                st.session_state.chat_messages = []

                st.success("Dataset uploaded successfully!")

            df = st.session_state.raw_df

            c1, c2, c3, c4 = st.columns(4)

            c1.metric("📄 Total Rows", f"{len(df):,}")
            c2.metric("📚 Columns", len(df.columns))
            c3.metric("⚠️ Missing Values", int(df.isnull().sum().sum()))
            c4.metric("🔁 Duplicates", int(df.duplicated().sum()))

            st.divider()

            tab1, tab2 = st.tabs([
                "👀 Dataset Preview",
                "📋 Column Information"
            ])

            with tab1:

                st.dataframe(
                    df.head(100),
                    use_container_width=True
                )

            with tab2:

                info = pd.DataFrame({
                    "Column Name": df.columns,
                    "Data Type": df.dtypes.astype(str).values,
                    "Missing Values": df.isnull().sum().values
                })

                st.dataframe(
                    info,
                    use_container_width=True,
                    hide_index=True
                )

        except Exception as e:
            st.error(f"Error reading file: {e}")

    else:
        st.info("Upload a CSV or Excel file to see your dataset overview.")

    st.divider()

    show_section("📁 My Uploaded Files")

    my_datasets = get_user_datasets(user[0])

    if my_datasets:

        datasets_df = pd.DataFrame(
            my_datasets,
            columns=["Dataset ID", "File Name", "Upload Date"]
        )

        st.dataframe(
            datasets_df,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No uploaded files found.")

    st.divider()

    show_section("🧹 My Cleaning History")

    history = get_user_cleaning_history(user[0])

    if history:

        history_df = pd.DataFrame(
            history,
            columns=[
                "History ID",
                "Dataset ID",
                "Cleaning Score",
                "Rows Removed",
                "Cleaning Date"
            ]
        )

        st.dataframe(
            history_df,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No cleaning history available.")


# ==========================================
# DATA CLEANING
# ==========================================

elif menu == "Data Cleaning":

    show_hero(
        "Data Cleaning Studio",
        "Select cleaning operations and prepare your dataset for analysis.",
        "CLEANING WORKSPACE"
    )

    if st.session_state.raw_df is not None:

        df = st.session_state.raw_df.copy()

        with st.container(border=True):

            show_section("⚙️ Basic Cleaning")

            c1, c2 = st.columns(2)

            with c1:
                remove_duplicates = st.checkbox("🔁 Remove Duplicate Rows")
                remove_empty = st.checkbox("🗑️ Remove Empty Columns")
                remove_empty_rows = st.checkbox("📭 Remove Empty Rows")

            with c2:
                clean_names = st.checkbox("✏️ Clean Column Names")
                remove_extra_spaces = st.checkbox("🧽 Remove Extra Spaces")

            st.divider()

            text_cols = df.select_dtypes(
                include=["object", "string"]
            ).columns.tolist()

            show_section("✨ Advanced Cleaning")

            date_columns = st.multiselect(
                "📅 Select Date Columns",
                text_cols
            )

            standardize_columns = st.multiselect(
                "🔤 Select Text Columns to Standardize",
                text_cols
            )

            missing_option = st.selectbox(
                "Handle Missing Values",
                [
                    "Do Nothing",
                    "Drop Rows with Missing Values",
                    "Fill with Mean and Mode",
                    "Fill with 0 and Unknown"
                ]
            )

            if st.button(
                "🚀 Apply Cleaning",
                type="primary",
                use_container_width=True
            ):

                cleaned = df.copy()

                if remove_empty_rows:
                    cleaned = cleaned.dropna(how="all")

                if remove_extra_spaces:

                    for col in cleaned.select_dtypes(
                        include=["object", "string"]
                    ).columns:

                        cleaned[col] = cleaned[col].map(
                            lambda x: x.strip() if isinstance(x, str) else x
                        )

                # Keep selected columns connected to their original names even
                # when column names are cleaned before date/text operations.
                selected_date_names = list(date_columns)
                selected_text_names = list(standardize_columns)

                if clean_names:
                    cleaned.columns = (
                        cleaned.columns.astype(str)
                        .str.strip()
                        .str.replace(r"\s+", "_", regex=True)
                    )

                if remove_empty:
                    cleaned = cleaned.dropna(axis=1, how="all")

                if remove_duplicates:
                    cleaned = cleaned.drop_duplicates()

                def cleaned_column_name(name):
                    return re.sub(r"\s+", "_", str(name).strip()) if clean_names else name

                for original_col in selected_date_names:
                    col = cleaned_column_name(original_col)
                    if col in cleaned.columns:
                        cleaned[col] = pd.to_datetime(
                            cleaned[col], format="mixed", errors="coerce", dayfirst=True
                        )

                for original_col in selected_text_names:
                    col = cleaned_column_name(original_col)
                    if col in cleaned.columns:
                        cleaned[col] = cleaned[col].map(
                            lambda x: x.title() if isinstance(x, str) else x
                        )

                if missing_option == "Drop Rows with Missing Values":

                    cleaned = cleaned.dropna()

                elif missing_option == "Fill with Mean and Mode":

                    for col in cleaned.columns:

                        if pd.api.types.is_numeric_dtype(cleaned[col]):

                            mean_value = cleaned[col].mean()

                            if pd.notna(mean_value):
                                cleaned[col] = cleaned[col].fillna(mean_value)

                        else:

                            mode_value = cleaned[col].mode()

                            if not mode_value.empty:
                                cleaned[col] = cleaned[col].fillna(mode_value[0])

                elif missing_option == "Fill with 0 and Unknown":

                    for col in cleaned.columns:

                        if pd.api.types.is_numeric_dtype(cleaned[col]):
                            cleaned[col] = cleaned[col].fillna(0)
                        else:
                            cleaned[col] = cleaned[col].fillna("Unknown")

                st.session_state.cleaned_df = cleaned

                score = calculate_cleaning_score(cleaned)

                dataset_id = st.session_state.dataset_id

                if dataset_id is not None:

                    save_cleaning_history(
                        user[0],
                        dataset_id,
                        score,
                        max(0, len(df) - len(cleaned))
                    )

                st.success("Cleaning completed successfully!")

        cleaned = st.session_state.cleaned_df

        if cleaned is not None:

            st.divider()

            show_section("📊 Cleaning Results")

            c1, c2, c3 = st.columns(3)

            c1.metric("Original Rows", len(df))
            c2.metric("Cleaned Rows", len(cleaned))
            c3.metric(
                "Missing Values",
                int(cleaned.isnull().sum().sum())
            )

            score = calculate_cleaning_score(cleaned)

            st.progress(score / 100)
            st.caption(f"Data Quality Score: {score}/100")

            st.dataframe(
                cleaned.head(100),
                use_container_width=True
            )

            st.download_button(
                "⬇️ Download Cleaned Dataset",
                cleaned.to_csv(index=False).encode("utf-8"),
                "cleaned_dataset.csv",
                "text/csv",
                use_container_width=True
            )

    else:
        st.warning("Please upload a dataset from Dashboard first.")


# ==========================================
# QUICK CLEAN
# ==========================================

elif menu == "Quick Clean":

    show_hero(
        "Quick Clean",
        "Improve your dataset quality automatically with one click.",
        "AUTOMATED CLEANING"
    )

    if st.session_state.raw_df is not None:

        original = st.session_state.raw_df.copy()

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Original Rows", len(original))
        c2.metric("Columns", len(original.columns))
        c3.metric("Missing Values", int(original.isnull().sum().sum()))
        c4.metric("Duplicates", int(original.duplicated().sum()))

        st.divider()

        with st.container(border=True):

            st.markdown("### ✨ One-click Data Cleaning")

            st.write("Quick Clean automatically performs:")

            st.markdown("""
            - Removes completely empty rows and columns
            - Removes duplicate records
            - Removes extra spaces
            - Standardizes column names
            """)

            if st.button(
                "⚡ Start Quick Cleaning",
                type="primary",
                use_container_width=True
            ):

                cleaned = original.copy()

                original_rows = len(cleaned)
                original_columns = len(cleaned.columns)
                original_missing = int(cleaned.isnull().sum().sum())
                original_duplicates = int(cleaned.duplicated().sum())

                cleaned = cleaned.dropna(how="all")
                cleaned = cleaned.dropna(axis=1, how="all")
                cleaned = cleaned.drop_duplicates()

                for col in cleaned.select_dtypes(
                    include=["object", "string"]
                ).columns:

                    cleaned[col] = cleaned[col].map(
                        lambda x: x.strip() if isinstance(x, str) else x
                    )

                cleaned.columns = (
                    cleaned.columns.astype(str)
                    .str.strip()
                    .str.lower()
                    .str.replace(r"\s+", "_", regex=True)
                )

                st.session_state.cleaned_df = cleaned

                rows_removed = max(0, original_rows - len(cleaned))
                columns_removed = max(
                    0,
                    original_columns - len(cleaned.columns)
                )

                missing_after = int(cleaned.isnull().sum().sum())

                score = calculate_cleaning_score(cleaned)

                if st.session_state.dataset_id is not None:

                    save_cleaning_history(
                        user[0],
                        st.session_state.dataset_id,
                        score,
                        rows_removed
                    )

                st.session_state.quick_clean_summary = {
                    "original_rows": original_rows,
                    "cleaned_rows": len(cleaned),
                    "rows_removed": rows_removed,
                    "columns_removed": columns_removed,
                    "duplicates_removed": original_duplicates,
                    "missing_values_reduced": max(
                        0,
                        original_missing - missing_after
                    ),
                    "cleaning_score": score
                }

                st.success("Quick Cleaning Completed!")

        summary = st.session_state.quick_clean_summary
        cleaned = st.session_state.cleaned_df

        if summary is not None and cleaned is not None:

            st.divider()

            show_section("📊 Cleaning Summary")

            c1, c2, c3, c4 = st.columns(4)

            c1.metric("Rows Removed", summary["rows_removed"])
            c2.metric("Columns Removed", summary["columns_removed"])
            c3.metric("Duplicates Removed", summary["duplicates_removed"])
            c4.metric(
                "Quality Score",
                f'{summary["cleaning_score"]}/100'
            )

            st.metric(
                "Missing Values Reduced",
                summary["missing_values_reduced"]
            )

            st.progress(summary["cleaning_score"] / 100)

            st.divider()

            st.dataframe(
                cleaned.head(100),
                use_container_width=True
            )

            st.download_button(
                "⬇️ Download Quick Cleaned CSV",
                cleaned.to_csv(index=False).encode("utf-8"),
                "quick_cleaned_dataset.csv",
                "text/csv",
                use_container_width=True
            )

    else:
        st.warning("Please upload a dataset from Dashboard first.")


# ==========================================
# REPORTS
# ==========================================

elif menu == "Reports":

    show_hero(
        "Cleaning Reports",
        "Understand your dataset quality and cleaning performance.",
        "DATA QUALITY REPORTS"
    )

    if st.session_state.raw_df is not None:

        original = st.session_state.raw_df
        cleaned = st.session_state.cleaned_df

        if cleaned is None:
            cleaned = original.copy()

        original_rows = len(original)
        cleaned_rows = len(cleaned)

        removed_rows = max(0, original_rows - cleaned_rows)

        original_missing = int(original.isnull().sum().sum())
        cleaned_missing = int(cleaned.isnull().sum().sum())

        fixed_missing = max(0, original_missing - cleaned_missing)

        score = calculate_cleaning_score(cleaned)

        # DATA QUALITY SCORE
        show_section("🎯 Data Quality Score")

        c1, c2 = st.columns([1, 2])

        c1.metric("Cleaning Score", f"{score}/100")

        with c2:

            st.progress(score / 100)

            if score >= 90:
                st.success("Excellent Data Quality!")
            elif score >= 70:
                st.info("Good Data Quality!")
            else:
                st.warning("Data Needs More Cleaning!")

        st.divider()

        # CLEANING SUMMARY
        show_section("📈 Cleaning Summary")

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Original Rows", original_rows)
        c2.metric("Cleaned Rows", cleaned_rows)
        c3.metric("Rows Removed", removed_rows)
        c4.metric("Missing Values Fixed", fixed_missing)

        st.divider()

        # ==================================
        # IMPROVED CHARTS
        # ==================================

        show_section(
            "📊 Before & After Comparison",
            "Visual comparison of your dataset before and after cleaning."
        )

        tab1, tab2 = st.tabs([
            "📊 Rows Comparison",
            "📉 Missing Values"
        ])

        # ----------------------------------
        # CHART 1 - ROWS COMPARISON
        # ----------------------------------

        with tab1:

            st.markdown("#### Dataset Size Comparison")

            rows_data = pd.DataFrame({
                "Cleaning Stage": [
                    "Before Cleaning",
                    "After Cleaning"
                ],
                "Rows": [
                    original_rows,
                    cleaned_rows
                ],
                "Stage": [
                    "Before Cleaning",
                    "After Cleaning"
                ]
            })

            rows_chart = alt.Chart(rows_data).mark_bar(
                cornerRadiusEnd=9,
                height=42
            ).encode(
                y=alt.Y(
                    "Cleaning Stage:N",
                    sort=["Before Cleaning", "After Cleaning"],
                    title=None,
                    axis=alt.Axis(
                        labelFontSize=13,
                        labelColor="#34415c",
                        domain=False,
                        ticks=False
                    )
                ),
                x=alt.X(
                    "Rows:Q",
                    title="Number of Rows",
                    scale=alt.Scale(
                        domain=[
                            0,
                            max(original_rows, cleaned_rows, 1) * 1.2
                        ]
                    ),
                    axis=alt.Axis(
                        labelColor="#77839a",
                        gridColor="#edf0f6"
                    )
                ),
                color=alt.Color(
                    "Stage:N",
                    scale=alt.Scale(
                        domain=[
                            "Before Cleaning",
                            "After Cleaning"
                        ],
                        range=["#8795b5", "#5269e8"]
                    ),
                    legend=None
                ),
                tooltip=[
                    alt.Tooltip(
                        "Cleaning Stage:N",
                        title="Cleaning Stage"
                    ),
                    alt.Tooltip(
                        "Rows:Q",
                        title="Total Rows",
                        format=","
                    )
                ]
            ).properties(
                height=190
            ).configure_view(
                strokeWidth=0
            ).configure_axis(
                titleFontSize=12,
                labelFontSize=11,
                titleColor="#526078"
            )

            st.altair_chart(
                rows_chart,
                use_container_width=True
            )

            st.caption(
                "Compare the total number of records before and after cleaning."
            )

            m1, m2 = st.columns(2)

            m1.metric(
                "Rows Before",
                f"{original_rows:,}"
            )

            m2.metric(
                "Rows After",
                f"{cleaned_rows:,}",
                delta=f"-{removed_rows:,}" if removed_rows else "No rows removed",
                delta_color="inverse"
            )

            if original_rows > 0:
                reduction = (removed_rows / original_rows) * 100
                st.info(
                    f"📌 {reduction:.2f}% of the original rows were removed during cleaning."
                )

        # ----------------------------------
        # CHART 2 - MISSING VALUES
        # ----------------------------------

        with tab2:

            st.markdown("#### Missing Values Comparison")

            missing_data = pd.DataFrame({
                "Cleaning Stage": [
                    "Before Cleaning",
                    "After Cleaning"
                ],
                "Missing Values": [
                    original_missing,
                    cleaned_missing
                ],
                "Stage": [
                    "Before Cleaning",
                    "After Cleaning"
                ]
            })

            missing_chart = alt.Chart(missing_data).mark_bar(
                cornerRadiusEnd=9,
                height=42
            ).encode(
                y=alt.Y(
                    "Cleaning Stage:N",
                    sort=["Before Cleaning", "After Cleaning"],
                    title=None,
                    axis=alt.Axis(
                        labelFontSize=13,
                        labelColor="#34415c",
                        domain=False,
                        ticks=False
                    )
                ),
                x=alt.X(
                    "Missing Values:Q",
                    title="Number of Missing Values",
                    scale=alt.Scale(
                        domain=[
                            0,
                            max(original_missing, cleaned_missing, 1) * 1.2
                        ]
                    ),
                    axis=alt.Axis(
                        labelColor="#77839a",
                        gridColor="#edf0f6"
                    )
                ),
                color=alt.Color(
                    "Stage:N",
                    scale=alt.Scale(
                        domain=[
                            "Before Cleaning",
                            "After Cleaning"
                        ],
                        range=["#f0a45b", "#36a68a"]
                    ),
                    legend=None
                ),
                tooltip=[
                    alt.Tooltip(
                        "Cleaning Stage:N",
                        title="Cleaning Stage"
                    ),
                    alt.Tooltip(
                        "Missing Values:Q",
                        title="Missing Values",
                        format=","
                    )
                ]
            ).properties(
                height=190
            ).configure_view(
                strokeWidth=0
            ).configure_axis(
                titleFontSize=12,
                labelFontSize=11,
                titleColor="#526078"
            )

            st.altair_chart(
                missing_chart,
                use_container_width=True
            )

            st.caption(
                "Compare missing values before and after cleaning."
            )

            m1, m2 = st.columns(2)

            m1.metric(
                "Missing Before",
                f"{original_missing:,}"
            )

            m2.metric(
                "Missing After",
                f"{cleaned_missing:,}",
                delta=f"-{fixed_missing:,}" if fixed_missing else "No values fixed",
                delta_color="inverse"
            )

            if original_missing > 0:
                missing_reduction = (
                    fixed_missing / original_missing
                ) * 100

                st.info(
                    f"📌 {missing_reduction:.2f}% of the original missing values were reduced."
                )

        st.divider()

        # DUPLICATE COLUMN DETECTION
        show_section("🔎 Duplicate Column Detection")

        duplicate_columns = []
        # Hash each column once, then verify equality inside matching groups.
        # Verification avoids treating a hash collision as a duplicate.
        column_groups = {}
        for position in range(original.shape[1]):
            series = original.iloc[:, position]
            try:
                fingerprint = int(pd.util.hash_pandas_object(series, index=False).sum())
            except Exception:
                fingerprint = hash(tuple(map(repr, series.tolist())))
            column_groups.setdefault(fingerprint, []).append(position)

        for positions in column_groups.values():
            if len(positions) > 1:
                for offset, i in enumerate(positions):
                    for j in positions[offset + 1:]:
                        if original.iloc[:, i].equals(original.iloc[:, j]):
                            duplicate_columns.append((original.columns[i], original.columns[j]))

        if duplicate_columns:

            st.warning("Duplicate columns found!")

            for col1, col2 in duplicate_columns:
                st.write(f"**{col1}** and **{col2}** are identical.")

        else:
            st.success("No duplicate columns found!")

        st.divider()

        # SMART DATA QUALITY CHECKER
        show_section("🔍 Smart Data Quality Checker")

        text_columns = cleaned.select_dtypes(
            include=["object", "string"]
        )

        blank_values = int(
            text_columns.apply(
                lambda col: col.astype("string").str.strip().eq("").sum()
            ).sum()
        )

        extra_spaces = int(
            text_columns.apply(
                lambda col: (
                    col.astype("string").notna() &
                    col.astype("string").ne(
                        col.astype("string").str.strip()
                    )
                ).sum()
            ).sum()
        )

        c1, c2 = st.columns(2)

        c1.metric("Blank Values", blank_values)
        c2.metric("Extra Spaces", extra_spaces)

        st.info(
            "These checks are performed on your current cleaned dataset."
        )

        st.divider()

        # PDF REPORT
        show_section("📄 Download PDF Report")

        pdf_file = create_pdf_report(
            original_rows,
            cleaned_rows,
            removed_rows,
            fixed_missing
        )

        st.download_button(
            "⬇️ Download PDF Report",
            data=pdf_file,
            file_name="Data_Cleaning_Report.pdf",
            mime="application/pdf",
            use_container_width=True
        )

    else:
        st.warning("Please upload a dataset from Dashboard first.")


# ==========================================
# CHAT ASSISTANT
# ==========================================

elif menu == "Chat Assistant":

    show_hero(
        "Your Data Assistant 🤖",
        "Ask questions and explore your dataset through conversation.",
        "CHAT ASSISTANT"
    )

    if st.session_state.raw_df is None:

        st.warning("Please upload a dataset from Dashboard first.")

    else:

        df = st.session_state.raw_df

        c1, c2 = st.columns(2)

        c1.metric("📄 Connected Rows", f"{len(df):,}")
        c2.metric("📚 Connected Columns", len(df.columns))

        st.divider()

        show_section(
            "💬 Ask Your Data",
            "Choose a suggested question or type your own question."
        )

        questions = [
            "How many rows are there?",
            "How many missing values are present?",
            "How many duplicate rows are there?",
            "Show me all column names",
            "What are the data types?"
        ]

        st.markdown("**Suggested Questions**")

        for i in range(0, len(questions), 2):

            cols = st.columns(2)

            for j, col in enumerate(cols):

                index = i + j

                if index < len(questions):

                    question = questions[index]

                    if col.button(
                        question,
                        key=f"suggested_{index}",
                        use_container_width=True
                    ):

                        answer = get_chat_answer(question)

                        st.session_state.chat_messages.append({
                            "role": "user",
                            "content": question
                        })

                        st.session_state.chat_messages.append({
                            "role": "assistant",
                            "content": answer
                        })

                        st.rerun()

        st.divider()

        for message in st.session_state.chat_messages:

            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        question = st.chat_input(
            "Ask something about your dataset..."
        )

        if question:

            st.session_state.chat_messages.append({
                "role": "user",
                "content": question
            })

            answer = get_chat_answer(question)

            st.session_state.chat_messages.append({
                "role": "assistant",
                "content": answer
            })

            st.rerun()

        if st.session_state.chat_messages:

            if st.button(
                "🗑️ Clear Chat",
                use_container_width=True
            ):

                st.session_state.chat_messages = []
                st.rerun()
