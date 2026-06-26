import streamlit as st
import pandas as pd
from ui.components.auth_guard import require_role
from ui.api_client import api_get, api_post


def render(user: dict):
    require_role("admin")
    st.title("User & Role Management")

    tab1, tab2 = st.tabs(["Users List", "Add User"])

    with tab1:
        users = api_get("/users/list") or []
        if users:
            df = pd.DataFrame([{
                "Name": u.get("full_name"),
                "Email": u.get("email"),
                "Department": u.get("department", "—"),
                "Active": "✅" if u.get("is_active") else "❌",
                "Created": u.get("created_at", "")[:10],
            } for u in users])
            st.dataframe(df, use_container_width=True)
        else:
            st.info("No users found.")

        st.subheader("Panel Members")
        panel = api_get("/users/panel-members") or []
        if panel:
            df_p = pd.DataFrame([{
                "Name": p["full_name"],
                "Email": p["email"],
                "MS Email": p.get("ms_email", "—"),
            } for p in panel])
            st.dataframe(df_p, use_container_width=True)

    with tab2:
        st.subheader("Create New User")
        with st.form("add_user_form"):
            full_name = st.text_input("Full Name")
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")
            role = st.selectbox("Role", ["panel", "admin"])
            department = st.text_input("Department (optional)")
            ms_email = st.text_input("Microsoft Email (for scheduling, optional)")

            if st.form_submit_button("Create User"):
                if not all([full_name, email, password]):
                    st.warning("Please fill in all required fields.")
                else:
                    result = api_post("/auth/register", json={
                        "email": email,
                        "password": password,
                        "full_name": full_name,
                        "role": role,
                        "department": department or None,
                        "ms_email": ms_email or None,
                    })
                    if result:
                        st.success(f"User created: {result.get('email')} ({role})")
                        st.rerun()
