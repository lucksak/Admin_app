import streamlit as st import psycopg2 from psycopg2.extras import RealDictCursor from datetime import datetime

--- Database connection setup ---

DB_CONFIG = { "host": "localhost", "dbname": "your_database", "user": "your_username", "password": "your_password", "port": 5432, }

def get_connection(): return psycopg2.connect(**DB_CONFIG, cursor_factory=RealDictCursor)

--- Database operations ---

def get_employee(emp_id): conn = get_connection() cur = conn.cursor() cur.execute("SELECT * FROM employees WHERE id = %s", (emp_id,)) employee = cur.fetchone() conn.close() return employee

def move_workspace(emp_id, new_domain): conn = get_connection() cur = conn.cursor() cur.execute("UPDATE employees SET domain = %s WHERE id = %s RETURNING *", (new_domain, emp_id)) updated = cur.fetchone() conn.commit()

if updated:
    log_audit_event(emp_id, updated["name"], updated["domain"])

conn.close()
return updated

def get_available_domains(): conn = get_connection() cur = conn.cursor() cur.execute("SELECT DISTINCT domain FROM employees") domains = [row["domain"] for row in cur.fetchall()] conn.close() return domains

def log_audit_event(emp_id, emp_name, new_domain): conn = get_connection() cur = conn.cursor() cur.execute( "CREATE TABLE IF NOT EXISTS audit_log (id SERIAL PRIMARY KEY, employee_id INT, employee_name TEXT, new_domain TEXT, timestamp TIMESTAMP)" ) cur.execute( "INSERT INTO audit_log (employee_id, employee_name, new_domain, timestamp) VALUES (%s, %s, %s, %s)", (emp_id, emp_name, new_domain, datetime.utcnow()), ) conn.commit() conn.close()

def get_audit_log(limit=10): conn = get_connection() cur = conn.cursor() cur.execute("SELECT * FROM audit_log ORDER BY timestamp DESC LIMIT %s", (limit,)) logs = cur.fetchall() conn.close() return logs

--- Streamlit UI ---

st.set_page_config(page_title="Admin UI", page_icon="🛠️", layout="centered")

--- CSS styling for tiles ---

st.markdown( """ <style> .tile { display: flex; align-items: center; justify-content: center; background-color: #f0f2f6; border-radius: 15px; padding: 30px; margin: 10px; text-align: center; font-size: 20px; font-weight: bold; color: #333; box-shadow: 0px 4px 6px rgba(0,0,0,0.1); transition: all 0.2s ease; cursor: pointer; text-decoration: none; } .tile:hover { background-color: #4CAF50; color: white; transform: translateY(-3px); box-shadow: 0px 8px 12px rgba(0,0,0,0.2); } </style> """, unsafe_allow_html=True )

--- Session state for navigation ---

if "page" not in st.session_state: st.session_state.page = "Home" if "pending_move" not in st.session_state: st.session_state.pending_move = None

def navigate(page_name): st.session_state.page = page_name

--- Home page with clickable tiles ---

if st.session_state.page == "Home": st.title("🛠️ Admin UI") st.header("Welcome to the Admin Dashboard") st.write("Select an admin task below:")

col1, col2 = st.columns(2)

with col1:
    if st.button("🔄 Move User Domain", key="tile_move"):
        navigate("Move User Domain")

with col2:
    if st.button("📜 View Audit Log", key="tile_audit"):
        navigate("Audit Log")

--- Move User Domain page ---

elif st.session_state.page == "Move User Domain": st.title("🔄 Move User Domain") st.write("Lookup an employee by ID and move their workspace to a new domain.")

emp_id = st.text_input("Enter Employee ID")

if emp_id:
    if st.button("Lookup Employee"):
        employee = get_employee(emp_id)
        if employee:
            st.subheader("Employee Details")
            st.write(f"**ID:** {employee['id']}")
            st.write(f"**Name:** {employee['name']}")
            st.write(f"**Current Domain:** {employee['domain']}")

            st.subheader("Move Workspace")
            available_domains = get_available_domains()
            if employee['domain'] in available_domains:
                available_domains.remove(employee['domain'])

            if available_domains:
                new_domain = st.selectbox("Select new domain", available_domains)
                if st.button("Proceed to Confirmation"):
                    st.session_state.pending_move = {
                        "id": employee['id'],
                        "name": employee['name'],
                        "old_domain": employee['domain'],
                        "new_domain": new_domain
                    }
                    navigate("Confirm Move")
            else:
                st.info("No other domains available to move to.")
        else:
            st.error("No employee found with that ID.")

if st.button("⬅️ Back to Home"):
    navigate("Home")

--- Confirmation page ---

elif st.session_state.page == "Confirm Move": move = st.session_state.pending_move if not move: st.error("No pending move found.") navigate("Home") else: st.title("⚠️ Confirm Workspace Move") st.write("Please review the details below before confirming:")

st.write(f"**Employee ID:** {move['id']}")
    st.write(f"**Name:** {move['name']}")
    st.write(f"**Current Domain:** {move['old_domain']}")
    st.write(f"**New Domain:** {move['new_domain']}")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("✅ Confirm Move"):
            updated = move_workspace(move['id'], move['new_domain'])
            if updated:
                st.success(f"Workspace moved successfully! New domain: {updated['domain']}")
            st.session_state.pending_move = None
            if st.button("⬅️ Back to Home"):
                navigate("Home")
    with col2:
        if st.button("❌ Cancel"):
            st.session_state.pending_move = None
            navigate("Move User Domain")

--- Audit Log page ---

elif st.session_state.page == "Audit Log": st.title("📜 Audit Log") st.write("Recent domain move actions:")

logs = get_audit_log(limit=20)
if logs:
    for log in logs:
        st.markdown(f"- **Employee ID:** {log['employee_id']} | **Name:** {log['employee_name']} | **New Domain:** {log['new_domain']} | **Timestamp:** {log['timestamp']}")
else:
    st.info("No audit logs found.")

if st.button("⬅️ Back to Home"):
    navigate("Home")

