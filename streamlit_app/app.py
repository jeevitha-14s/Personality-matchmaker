# app.py - Complete Streamlit frontend for Personality Matchmaker
import streamlit as st
import mysql.connector
from mysql.connector import Error
import bcrypt
from datetime import date
import time

# ---------------------------- DATABASE CONFIG ----------------------------
DB_CONFIG = {
    'user': 'matchmaker_user',
    'password': 'Mm!2025_demo',   # use the password you created above
    'host': '127.0.0.1',
    'database': 'matchmaker',
    'raise_on_warnings': True,
    'autocommit': True
}


# ---------------------------- DB HELPERS ----------------------------
def get_conn():
    return mysql.connector.connect(**DB_CONFIG)

def fetchall(query, params=None):
    conn = get_conn()
    cur = conn.cursor(dictionary=True)
    cur.execute(query, params or ())
    data = cur.fetchall()
    cur.close(); conn.close()
    return data

def fetchone(query, params=None):
    conn = get_conn()
    cur = conn.cursor(dictionary=True)
    cur.execute(query, params or ())
    data = cur.fetchone()
    cur.close(); conn.close()
    return data

def execute(query, params=None):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(query, params or ())
    conn.commit()
    last = cur.lastrowid
    cur.close(); conn.close()
    return last

def callproc(name, params):
    conn = get_conn()
    cur = conn.cursor(dictionary=True)
    cur.callproc(name, params)
    data = []
    for res in cur.stored_results():
        data = res.fetchall()
    cur.close(); conn.close()
    return data

def try_rerun():
    """Call if available (some Streamlit installs lack it)."""
    rerun = getattr(st, "experimental_rerun", None)
    if callable(rerun):
        try:
            rerun()
        except Exception:
            # If rerun exists but fails for any reason, ignore and continue.
            pass


# ---------------------------- PASSWORD HELPERS ----------------------------
# NOTE: This stores and compares passwords in plaintext. Only use for local demo/testing.
def hash_password(password):
    # keep same function name so register/create flows continue to work
    # but return the plaintext password (no hashing)
    return password

def check_password(password, stored):
    # simple direct comparison
    try:
        return password == stored
    except Exception:
        return False


# ---------------------------- STREAMLIT SETUP ----------------------------
st.set_page_config(page_title="Personality Matchmaker", layout="wide")
st.title("💞 Personality Matchmaker")
st.write("A database-driven personality-based matchmaker built using MySQL + Streamlit.")

if "user" not in st.session_state:
    st.session_state["user"] = None

# ---------------------------- REGISTER (no demo generator) ----------------------------
def register():
    st.subheader("Register New User")
    with st.form("register_form"):
        name = st.text_input("Full Name")
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        gender = st.selectbox("Gender", ["male", "female", "prefer_not_say"])
        birth = st.date_input("Birthdate", value=date(2000, 1, 1))
        campus = st.text_input("Campus", "PESU")
        submitted = st.form_submit_button("Register")
        if submitted:
            if not name or not email or not password:
                st.error("Please provide name, email and password.")
            else:
                existing = fetchone("SELECT UserID FROM `User` WHERE Email=%s", (email,))
                if existing:
                    st.warning("This email is already registered. Try a different email or login.")
                else:
                    hashed = hash_password(password)
                    try:
                        uid = execute("""
                            INSERT INTO `User` (FullName, Email, PasswordHash, Gender, BirthDate, Campus)
                            VALUES (%s,%s,%s,%s,%s,%s)
                        """, (name, email, hashed, gender, birth, campus))
                        # create a default preference row if your app depends on it (optional)
                        try:
                            execute("INSERT INTO Preference (UserID, PreferredGender, PreferredAgeMin, PreferredAgeMax, CampusPreference) VALUES (%s,%s,%s,%s,%s)",
                                    (uid, 'any', 18, 80, 'any'))
                        except Exception:
                            # preference table might not be required for registration; ignore if fails
                            pass
                        st.success("✅ Registered successfully. You can now log in.")
                    except Error as e:
                        st.error(f"DB Error: {e.msg}")

# ---------------------------- LOGIN / LOGOUT ----------------------------
def login():
    st.subheader("Login")
    with st.form("login_form"):
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Login")
        if submitted:
            user = fetchall("SELECT * FROM `User` WHERE Email=%s", (email,))
            if user and check_password(password, user[0]["PasswordHash"]):
                st.session_state["user"] = user[0]
                st.success(f"Welcome, {user[0]['FullName']}")
            else:
                st.error("Invalid credentials")

