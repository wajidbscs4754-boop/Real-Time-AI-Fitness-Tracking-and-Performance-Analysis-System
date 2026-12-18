import streamlit as st
import pandas as pd
import av
import cv2
import numpy as np
import math
import time
import sys
import threading

from pathlib import Path
from datetime import datetime
from streamlit_webrtc import webrtc_streamer, VideoProcessorBase
from streamlit_autorefresh import st_autorefresh


# =========================================================
# PROJECT CONFIGURATION
# =========================================================

BASE_DIR = Path(__file__).resolve().parents[2]
SRC_DIR = BASE_DIR / "src"
BACKEND_DIR = BASE_DIR / "backened"

sys.path.insert(0, str(SRC_DIR))
sys.path.insert(0, str(BACKEND_DIR))

from database import SessionLocal
from models import Workout

st.set_page_config(
    page_title="FitTrack AI",
    page_icon="💪",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =========================================================
# KINEXA-INSPIRED DESIGN SYSTEM
# =========================================================

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap');

    :root {
        --page: #080d19;
        --panel: #101a2c;
        --panel-2: #142139;
        --panel-3: #192944;
        --line: rgba(148, 163, 184, .14);
        --muted: #8ea0ba;
        --text: #edf3ff;
        --cyan: #38d9f5;
        --violet: #8b7cff;
        --green: #4adea2;
        --orange: #ffb86b;
    }

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    .stApp {
        background:
            radial-gradient(ellipse at 80% 0%, rgba(61, 83, 160, .13), transparent 32%),
            var(--page);
        color: var(--text);
    }

    [data-testid="stHeader"] {
        background: rgba(8, 13, 25, .88);
    }

    [data-testid="stToolbar"] { right: 1rem; }

    .block-container {
        max-width: 1680px;
        padding-top: 1.65rem;
        padding-bottom: 3rem;
        padding-left: clamp(1rem, 2.4vw, 2.6rem);
        padding-right: clamp(1rem, 2.4vw, 2.6rem);
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #101a2d 0%, #0d1627 100%);
        border-right: 1px solid var(--line);
    }

    [data-testid="stSidebar"] > div:first-child {
        padding-top: 1.3rem;
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: var(--muted);
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] label {
        color: #c3cee0 !important;
        font-weight: 600;
        padding: .35rem .15rem;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
        color: white !important;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] > div {
        gap: .35rem;
    }

    /* Typography */
    h1, h2, h3, h4 {
        color: var(--text) !important;
        font-family: 'Space Grotesk', sans-serif !important;
        letter-spacing: -.035em;
    }

    p, label, span { color: inherit; }

    .eyebrow {
        color: var(--cyan);
        font-size: .72rem;
        font-weight: 800;
        letter-spacing: .16em;
        text-transform: uppercase;
    }

    .page-title {
        color: var(--text);
        font-family: 'Space Grotesk', sans-serif;
        font-size: clamp(1.7rem, 3vw, 2.45rem);
        line-height: 1.12;
        font-weight: 700;
        letter-spacing: -.045em;
        margin: .35rem 0 .45rem 0;
    }

    .page-subtitle {
        color: var(--muted);
        font-size: .94rem;
        line-height: 1.6;
    }

    .section-title {
        color: var(--text);
        font-family: 'Space Grotesk', sans-serif;
        font-size: 1.18rem;
        font-weight: 700;
        letter-spacing: -.025em;
        margin: 0;
    }

    .section-subtitle {
        color: var(--muted);
        font-size: .82rem;
        margin-top: .25rem;
    }

    /* Brand */
    .brand-wrap {
        padding: .45rem .15rem 1.15rem .15rem;
    }

    .brand-line {
        display: flex;
        align-items: center;
        gap: .65rem;
        color: #f4f7ff;
        font-family: 'Space Grotesk', sans-serif;
        font-size: 1.28rem;
        font-weight: 700;
        letter-spacing: -.04em;
        white-space: nowrap;
    }

    .brand-mark {
        width: 39px;
        height: 39px;
        display: grid;
        place-items: center;
        border-radius: 13px;
        background: linear-gradient(135deg, rgba(56,217,245,.2), rgba(139,124,255,.22));
        border: 1px solid rgba(111, 210, 255, .25);
        font-size: 1.35rem;
    }

    .brand-caption {
        margin: .42rem 0 0 3.05rem;
        color: #8092ad;
        font-size: .62rem;
        font-weight: 700;
        letter-spacing: .13em;
        white-space: nowrap;
    }

    .sidebar-status {
        margin-top: 2rem;
        padding: 1rem;
        border: 1px solid rgba(74, 222, 162, .16);
        border-radius: 15px;
        background: linear-gradient(145deg, rgba(26, 57, 65, .5), rgba(18, 33, 51, .8));
    }

    .status-heading {
        color: var(--green);
        font-size: .77rem;
        font-weight: 800;
        letter-spacing: .06em;
    }

    .status-detail {
        color: #94a8c1;
        font-size: .72rem;
        line-height: 1.9;
        margin-top: .55rem;
    }

    .sidebar-foot {
        color: #657894;
        font-size: .68rem;
        margin-top: 1.2rem;
        text-align: center;
    }

    /* Header */
    .topline {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 1rem;
        margin-bottom: 1.8rem;
    }

    .date-pill {
        display: inline-flex;
        align-items: center;
        gap: .5rem;
        color: #b9c7dc;
        background: rgba(20, 33, 57, .78);
        border: 1px solid var(--line);
        border-radius: 999px;
        padding: .58rem .9rem;
        font-size: .77rem;
        white-space: nowrap;
    }

    /* Metric cards */
    .metric-card {
        position: relative;
        overflow: hidden;
        min-height: 142px;
        padding: 1.15rem 1.2rem;
        border-radius: 18px;
        border: 1px solid var(--line);
        background: linear-gradient(145deg, rgba(24, 39, 65, .96), rgba(15, 26, 45, .96));
        box-shadow: 0 12px 32px rgba(0,0,0,.12);
    }

    .metric-card:after {
        content: "";
        position: absolute;
        width: 110px;
        height: 110px;
        right: -45px;
        top: -48px;
        border-radius: 50%;
        background: var(--glow, rgba(56,217,245,.12));
        filter: blur(2px);
    }

    .metric-top {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: .5rem;
    }

    .metric-label {
        color: #9eafc8;
        font-size: .77rem;
        font-weight: 600;
    }

    .metric-icon {
        display: grid;
        place-items: center;
        width: 34px;
        height: 34px;
        border-radius: 11px;
        background: var(--icon-bg, rgba(56,217,245,.12));
        font-size: 1.05rem;
    }

    .metric-value {
        color: #f4f7ff;
        font-family: 'Space Grotesk', sans-serif;
        font-size: 2rem;
        font-weight: 700;
        letter-spacing: -.05em;
        margin-top: .75rem;
        line-height: 1;
    }

    .metric-foot {
        color: #7186a4;
        font-size: .69rem;
        margin-top: .55rem;
    }

    /* Content panels */
    .panel {
        background: linear-gradient(145deg, rgba(18, 31, 53, .97), rgba(13, 23, 40, .97));
        border: 1px solid var(--line);
        border-radius: 19px;
        padding: 1.15rem;
        box-shadow: 0 14px 36px rgba(0,0,0,.10);
    }

    .panel-header {
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        gap: .75rem;
        margin-bottom: 1rem;
    }

    .live-badge {
        display: inline-flex;
        align-items: center;
        gap: .4rem;
        color: var(--green);
        background: rgba(74, 222, 162, .09);
        border: 1px solid rgba(74, 222, 162, .2);
        border-radius: 999px;
        padding: .35rem .65rem;
        font-size: .66rem;
        font-weight: 800;
        letter-spacing: .05em;
        white-space: nowrap;
    }

    .live-dot {
        width: 7px;
        height: 7px;
        background: var(--green);
        border-radius: 50%;
        box-shadow: 0 0 10px rgba(74,222,162,.7);
    }

    .camera-placeholder {
        min-height: 320px;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        text-align: center;
        border-radius: 14px;
        border: 1px dashed rgba(133, 159, 197, .28);
        background:
            radial-gradient(circle at 50% 42%, rgba(56,217,245,.08), transparent 38%),
            #091321;
        padding: 1.5rem;
    }

    .camera-placeholder-icon {
        font-size: 2.7rem;
        margin-bottom: .7rem;
    }

    .camera-placeholder-title {
        color: #eaf1ff;
        font-weight: 700;
        font-size: 1rem;
    }

    .camera-placeholder-text {
        max-width: 300px;
        color: #8094b1;
        font-size: .78rem;
        line-height: 1.55;
        margin-top: .35rem;
    }

    [data-testid="stVideo"], [data-testid="stImage"] {
        border-radius: 14px;
        overflow: hidden;
    }

    [data-testid="stCustomComponentV1"] {
        border-radius: 14px;
    }

    /* Live stat tiles */
    .live-stat {
        background: rgba(7, 16, 30, .58);
        border: 1px solid rgba(148,163,184,.12);
        border-radius: 14px;
        padding: .9rem .95rem;
        margin-bottom: .65rem;
    }

    .live-stat-label {
        color: #8ea2bd;
        font-size: .7rem;
        font-weight: 600;
    }

    .live-stat-value {
        color: #f2f6ff;
        font-family: 'Space Grotesk', sans-serif;
        font-size: 1.7rem;
        font-weight: 700;
        margin-top: .25rem;
        line-height: 1.1;
    }

    .live-stat-value.cyan { color: var(--cyan); }
    .live-stat-value.violet { color: #aa9eff; }
    .live-stat-value.green { color: var(--green); }

    .hint {
        color: #8194af;
        font-size: .73rem;
        line-height: 1.5;
    }

    /* Progress */
    .progress-track {
        width: 100%;
        height: 8px;
        background: rgba(148,163,184,.13);
        border-radius: 99px;
        overflow: hidden;
        margin: .6rem 0 .35rem 0;
    }

    .progress-fill {
        height: 100%;
        border-radius: 99px;
        background: linear-gradient(90deg, var(--cyan), var(--violet));
    }

    /* Streamlit widgets */
    .stButton > button {
        width: 100%;
        min-height: 43px;
        border: 1px solid rgba(83, 202, 240, .22);
        border-radius: 11px;
        color: #f8fbff;
        font-weight: 700;
        background: linear-gradient(100deg, #147d9b, #5751b9);
        transition: .2s ease;
    }

    .stButton > button:hover {
        border-color: rgba(104, 226, 255, .75);
        color: white;
        box-shadow: 0 7px 22px rgba(49, 180, 220, .16);
    }

    [data-testid="stMetric"] {
        background: transparent;
        border: none;
        padding: 0;
    }

    [data-testid="stMetricLabel"] { color: #9eafc8 !important; }
    [data-testid="stMetricValue"] { color: #f4f7ff !important; }

    [data-testid="stDataFrame"] {
        border: 1px solid var(--line);
        border-radius: 13px;
        overflow: hidden;
    }

    [data-testid="stAlert"] { border-radius: 12px; }

    hr {
        border-color: var(--line);
        margin: 1.35rem 0;
    }

    /* Responsive */
    @media (max-width: 1050px) {
        .block-container {
            padding-left: 1rem;
            padding-right: 1rem;
        }
        .metric-card {
            min-height: 128px;
            padding: 1rem;
        }
        .metric-value { font-size: 1.65rem; }
    }

    @media (max-width: 700px) {
        .topline {
            align-items: flex-start;
            flex-direction: column;
        }
        .date-pill { font-size: .7rem; }
        .panel { padding: .85rem; }
        .camera-placeholder { min-height: 230px; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# HELPERS
# =========================================================

def section_heading(title, subtitle=None, badge=None):
    badge_html = (
        f'<span class="live-badge">{badge}</span>' if badge else ""
    )
    subtitle_html = (
        f'<div class="section-subtitle">{subtitle}</div>' if subtitle else ""
    )
    st.markdown(
        f"""
        <div class="panel-header">
            <div>
                <div class="section-title">{title}</div>
                {subtitle_html}
            </div>
            {badge_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def metric_card(label, value, icon, foot, accent, icon_bg):
    st.markdown(
        f"""
        <div class="metric-card" style="--glow:{accent};--icon-bg:{icon_bg};">
            <div class="metric-top">
                <div class="metric-label">{label}</div>
                <div class="metric-icon">{icon}</div>
            </div>
            <div class="metric-value">{value}</div>
            <div class="metric-foot">{foot}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def live_stat(label, value, color_class="cyan"):
    st.markdown(
        f"""
        <div class="live-stat">
            <div class="live-stat-label">{label}</div>
            <div class="live-stat-value {color_class}">{value}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def format_duration(seconds):
    seconds = int(seconds or 0)
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    remaining = seconds % 60
    if hours:
        return f"{hours}h {minutes:02d}m"
    return f"{minutes}m {remaining:02d}s"


# =========================================================
# YOLO MODEL
# =========================================================

@st.cache_resource
def load_model():
    from ultralytics import YOLO

    model_path = BASE_DIR / "yolo11n-pose.pt"
    if model_path.exists():
        return YOLO(str(model_path))
    return YOLO("yolo11n-pose.pt")


# =========================================================
# KNEE ANGLE
# =========================================================

def calculate_angle(a, b, c):
    a = np.array(a)
    b = np.array(b)
    c = np.array(c)

    radians = (
        math.atan2(c[1] - b[1], c[0] - b[0])
        - math.atan2(a[1] - b[1], a[0] - b[0])
    )

    angle = abs(radians * 180.0 / math.pi)

    if angle > 180:
        angle = 360 - angle

    return angle


# =========================================================
# DATABASE
# =========================================================

def save_workout_to_db(data):
    db = SessionLocal()
    try:
        workout = Workout(
            started_at=data["started_at"],
            ended_at=data["ended_at"],
            total_squats=data["total_squats"],
            duration_seconds=data["duration_seconds"],
            average_reps_per_minute=data["average_reps_per_minute"],
        )
        db.add(workout)
        db.commit()
        db.refresh(workout)
        return workout.id
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def get_workouts():
    db = SessionLocal()
    try:
        return (
            db.query(Workout)
            .order_by(Workout.id.desc())
            .all()
        )
    finally:
        db.close()


# =========================================================
# WEBRTC SQUAT PROCESSOR
# =========================================================

class SquatProcessor(VideoProcessorBase):
    def __init__(self):
        self.model = load_model()
        self.counter = 0
        self.squat_started = False
        self.start_time = None
        self.end_time = None
        self.finished = False
        self.lock = threading.Lock()
        self.current_angle = 0

    def recv(self, frame):
        image = frame.to_ndarray(format="bgr24")

        with self.lock:
            if self.start_time is None:
                self.start_time = time.time()

            if not self.finished:
                results = self.model(
                    image,
                    conf=0.5,
                    verbose=False,
                )
                annotated = results[0].plot()
                keypoints = results[0].keypoints

                if (
                    keypoints is not None
                    and len(keypoints.xy) > 0
                    and keypoints.conf is not None
                ):
                    person = keypoints.xy[0].cpu().numpy()
                    confidence = keypoints.conf[0].cpu().numpy()

                    left_hip, left_knee, left_ankle = person[11], person[13], person[15]
                    right_hip, right_knee, right_ankle = person[12], person[14], person[16]

                    left_visible = (
                        np.all(left_hip > 0)
                        and np.all(left_knee > 0)
                        and np.all(left_ankle > 0)
                        and confidence[11] >= 0.5
                        and confidence[13] >= 0.5
                        and confidence[15] >= 0.5
                    )

                    right_visible = (
                        np.all(right_hip > 0)
                        and np.all(right_knee > 0)
                        and np.all(right_ankle > 0)
                        and confidence[12] >= 0.5
                        and confidence[14] >= 0.5
                        and confidence[16] >= 0.5
                    )

                    angles = []

                    if left_visible:
                        angles.append(
                            calculate_angle(left_hip, left_knee, left_ankle)
                        )

                    if right_visible:
                        angles.append(
                            calculate_angle(right_hip, right_knee, right_ankle)
                        )

                    if angles:
                        angle = sum(angles) / len(angles)
                        self.current_angle = angle

                        if angle < 100 and not self.squat_started:
                            self.squat_started = True

                        if angle > 160 and self.squat_started:
                            self.counter += 1
                            self.squat_started = False
                else:
                    self.current_angle = 0
            else:
                annotated = image.copy()

            elapsed = int((self.end_time or time.time()) - self.start_time)
            minutes, seconds = divmod(elapsed, 60)

            cv2.putText(
                annotated,
                f"Squats: {self.counter}",
                (25, 45),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 255),
                2,
            )
            cv2.putText(
                annotated,
                f"Time: {minutes:02d}:{seconds:02d}",
                (25, 85),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (255, 255, 255),
                2,
            )

            return av.VideoFrame.from_ndarray(annotated, format="bgr24")

    def get_stats(self):
        with self.lock:
            if self.start_time is None:
                return {
                    "squats": 0,
                    "duration": 0,
                    "angle": 0,
                    "started": False,
                    "finished": False,
                }

            end = self.end_time or time.time()
            return {
                "squats": self.counter,
                "duration": int(end - self.start_time),
                "angle": int(self.current_angle),
                "started": True,
                "finished": self.finished,
            }

    def finish_workout(self):
        with self.lock:
            if self.finished or self.start_time is None:
                return None

            self.end_time = time.time()
            self.finished = True

            duration = int(self.end_time - self.start_time)
            average = (
                self.counter / (duration / 60)
                if duration > 0 else 0
            )

            return {
                "started_at": datetime.fromtimestamp(self.start_time).isoformat(),
                "ended_at": datetime.fromtimestamp(self.end_time).isoformat(),
                "total_squats": self.counter,
                "duration_seconds": duration,
                "average_reps_per_minute": round(average, 2),
            }


# =========================================================
# SIDEBAR NAVIGATION
# =========================================================

with st.sidebar:
    st.markdown(
        """
        <div class="brand-wrap">
            <div class="brand-line">
                <span class="brand-mark">💪</span>
                <span>FITTRACK AI</span>
            </div>
            <div class="brand-caption">INTELLIGENT FITNESS SYSTEM</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("---")
    st.markdown(
        '<div class="eyebrow" style="margin:0 0 .6rem .15rem;">Workspace</div>',
        unsafe_allow_html=True,
    )

    page = st.radio(
        "MAIN MENU",
        ["Dashboard", "Workout History", "Analytics"],
        format_func=lambda x: {
            "Dashboard": "⌂   Dashboard",
            "Workout History": "▤   Workout History",
            "Analytics": "▥   Analytics",
        }[x],
        label_visibility="collapsed",
    )

    st.markdown(
        """
        <div class="sidebar-status">
            <div class="status-heading">● SYSTEM READY</div>
            <div class="status-detail">
                YOLO Pose Detection<br>
                Live Workout Monitoring<br>
                SQLite Database
            </div>
        </div>
        <div class="sidebar-foot">FITTRACK AI · PERSONAL TRAINING</div>
        """,
        unsafe_allow_html=True,
    )


# =========================================================
# DATABASE STATISTICS
# =========================================================

workouts = get_workouts()

total_squats = sum(w.total_squats or 0 for w in workouts)
total_workouts = len(workouts)
total_duration = sum(w.duration_seconds or 0 for w in workouts)
avg_reps = (
    total_squats / (total_duration / 60)
    if total_duration > 0 else 0
)

today = datetime.now().date()
today_workouts = [
    w for w in workouts
    if w.started_at and datetime.fromisoformat(w.started_at).date() == today
]
today_squats = sum(w.total_squats or 0 for w in today_workouts)


# =========================================================
# TOP HEADER
# =========================================================

def page_header(title, subtitle):
    st.markdown(
        f"""
        <div class="topline">
            <div>
                <div class="eyebrow">YOUR PERFORMANCE SPACE</div>
                <div class="page-title">{title}</div>
                <div class="page-subtitle">{subtitle}</div>
            </div>
            <div class="date-pill">◷ &nbsp; {datetime.now().strftime("%A, %d %B %Y")}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# =========================================================
# DASHBOARD PAGE
# =========================================================

if page == "Dashboard":
    page_header(
        "Welcome back, Athlete",
        "Track your movement, monitor your progress, and keep getting stronger.",
    )

    st.markdown(
        '<div class="eyebrow" style="margin-bottom:.55rem;">OVERVIEW</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="section-title" style="margin-bottom:1rem;">Your workout performance</div>',
        unsafe_allow_html=True,
    )

    metric_columns = st.columns(4, gap="medium")
    metric_data = [
        ("Total Squats", f"{total_squats:,}", "↗", "All-time repetitions", "rgba(56,217,245,.13)", "rgba(56,217,245,.15)"),
        ("Total Workouts", f"{total_workouts:,}", "✦", "Sessions completed", "rgba(139,124,255,.16)", "rgba(139,124,255,.16)"),
        ("Time Trained", format_duration(total_duration), "◷", "Total training time", "rgba(74,222,162,.14)", "rgba(74,222,162,.14)"),
        ("Avg. Reps / Min", f"{avg_reps:.1f}", "⚡", "Overall workout pace", "rgba(255,184,107,.15)", "rgba(255,184,107,.15)"),
    ]

    for col, item in zip(metric_columns, metric_data):
        with col:
            metric_card(*item)

    st.markdown("<div style='height:1.45rem'></div>", unsafe_allow_html=True)

    # Main training studio
    left, right = st.columns([1.72, 0.88], gap="large")

    with left:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        section_heading(
            "Live Training Studio",
            "AI-powered squat detection · Real-time pose tracking",
            "● LIVE READY",
        )

        ctx = webrtc_streamer(
            key="fittrack-live-camera",
            video_processor_factory=SquatProcessor,
            media_stream_constraints={"video": True, "audio": False},
            async_processing=True,
        )

        processor = ctx.video_processor
        stats = processor.get_stats() if processor is not None else {
            "squats": 0,
            "duration": 0,
            "angle": 0,
            "started": False,
            "finished": False,
        }

        if ctx.state.playing and processor is not None and not stats["finished"]:
            st_autorefresh(interval=1000, key="fittrack-live-refresh")

        if processor is None:
            st.markdown(
                """
                <div class="camera-placeholder">
                    <div class="camera-placeholder-icon">📹</div>
                    <div class="camera-placeholder-title">Your camera studio is ready</div>
                    <div class="camera-placeholder-text">
                        Start the camera using the control above. Keep your full body visible
                        so the AI can detect your hip, knee, and ankle positions.
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        section_heading(
            "Session Metrics",
            "Your live workout performance",
            "LIVE DATA",
        )

        live_stat("SQUAT REPETITIONS", f'{stats["squats"]:02d}', "cyan")
        mins, secs = divmod(stats["duration"], 60)
        live_stat("SESSION DURATION", f"{mins:02d}:{secs:02d}", "violet")
        live_stat("CURRENT KNEE ANGLE", f'{stats["angle"]}°', "green")

        if ctx.state.playing and not stats["finished"]:
            st.success("Workout is running. Keep moving!")
        elif stats["finished"]:
            st.success("Workout completed and saved.")
        elif stats["started"]:
            st.warning("Camera stopped. Save this workout using the button below.")
        else:
            st.markdown(
                '<div class="hint">Start your camera to begin a live AI workout session.</div>',
                unsafe_allow_html=True,
            )

        if stats["started"] and not stats["finished"]:
            if st.button("■  Stop & Save Workout", key="stop_workout"):
                workout_data = processor.finish_workout()
                if workout_data:
                    try:
                        workout_id = save_workout_to_db(workout_data)
                        st.success(f"Workout saved successfully · Session #{workout_id}")
                        st.rerun()
                    except Exception as error:
                        st.error(f"Database error: {error}")

        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div style='height:1.45rem'></div>", unsafe_allow_html=True)

    # Lower dashboard row
    chart_col, progress_col = st.columns([1.55, 1], gap="large")

    with chart_col:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        section_heading(
            "Squat Performance",
            "Repetitions across your completed sessions",
        )

        if workouts:
            squat_chart = pd.DataFrame(
                [
                    {"Session": f"#{w.id}", "Squats": int(w.total_squats or 0)}
                    for w in reversed(workouts[-10:])
                ]
            )
            import altair as alt

            vertical_squat_chart = (
                alt.Chart(squat_chart)
                .mark_bar(
                    color="#38D9F5",
                    cornerRadiusTopLeft=6,
                    cornerRadiusTopRight=6,
                    size=34,
                )
                .encode(
                    x=alt.X(
                        "Session:N",
                        title="Workout Session",
                        sort=None,
                        axis=alt.Axis(labelAngle=0, labelColor="#8ea0ba", titleColor="#8ea0ba"),
                    ),
                    y=alt.Y(
                        "Squats:Q",
                        title="Squat Repetitions",
                        axis=alt.Axis(labelColor="#8ea0ba", titleColor="#8ea0ba", gridColor="rgba(148,163,184,0.12)"),
                    ),
                    tooltip=["Session:N", "Squats:Q"],
                )
                .properties(height=270)
                .configure_view(strokeOpacity=0)
                .configure(background="transparent")
            )
            st.altair_chart(
                vertical_squat_chart,
                use_container_width=True,
            )
        else:
            st.markdown(
                '<div class="camera-placeholder" style="min-height:190px;">'
                '<div class="camera-placeholder-icon">📈</div>'
                '<div class="camera-placeholder-title">Your progress will appear here</div>'
                '<div class="camera-placeholder-text">Complete a workout to build your performance chart.</div>'
                '</div>',
                unsafe_allow_html=True,
            )
        st.markdown("</div>", unsafe_allow_html=True)

    with progress_col:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        section_heading("Today's Activity", "Your daily training snapshot")

        daily_goal = 50
        progress = min(today_squats / daily_goal, 1.0)
        st.markdown(
            f"""
            <div style="display:flex;justify-content:space-between;align-items:end;margin:.8rem 0 .35rem;">
                <div>
                    <div style="color:#8ea2bd;font-size:.75rem;">SQUATS COMPLETED</div>
                    <div style="font-family:'Space Grotesk';font-size:2rem;font-weight:700;color:#f2f6ff;">{today_squats}<span style="font-size:.9rem;color:#8295b1;"> / {daily_goal}</span></div>
                </div>
                <div style="color:#38d9f5;font-weight:700;font-size:1.1rem;">{int(progress * 100)}%</div>
            </div>
            <div class="progress-track"><div class="progress-fill" style="width:{progress * 100}%;"></div></div>
            <div class="hint">Daily target: {daily_goal} squats</div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("<hr>", unsafe_allow_html=True)
        p1, p2 = st.columns(2)
        p1.metric("Today's sessions", len(today_workouts))
        p2.metric("Today's squats", today_squats)
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div style='height:1.45rem'></div>", unsafe_allow_html=True)

    st.markdown('<div class="panel">', unsafe_allow_html=True)
    section_heading("Recent Workout Sessions", "Your latest saved training activity")
    if workouts:
        recent = pd.DataFrame(
            [
                {
                    "Session": f"#{w.id}",
                    "Date": w.started_at,
                    "Squats": w.total_squats or 0,
                    "Duration": format_duration(w.duration_seconds),
                    "Reps / Min": round(w.average_reps_per_minute or 0, 1),
                }
                for w in workouts[:5]
            ]
        )
        st.dataframe(recent, use_container_width=True, hide_index=True)
    else:
        st.info("No workout sessions yet. Start your first session in the Live Training Studio.")
    st.markdown("</div>", unsafe_allow_html=True)


# =========================================================
# WORKOUT HISTORY PAGE
# =========================================================

elif page == "Workout History":
    page_header(
        "Workout History",
        "Review your completed sessions and track your consistency.",
    )

    h1, h2, h3 = st.columns(3)
    h1.metric("Total Sessions", total_workouts)
    h2.metric("Total Squats", total_squats)
    h3.metric("Time Trained", format_duration(total_duration))

    st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    section_heading("All Workout Sessions", "Your saved workout records from SQLite")

    if workouts:
        history = pd.DataFrame(
            [
                {
                    "Session ID": w.id,
                    "Started At": w.started_at,
                    "Ended At": w.ended_at,
                    "Total Squats": w.total_squats or 0,
                    "Duration (sec)": w.duration_seconds or 0,
                    "Average Reps / Min": round(w.average_reps_per_minute or 0, 2),
                }
                for w in workouts
            ]
        )
        st.dataframe(history, use_container_width=True, hide_index=True)
    else:
        st.info("No workout history available yet.")
    st.markdown("</div>", unsafe_allow_html=True)


# =========================================================
# ANALYTICS PAGE
# =========================================================

elif page == "Analytics":
    page_header(
        "Performance Analytics",
        "Understand your training volume, pace, and progress over time.",
    )

    a1, a2, a3 = st.columns(3)
    a1.metric("Total Squats", total_squats)
    a2.metric("Completed Workouts", total_workouts)
    a3.metric("Average Reps / Min", round(avg_reps, 2))

    st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)

    if workouts:
        squat_data = pd.DataFrame(
            [
                {"Session": f"#{w.id}", "Squats": int(w.total_squats or 0)}
                for w in reversed(workouts)
            ]
        )
        duration_data = pd.DataFrame(
            [
                {
                    "Session": f"#{w.id}",
                    "Minutes": round((w.duration_seconds or 0) / 60, 2),
                }
                for w in reversed(workouts)
            ]
        )
        pace_data = pd.DataFrame(
            [
                {
                    "Session": f"#{w.id}",
                    "Reps / Min": round(w.average_reps_per_minute or 0, 2),
                }
                for w in reversed(workouts)
            ]
        )

        c1, c2 = st.columns(2, gap="large")
        with c1:
            st.markdown('<div class="panel">', unsafe_allow_html=True)
            section_heading("Squat Progress", "Repetitions per workout")
            st.line_chart(
                squat_data,
                x="Session",
                y="Squats",
                color="#8B7CFF",
                height=280,
                use_container_width=True,
            )
            st.markdown("</div>", unsafe_allow_html=True)

        with c2:
            st.markdown('<div class="panel">', unsafe_allow_html=True)
            section_heading("Workout Duration", "Minutes spent in each session")
            st.bar_chart(
                duration_data,
                x="Session",
                y="Minutes",
                color="#38D9F5",
                height=280,
                use_container_width=True,
            )
            st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        section_heading("Workout Pace", "Average repetitions completed per minute")
        st.area_chart(
            pace_data,
            x="Session",
            y="Reps / Min",
            color="#4ADEA2",
            height=250,
            use_container_width=True,
        )
        st.markdown("</div>", unsafe_allow_html=True)
    else:
        st.info("Complete your first workout to unlock your performance analytics.")
