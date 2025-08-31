import streamlit as st import psycopg2 from psycopg2.extras import RealDictCursor

--- Database connection setup ---

Adjust these values for your environment

DB_CONFIG = { "host": "localhost", "dbname": "your_database", "user": "your_username", "password": "your_password", "port": 5432, }

def get_connection(): return psycopg2.connect(**DB_CONFIG, cursor_factory=RealDictCursor)

--- Database operations ---

def get_employee(emp_id): conn = get_connection() cur = conn.cursor() cur.execute("SELECT * FROM employees WHERE id = %s", (emp_id,)) employee = cur.fetchone() conn.close() return employee

def move_workspace(emp_id, new_domain): conn = get_connection() cur = conn.cursor() cur.execute("UPDATE employees SET domain = %s WHERE id = %s RETURNING *", (new_domain, emp_id)) updated = cur.fetchone() conn.commit() conn.close() return updated

def get_available_domains(): conn = get_connection() cur = conn.cursor() cur.execute("SELECT DISTINCT domain FROM employees") domains = [row["domain"] for row in cur.fetchall()] conn.close() return domains

--- Streamlit UI ---

st.set_page_config(page_title="Admin UI", page_icon="🛠️", layout="centered") st.title("🛠️ Admin UI - Employee Management")

st.write("Lookup an employee by ID and optionally move their workspace to a new domain.")

emp_id = st.text_input("Enter Employee ID")

if emp_id: if st.button("Lookup Employee"): employee = get_employee(emp_id) if employee: st.subheader("Employee Details") st.write(f"ID: {employee['id']}") st.write(f"Name: {employee['name']}") st.write(f"Current Domain: {employee['domain']}")

st.subheader("Move Workspace")
        available_domains = get_available_domains()
        if employee['domain'] in available_domains:
            available_domains.remove(employee['domain'])  # don't show current domain as option

        if available_domains:
            new_domain = st.selectbox("Select new domain", available_domains)
            if st.button("Move Workspace"):
                updated = move_workspace(emp_id, new_domain)
                if updated:
                    st.success(f"Workspace moved successfully! New domain: {updated['domain']}")
        else:
            st.info("No other domains available to move to.")
    else:
        st.error("No employee found with that ID.")