def logout():
    st.session_state["user"] = None
    st.success("Logged out successfully")

# ---------------------------- QUESTIONNAIRE ----------------------------
def questionnaire():
    if not st.session_state["user"]:
        st.warning("Please login first.")
        return
    st.subheader("📝 Personality Questionnaire")
    questions = fetchall("SELECT * FROM Question ORDER BY QuestionID")
    if not questions:
        st.info("No questions found in DB.")
        return
    with st.form("qform"):
        answers = {}
        for q in questions:
            answers[q["QuestionID"]] = st.slider(q["Text"], 1, 5, 3, key=f"q{q['QuestionID']}")
        submitted = st.form_submit_button("Submit responses")
        if submitted:
            uid = st.session_state["user"]["UserID"]
            execute("DELETE FROM Response WHERE UserID=%s", (uid,))
            for qid, val in answers.items():
                try:
                    execute("INSERT INTO Response (UserID, QuestionID, Value) VALUES (%s,%s,%s)", (uid, qid, val))
                except Error as e:
                    st.error(f"Could not insert response: {e.msg}")
            st.success("Responses saved ✅ — Trigger should update trait scores.")

# ---------------------------- MATCH FINDER ----------------------------
def find_matches():
    if not st.session_state["user"]:
        st.warning("Please login first.")
        return

    st.subheader("💘 Find Top Matches")
    n = st.slider("Number of matches", 1, 20, 5)
    uid = st.session_state["user"]["UserID"]

    try:
        results = callproc("proc_get_top_matches", [uid, n])
        if not results:
            st.info("No matches found.")
            return

        for r in results:
            st.markdown(f"**{r['FullName']}** — Similarity: {r.get('TraitSimilarity',0)}% ")
            cols = st.columns([3,1])
            with cols[1]:
                # View
                if st.button(f"View {r['UserID']}", key=f"view_{r['UserID']}"):
                    comp_row = fetchone("SELECT fn_compatibility(%s,%s) AS comp", (uid, r['UserID']))
                    comp = comp_row['comp'] if comp_row else None
                    try:
                        execute(
                            "INSERT INTO MatchHistory (User1ID, User2ID, ViewedBy, CompatibilityScore) VALUES (%s,%s,%s,%s)",
                            (min(uid, r['UserID']), max(uid, r['UserID']), uid, comp or 0)
                        )
                        st.success("Saved view to MatchHistory ✅")
                    except Error as e:
                        st.error(f"DB Error: {e.msg}")

                # Block
                if st.button(f"Block {r['UserID']}", key=f"block_{r['UserID']}"):
                    try:
                        execute("INSERT INTO Blocklist (UserID, BlockedUserID) VALUES (%s,%s)", (uid, r['UserID']))
                        st.success("User blocked 🚫")
                    except Error as e:
                        st.error(f"DB Error: {e.msg}")

    except Error as e:
        st.error(f"⚠️ Database error while fetching matches: {e.msg}")
    except Exception as e:
        st.error(f"Unexpected error: {str(e)}")

# ---------------------------- ADMIN PANEL ----------------------------
def admin_panel():
    user = st.session_state.get("user")
    if not user or user.get("Role") != "admin":
        st.warning("Admin access only.")
        return
    st.subheader("🛠️ Admin Dashboard")
    st.write("### All Users")
    users = fetchall("SELECT UserID, FullName, Email, Role, IsActive FROM `User` ORDER BY UserID")
    st.dataframe(users)

    st.write("### JOIN Query: Users with Trait Scores")
    join = fetchall("""
        SELECT u.FullName, t.TraitName, ut.Score
        FROM UserTrait ut
        JOIN `User` u ON ut.UserID=u.UserID
        JOIN Trait t ON ut.TraitID=t.TraitID
        ORDER BY u.UserID, t.TraitID
        LIMIT 200
    """)
    st.table(join)

    st.write("### AGGREGATE Query: Average Trait Scores")
    agg = fetchall("SELECT t.TraitName, ROUND(AVG(ut.Score),2) AS AvgScore FROM UserTrait ut JOIN Trait t ON ut.TraitID=t.TraitID GROUP BY t.TraitName")
    st.table(agg)

    st.write("### NESTED Query: Users with matches > 80%")
    nested = fetchall("SELECT FullName FROM `User` WHERE UserID IN (SELECT User2ID FROM MatchHistory WHERE CompatibilityScore > 80)")
    st.table(nested)

    st.markdown("---")
    st.write("### Triggers (showing metadata)")
    try:
        triggers = fetchall("SHOW TRIGGERS")
        st.dataframe(triggers)
    except Exception:
        st.info("Unable to fetch triggers (permission or server).")

