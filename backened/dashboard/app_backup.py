
import streamlit as st
import pandas as pd
import sys
from pathlib import Path

from datetime import datetime, timedelta

# Backend folder ka path
BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

# Database imports
from database import SessionLocal
from models import Workout


st.set_page_config(
    page_title="AI Fitness Tracker",
    page_icon="💪",
    layout="wide"
)


# -------------------------
# Custom Dashboard Styling
# -------------------------

st.markdown("""
<style>
.stApp {
    background-color: #F7F9FC;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

h1, h2, h3 {
    color: #1E293B;
}

[data-testid="stSidebar"] {
    background-color: #FFFFFF;
}

[data-testid="stMetric"] {
    background-color: #FFFFFF;
    padding: 20px;
    border: 1px solid #E5EAF2;
    border-radius: 14px;
}

[data-testid="stMetricValue"] {
    color: #2563EB;
}

.stSelectbox {
    background-color: #FFFFFF;
}
</style>
""", unsafe_allow_html=True)


# -------------------------
# Database Functions
# -------------------------

def get_workouts_from_db():

    db = SessionLocal()

    try:
        workouts = (
            db.query(Workout)
            .order_by(Workout.id.desc())
            .all()
        )

        return workouts

    finally:
        db.close()


def prepare_workout_data(workouts):

    records = []

    for workout in workouts:

        records.append({
            "Date": workout.started_at,
            "Total Squats": workout.total_squats or 0,
            "Duration (Min)": round(
                (workout.duration_seconds or 0) / 60, 2
            ),
            "Avg. Reps/Min": round(
                workout.average_reps_per_minute or 0, 2
            )
        })

    return pd.DataFrame(records)


def get_dashboard_statistics(workouts):

    total_squats = sum(
        workout.total_squats or 0
        for workout in workouts
    )

    total_workouts = len(workouts)

    total_duration = sum(
        workout.duration_seconds or 0
        for workout in workouts
    )

    average_reps = (
        total_squats / (total_duration / 60)
        if total_duration > 0
        else 0
    )

    return {
        "total_squats": total_squats,
        "total_workouts": total_workouts,
        "total_duration": total_duration,
        "average_reps": average_reps
    }


# -------------------------
# Load Database Records
# -------------------------

workouts = get_workouts_from_db()

statistics = get_dashboard_statistics(workouts)

history = prepare_workout_data(workouts)


# -------------------------
# Sidebar Navigation
# -------------------------

st.sidebar.title("💪 FitTrack AI")
st.sidebar.caption("AI Fitness Tracking System")

menu = st.sidebar.selectbox(
    "Navigation",
    ["Dashboard", "Workout History"]
)


# -------------------------
# Dashboard Page
# -------------------------

if menu == "Dashboard":

    st.title("Fitness Dashboard")

    st.caption(
        "Track your fitness performance and progress."
    )

    st.divider()

    st.subheader("Workout Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Squats",
        statistics["total_squats"]
    )

    col2.metric(
        "Total Workouts",
        statistics["total_workouts"]
    )

    col3.metric(
        "Workout Duration",
        f'{statistics["total_duration"] // 60} min'
    )

    col4.metric(
        "Avg. Reps / Min",
        round(statistics["average_reps"], 2)
    )

    st.divider()

    # Recent Activity
    st.subheader("Recent Activity")

    if not history.empty:

        st.dataframe(
            history.head(5),
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "No workout records found. "
            "Complete a workout to see your activity here."
        )

    st.divider()

    # Weekly Performance
    st.subheader("Weekly Performance")

    if not history.empty:

        chart_data = history.copy()

        # Convert workout dates into datetime
        chart_data["Date"] = pd.to_datetime(
            chart_data["Date"],
            errors="coerce"
        )

        chart_data = chart_data.dropna(
            subset=["Date"]
        )

        # Last 7 days
        today = datetime.now().date()
        week_start = today - timedelta(days=6)

        chart_data = chart_data[
            chart_data["Date"].dt.date >= week_start
        ]

        chart_data = chart_data[
            chart_data["Date"].dt.date <= today
        ]

        if not chart_data.empty:

            chart_data["Day"] = (
                chart_data["Date"].dt.strftime("%a")
            )

            daily_data = (
                chart_data.groupby("Day", sort=False)
                .agg({
                    "Total Squats": "sum",
                    "Duration (Min)": "sum"
                })
            )

            chart1, chart2 = st.columns(2)

            with chart1:

                st.markdown(
                    "**Weekly Squat Progress**"
                )

                st.bar_chart(
                    daily_data,
                    y="Total Squats",
                    color="#60A5FA"
                )

            with chart2:

                st.markdown(
                    "**Workout Duration (Minutes)**"
                )

                st.line_chart(
                    daily_data,
                    y="Duration (Min)",
                    color="#A78BFA"
                )

        else:

            st.info(
                "No workout records available for the last 7 days."
            )

    else:

        st.info(
            "Weekly charts will appear after your first workout."
        )


# -------------------------
# Workout History Page
# -------------------------

elif menu == "Workout History":

    st.title("Workout History")

    st.caption(
        "View your previous workout sessions."
    )

    st.divider()

    st.subheader("Recent Workout Sessions")

    if not history.empty:

        st.dataframe(
            history,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "No workout history available yet."
        )
