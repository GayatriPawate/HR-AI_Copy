import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st

st.set_page_config(
    page_title="HR Hiring Platform",
    page_icon="👥",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Session defaults ───────────────────────────────────────────
for key in ["jwt", "role", "user_id", "name"]:
    if key not in st.session_state:
        st.session_state[key] = None


def get_user():
    if not st.session_state.get("jwt"):
        return None
    return {
        "user_id": st.session_state["user_id"],
        "role":    st.session_state["role"],
        "name":    st.session_state["name"],
        "sub":     st.session_state["user_id"],
    }


def logout():
    for key in ["jwt", "role", "user_id", "name",
                "panel_candidate_id", "panel_jd_id",
                "view_candidate_id", "view_jd_id",
                "generated_questions", "available_slots"]:
        st.session_state[key] = None
    st.rerun()


# ── Not authenticated ──────────────────────────────────────────
user = get_user()
if not user:
    from ui.login import render as render_login
    render_login()
    st.stop()

# ── Sidebar Navigation ─────────────────────────────────────────
with st.sidebar:
    st.image("https://img.icons8.com/fluency/48/000000/conference-call.png", width=48)
    st.title("HR Platform")
    st.write(f"👤 **{user['name']}**")
    role_badge = "🔑 ADMIN" if user["role"] == "admin" else "👥 PANEL"
    st.caption(role_badge)
    st.divider()

    if user["role"] == "admin":
        page = st.radio("Navigate", [
            "📊 Dashboard",
            "📁 Upload Resumes",
            "📋 JD Analysis",
            "🏆 Candidate Ranking",
            "👤 Candidate Detail",
            "📅 Interview Tracking",
            "🗓️ Schedule Interview",
            "🕐 Panel Availability",
            "📆 Book Interview Slot",
            "📈 Analytics",
            "👥 User Management",
        ], label_visibility="collapsed")
    else:
        page = st.radio("Navigate", [
            "📋 Assigned Candidates",
            "👤 Candidate Profile",
            "❓ Question Generator",
            "📝 Submit Feedback",
        ], label_visibility="collapsed")

    st.divider()
    if st.button("🚪 Logout", use_container_width=True):
        logout()

# ── Page Routing ───────────────────────────────────────────────
if user["role"] == "admin":
    if page == "📊 Dashboard":
        from ui.pages.admin.dashboard import render
        render(user)

    elif page == "📁 Upload Resumes":
        from ui.pages.admin.upload_cv import render
        render(user)

    elif page == "📋 JD Analysis":
        from ui.pages.admin.jd_analysis import render
        render(user)

    elif page == "🏆 Candidate Ranking":
        from ui.pages.admin.ranking import render
        render(user)

    elif page == "👤 Candidate Detail":
        from ui.pages.admin.candidate_detail import render
        render(user)

    elif page == "📅 Interview Tracking":
        from ui.pages.admin.interview_tracking import render
        render(user)

    elif page == "🗓️ Schedule Interview":
        from ui.pages.admin.scheduling import render
        render(user)

    elif page == "🕐 Panel Availability":
        from ui.pages.admin.panel_availability import render
        render(user)

    elif page == "📆 Book Interview Slot":
        from ui.pages.admin.slot_booking import render
        render(user)

    elif page == "📈 Analytics":
        from ui.pages.admin.analytics import render
        render(user)

    elif page == "👥 User Management":
        from ui.pages.admin.user_management import render
        render(user)

elif user["role"] == "panel":
    if page == "📋 Assigned Candidates":
        from ui.pages.panel.assigned_candidates import render
        render(user)

    elif page == "👤 Candidate Profile":
        from ui.pages.panel.cv_viewer import render
        render(user)

    elif page == "❓ Question Generator":
        from ui.pages.panel.question_generator import render
        render(user)

    elif page == "📝 Submit Feedback":
        from ui.pages.panel.feedback_submission import render
        render(user)