# ---------------------------- USERS CRUD (Manage Data) ----------------------------
def refresh_users_table():
    # returns a neat sequential index (SeqID) + actual UserID
    return fetchall("""
        SELECT
            ROW_NUMBER() OVER (ORDER BY UserID) AS SeqID,
            UserID, FullName, Email, Role, IsActive
        FROM `User`
        ORDER BY UserID
    """)


def manage_users_ui():
    st.header("Manage Users (CRUD)")
    st.write("Create / read / update / delete users and immediately see results.")

    # CREATE user quick form
    st.subheader("Create user")
    with st.form("create_user_form"):
        c_name = st.text_input("Full name", key="cname")
        c_email = st.text_input("Email", key="cemail")
        c_password = st.text_input("Password", type="password", key="cpass")
        c_role = st.selectbox("Role", ["user", "admin"], index=0, key="crole")
        submit_create = st.form_submit_button("Create User")
        if submit_create:
            if not c_name or not c_email or not c_password:
                st.error("Name, email and password are required.")
            else:
                if fetchone("SELECT 1 FROM `User` WHERE Email=%s", (c_email,)):
                    st.warning("Email already exists. Use a different email.")
                else:
                    hashed = hash_password(c_password)
                    execute("INSERT INTO `User` (FullName, Email, PasswordHash, Role) VALUES (%s,%s,%s,%s)",
                            (c_name, c_email, hashed, c_role))
                    st.success("User created.")
                    try_rerun()


    st.markdown("---")
    st.subheader("All users")
    users = refresh_users_table()
    st.dataframe(users)

    st.markdown("---")
    st.subheader("Update / Delete user")
    user_ids = [u['UserID'] for u in users]
    if not user_ids:
        st.info("No users to update/delete.")
        return

    selected = st.selectbox("Choose user by ID", user_ids)
    if selected:
        u = fetchone("SELECT UserID, FullName, Email, Role, IsActive FROM `User` WHERE UserID=%s", (selected,))
        if u:
            with st.form("update_user_form"):
                new_name = st.text_input("Full name", value=u['FullName'])
                new_role = st.selectbox("Role", ["user", "admin"], index=0 if u['Role']=='user' else 1)
                new_active = st.checkbox("IsActive", value=bool(u['IsActive']))
                upd = st.form_submit_button("Update user")
                if upd:
                    execute("UPDATE `User` SET FullName=%s, Role=%s, IsActive=%s WHERE UserID=%s",
                            (new_name, new_role, int(new_active), selected))
                    st.success("User updated.")
                    try_rerun()


            if st.button("Delete user"):
                try:
                    execute("DELETE FROM `User` WHERE UserID=%s", (selected,))
                    st.success("User deleted.")
                    try_rerun()

                except Exception as e:
                    st.error("Unable to delete user (foreign key constraints). See terminal for details.")
                    st.write(e)

def manage_data_page():
    st.sidebar.markdown("### Manage Data")
    # Only the Users tab is provided now
    manage_users_ui()

# ---------------------------- MAIN MENU ----------------------------
menu = ["Home","Register","Login","Questionnaire","Find Matches","Admin","Manage Data (CRUD)","Logout"]
choice = st.sidebar.selectbox("Navigation", menu)

if choice == "Home":
    st.info("Use the sidebar to Register, Login, and interact with the Matchmaker system.")

elif choice == "Register":
    register()

elif choice == "Login":
    login()

elif choice == "Questionnaire":
    questionnaire()

elif choice == "Find Matches":
    find_matches()

elif choice == "Admin":
    admin_panel()

elif choice == "Manage Data (CRUD)":
    manage_data_page()

elif choice == "Logout":
    logout()

# ---------------------------- FOOTER ----------------------------
st.sidebar.markdown("---")
if st.session_state.get("user"):
    st.sidebar.write("Logged in as:")
    st.sidebar.write(st.session_state["user"]["FullName"])
    if st.sidebar.button("Logout"):
        logout()
else:
    st.sidebar.write("Not logged in")
