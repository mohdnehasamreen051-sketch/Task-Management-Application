import streamlit as st
import sqlite3
import pandas as pd

# Database Connection
conn = sqlite3.connect("taskmanager.db", check_same_thread=False)
cursor = conn.cursor()

st.set_page_config(
    page_title="Task Manager",
    page_icon="✅",
    layout="wide"
)

# Glassmorphism Style
st.markdown("""
<style>

.stApp{
background: linear-gradient(135deg,#0f172a,#1e293b,#334155);
color:white;
}

.card{
background:rgba(255,255,255,0.1);
padding:20px;
border-radius:15px;
backdrop-filter:blur(10px);
margin-bottom:10px;
}

</style>
""", unsafe_allow_html=True)

# Session State
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "user" not in st.session_state:
    st.session_state.user = ""

# ------------------
# REGISTER
# ------------------

def register():

    st.subheader("Create Account")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Register"):

        try:
            cursor.execute(
                "INSERT INTO users(username,password) VALUES(?,?)",
                (username,password)
            )

            conn.commit()

            st.success("Registration Successful")

        except:
            st.error("Username Already Exists")

# ------------------
# LOGIN
# ------------------

def login():

    st.subheader("Login")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):

        cursor.execute(
            """
            SELECT * FROM users
            WHERE username=? AND password=?
            """,
            (username,password)
        )

        user = cursor.fetchone()

        if user:

            st.session_state.logged_in = True
            st.session_state.user = username

            st.success("Login Successful")
            st.rerun()

        else:
            st.error("Invalid Credentials")

# ------------------
# DASHBOARD
# ------------------

def dashboard():

    st.title("Task Management Dashboard")

    st.write(
        f"Welcome {st.session_state.user}"
    )

    st.subheader("Create Task")

    title = st.text_input("Task Title")

    description = st.text_area(
        "Task Description"
    )

    assigned_to = st.text_input(
        "Assign To"
    )

    if st.button("Create Task"):

        cursor.execute(
            """
            INSERT INTO tasks
            (
            title,
            description,
            status,
            assigned_to,
            created_by
            )
            VALUES(?,?,?,?,?)
            """,
            (
                title,
                description,
                "Pending",
                assigned_to,
                st.session_state.user
            )
        )

        conn.commit()

        st.success("Task Created")

    st.divider()

    st.subheader("All Tasks")

    cursor.execute("SELECT * FROM tasks")
    tasks = cursor.fetchall()

    for task in tasks:

        with st.container():

            st.markdown(
                f"""
                <div class='card'>
                <h4>{task[1]}</h4>
                <p>{task[2]}</p>
                <b>Status:</b> {task[3]}<br>
                <b>Assigned To:</b> {task[4]}<br>
                <b>Created By:</b> {task[5]}
                </div>
                """,
                unsafe_allow_html=True
            )

            col1, col2 = st.columns(2)

            with col1:

                new_status = st.selectbox(
                    "Update Status",
                    [
                        "Pending",
                        "In Progress",
                        "Completed"
                    ],
                    key=f"status{task[0]}"
                )

                if st.button(
                    "Update",
                    key=f"update{task[0]}"
                ):

                    cursor.execute(
                        """
                        UPDATE tasks
                        SET status=?
                        WHERE id=?
                        """,
                        (
                            new_status,
                            task[0]
                        )
                    )

                    conn.commit()

                    st.success("Updated")
                    st.rerun()

            with col2:

                if st.button(
                    "Delete",
                    key=f"delete{task[0]}"
                ):

                    cursor.execute(
                        """
                        DELETE FROM tasks
                        WHERE id=?
                        """,
                        (task[0],)
                    )

                    conn.commit()

                    st.success("Deleted")
                    st.rerun()

    st.divider()

    st.subheader("Task Report")

    df = pd.read_sql_query(
        "SELECT * FROM tasks",
        conn
    )

    st.dataframe(df)

    if st.button("Logout"):

        st.session_state.logged_in = False
        st.session_state.user = ""

        st.rerun()

# ------------------
# MAIN
# ------------------

if not st.session_state.logged_in:

    menu = st.sidebar.selectbox(
        "Menu",
        ["Login","Register"]
    )

    if menu == "Login":
        login()

    else:
        register()

else:
    dashboard()