
import json
import uuid
import pandas as pd
import plotly.express as px
from pathlib import Path
from src.perception.frame_annotator import annotate_frame
import streamlit as st
import pandas as pd

from src.memory.database import (
    get_connection,
    get_database_stats,
    initialize_database,
)
from src.memory.search import (
    search_frames,
    get_object_summary,
    get_tracking_summary
)
from src.ingestion.video_pipeline import process_video
from src.ingestion.telemetry_simulator import generate_telemetry
from src.alerts.rule_engine import evaluate_telemetry
from src.agent.analyst import run_analyst


ROOT = Path(__file__).resolve().parent
VIDEO_DIR = ROOT / "data" / "videos"
TELEMETRY_DIR = ROOT / "data" / "telemetry"
ALERT_FILE = TELEMETRY_DIR / "alerts.json"

VIDEO_DIR.mkdir(parents=True, exist_ok=True)
TELEMETRY_DIR.mkdir(parents=True, exist_ok=True)
# Initialize database tables on app startup
initialize_database()



st.set_page_config(
    page_title="AeroSentinel | Drone Security Analyst",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------
# AEROSENTINEL GLOBAL DESIGN SYSTEM
# --------------------------------------------------

st.markdown("""
<style>

/* Main application */
.stApp {
    background: #0B1422;
    color: #E6EDF5;
}

/* Main content spacing */
.block-container {
    max-width: 1600px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* Sidebar background */
[data-testid="stSidebar"] {
    background: #0E1A2B;
    border-right: 1px solid #24364B;
}

[data-testid="stSidebar"] > div:first-child {
    padding: 1.5rem 1rem;
}

/* Sidebar typography */
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label {
    color: #B8C7D8;
}

/* Sidebar navigation */
[data-testid="stSidebar"] div[role="radiogroup"] {
    gap: 7px;
}

[data-testid="stSidebar"] div[role="radiogroup"] > label {
    background: transparent;
    border: 1px solid transparent;
    border-radius: 9px;
    padding: 10px 12px;
    transition: all 0.2s ease;
}

[data-testid="stSidebar"] div[role="radiogroup"] > label:hover {
    background: #192B40;
    border-color: #2A4059;
}

/* Selected navigation item */
[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) {
    background: #19334B;
    border: 1px solid #28617A;
}

[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) p {
    color: #55D5ED !important;
    font-weight: 700;
}

/* Hide radio circles for cleaner navigation */
[data-testid="stSidebar"] div[role="radiogroup"] input {
    accent-color: #25B8D5;
}

/* Main headings */
h1, h2, h3 {
    color: #F1F6FC !important;
    letter-spacing: -0.4px;
}

h1 {
    font-weight: 750 !important;
}

/* Supporting text */
[data-testid="stCaptionContainer"] {
    color: #91A5BA;
}

/* Dividers */
hr {
    border-color: #263A50 !important;
}

/* Buttons */
.stButton > button {
    background: #153A52;
    color: #E9F8FC;
    border: 1px solid #28718B;
    border-radius: 8px;
    font-weight: 600;
    transition: all 0.2s ease;
}

.stButton > button:hover {
    background: #1D526D;
    color: white;
    border-color: #55C7E8;
}

/* Inputs */
.stTextInput input,
.stTextArea textarea,
.stNumberInput input,
.stSelectbox div[data-baseweb="select"] {
    background: #14243A;
    color: #E6EDF5;
    border-color: #30465F;
    border-radius: 8px;
}

/* Expanders */
[data-testid="stExpander"] {
    background: #111F31;
    border: 1px solid #293D54;
    border-radius: 10px;
}

/* Dataframes */
[data-testid="stDataFrame"] {
    border: 1px solid #293D54;
    border-radius: 9px;
}

/* Sidebar branding */
.as-brand {
    padding: 8px 4px 20px 4px;
}

.as-brand-row {
    display: flex;
    align-items: center;
    gap: 11px;
}

.as-brand-icon {
    width: 42px;
    height: 42px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: #183B54;
    border: 1px solid #28617A;
    border-radius: 12px;
    color: #55D5ED;
    font-size: 21px;
    font-weight: 800;
}

.as-brand-name {
    color: #F2F7FC;
    font-size: 21px;
    font-weight: 800;
    letter-spacing: -0.6px;
}

.as-brand-tag {
    color: #8EA5BA;
    font-size: 10px;
    letter-spacing: 1.5px;
    margin-top: 4px;
}

.as-section-label {
    color: #6F899F;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 1.7px;
    margin: 12px 0 9px 5px;
}

.as-sidebar-footer {
    background: #14243A;
    border: 1px solid #293D54;
    border-radius: 10px;
    padding: 12px;
    margin-top: 22px;
}

.as-footer-title {
    color: #D9E7F3;
    font-size: 12px;
    font-weight: 700;
}

.as-footer-sub {
    color: #8299AF;
    font-size: 10px;
    margin-top: 5px;
}

/* Responsive adjustments */
@media (max-width: 768px) {
    .block-container {
        padding-left: 1rem;
        padding-right: 1rem;
    }
}

</style>
""", unsafe_allow_html=True)



def load_json(path):
    if not path.exists():
        return []

    try:
        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        if isinstance(data, dict):
            return data.get("alerts", data.get("records", []))

        return data if isinstance(data, list) else []

    except (json.JSONDecodeError, OSError):
        return []


def get_videos():
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT
                video_id,
                source_video,
                duration_seconds,
                sampling_interval_seconds,
                total_frames,
                created_at
            FROM videos
            ORDER BY created_at DESC
            """
        ).fetchall()

    return [dict(row) for row in rows]


def get_all_frames():
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT
                f.frame_id,
                f.video_id,
                f.frame_number,
                f.timestamp,
                f.timestamp_seconds,
                f.image_path,
                COUNT(d.id) AS detection_count
            FROM frames f
            LEFT JOIN detections d ON d.frame_id = f.frame_id
            GROUP BY f.frame_id
            ORDER BY f.timestamp_seconds
            """
        ).fetchall()

    return [dict(row) for row in rows]


def initialize_session():
    if "analyst_session_id" not in st.session_state:
        st.session_state.analyst_session_id = str(uuid.uuid4())

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []


initialize_session()


# Sidebar

# --------------------------------------------------
# AEROSENTINEL CUSTOM SIDEBAR
# --------------------------------------------------

st.sidebar.markdown("""
<div class="as-brand">
    <div class="as-brand-row">
        <div class="as-brand-icon">A</div>
        <div>
            <div class="as-brand-name">AeroSentinel</div>
            <div class="as-brand-tag">DRONE SECURITY INTELLIGENCE</div>
        </div>
    </div>
</div>
<div class="as-section-label">WORKSPACE NAVIGATION</div>
""", unsafe_allow_html=True)

nav_display = {
    "Mission Control": "◈   Mission Control",
    "Video Analysis": "▣   Video Analysis",
    "Telemetry": "⌁   Telemetry",
    "Security Alerts": "◉   Security Alerts",
    "Frame Explorer": "▦   Frame Explorer",
    "AI Analyst": "✧   AI Analyst"
}

page = st.sidebar.radio(
    "Navigation",
    options=[
        "Mission Control",
        "Video Analysis",
        "Telemetry",
        "Security Alerts",
        "Frame Explorer",
        "AI Analyst"
    ],
    format_func=lambda option: nav_display[option],
    label_visibility="collapsed"
)

st.sidebar.markdown("""
<div class="as-sidebar-footer">
    <div class="as-footer-title">AEROSENTINEL PROTOTYPE</div>
    <div class="as-footer-sub">
        Local video intelligence<br>
        Simulated telemetry<br>
        AI-assisted investigation
    </div>
</div>
""", unsafe_allow_html=True)





# --------------------------------------------------
# MISSION CONTROL
# --------------------------------------------------

if page == "Mission Control":

    # Dashboard-specific styling
    st.markdown("""
    <style>
    [data-testid="stMetric"] {
        background: linear-gradient(145deg, #17283A, #1D3147);
        border: 1px solid #2B455E;
        padding: 20px;
        border-radius: 12px;
    }

    [data-testid="stMetricLabel"] {
        color: #A9BDCE !important;
        font-size: 13px !important;
    }

    [data-testid="stMetricValue"] {
        color: #F2F7FC !important;
        font-weight: 700;
    }

    .mission-eyebrow {
        color: #55C7E8;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 2px;
        margin-bottom: 5px;
    }

    .mission-subtitle {
        color: #9AABBC;
        font-size: 14px;
        margin-bottom: 22px;
    }

    .status-panel {
        background: #17283A;
        border: 1px solid #2B455E;
        border-radius: 10px;
        padding: 13px 16px;
        margin-bottom: 20px;
    }

    .status-label {
        color: #8FA5B8;
        font-size: 11px;
        letter-spacing: 1px;
    }

    .status-value {
        color: #DDEAF5;
        font-size: 13px;
        font-weight: 600;
        margin-top: 4px;
    }
    </style>
    """, unsafe_allow_html=True)

    # Load dashboard data
    stats = get_database_stats()
    alerts = load_json(ALERT_FILE)
    telemetry = load_json(TELEMETRY_DIR / "telemetry.json")
    videos = get_videos()
    object_data = get_object_summary()

    # Dashboard header
    st.markdown(
        '<div class="mission-eyebrow">'
        'AEROSENTINEL / SECURITY OPERATIONS'
        '</div>',
        unsafe_allow_html=True
    )

    st.title("Mission Control")

    st.markdown(
        '<div class="mission-subtitle">'
        'Real-time overview of indexed video intelligence, '
        'detected objects and security events.'
        '</div>',
        unsafe_allow_html=True
    )

    # Operational status panels
    status1, status2, status3 = st.columns(3)

    with status1:
        st.markdown("""
        <div class="status-panel">
            <div class="status-label">VIDEO INTELLIGENCE</div>
            <div class="status-value">● Local processing</div>
        </div>
        """, unsafe_allow_html=True)

    with status2:
        st.markdown("""
        <div class="status-panel">
            <div class="status-label">TELEMETRY SOURCE</div>
            <div class="status-value">● Simulated data</div>
        </div>
        """, unsafe_allow_html=True)

    with status3:
        st.markdown("""
        <div class="status-panel">
            <div class="status-label">AI ANALYST</div>
            <div class="status-value">● Tool-enabled analysis</div>
        </div>
        """, unsafe_allow_html=True)

    # Operational metrics
    st.subheader("Operational Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Videos Indexed", stats.get("videos", 0))
    col2.metric("Frames Indexed", stats.get("frames", 0))
    col3.metric("Object Detections", stats.get("detections", 0))
    col4.metric("Generated Alerts", len(alerts))

    st.divider()

    # Detection analytics and security alerts
    left, right = st.columns([1.15, 0.85], gap="large")

    with left:

        st.subheader("Detection Intelligence")

        if object_data:

            df = pd.DataFrame(object_data)

            if "total_detections" in df.columns:

                df = df.sort_values(
                    "total_detections",
                    ascending=False
                )

                # Interactive Plotly chart
                fig = px.bar(
                    df,
                    x="label",
                    y="total_detections",
                    text="total_detections",
                    labels={
                        "label": "Detected Object",
                        "total_detections": "Detections"
                    }
                )

                fig.update_traces(
                    marker_color="#25B8D5",
                    marker_line_color="#55D5ED",
                    marker_line_width=1,
                    textposition="outside",
                    textfont=dict(
                        color="#E6EDF5",
                        size=12
                    ),
                    hovertemplate=(
                        "<b>%{x}</b><br>"
                        "Detections: %{y}"
                        "<extra></extra>"
                    )
                )

                fig.update_layout(
                    template="plotly_dark",
                    height=350,
                    margin=dict(
                        l=15,
                        r=15,
                        t=25,
                        b=15
                    ),
                    paper_bgcolor="#0B1422",
                    plot_bgcolor="#0B1422",
                    font=dict(
                        family="Arial",
                        color="#C6D5E4",
                        size=12
                    ),
                    showlegend=False,
                    xaxis=dict(
                        title=None,
                        showgrid=False,
                        tickfont=dict(size=12)
                    ),
                    yaxis=dict(
                        title=None,
                        gridcolor="#263A50",
                        zeroline=False
                    )
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True,
                    config={"displayModeBar": False}
                )

                with st.expander("View detection statistics"):
                    st.dataframe(
                        df,
                        use_container_width=True,
                        hide_index=True
                    )

            else:
                st.info(
                    "Detection statistics are not available "
                    "for the indexed data."
                )

        else:
            st.info(
                "No object detections available. "
                "Process a video to populate detection analytics."
            )


    with right:

        st.subheader("Recent Security Alerts")

        if alerts:

            severity_colors = {
                "HIGH": "red",
                "MEDIUM": "orange",
                "LOW": "green"
            }

            for alert in alerts[-5:][::-1]:

                severity = str(
                    alert.get("severity", "UNKNOWN")
                ).upper()

                alert_type = str(
                    alert.get("alert_type", "Security Event")
                ).replace("_", " ")

                color = severity_colors.get(
                    severity,
                    "gray"
                )

                with st.expander(
                    f"{severity}  ·  {alert_type}",
                    expanded=False
                ):

                    st.markdown(
                        f"**:{color}[{severity}]**"
                    )

                    st.write(
                        alert.get(
                            "message",
                            "No additional details."
                        )
                    )

                    if alert.get("timestamp"):
                        st.caption(
                            f"Timestamp: {alert['timestamp']}"
                        )

                    if alert.get("zone"):
                        st.caption(
                            f"Location: {alert['zone']}"
                        )

                    if alert.get("recommendation"):
                        st.info(
                            alert["recommendation"],
                            icon="🛡️"
                        )

        else:
            st.success("No security alerts currently recorded.")


    # System information
    st.divider()

    st.subheader("System Information")

    info1, info2, info3 = st.columns(3)

    info1.metric("Telemetry Records", len(telemetry))
    info2.metric("Available Videos", len(videos))
    info3.metric("Indexed Object Classes", len(object_data))

    st.caption(
        "AeroSentinel prototype · Local video processing · "
        "Simulated telemetry · AI-assisted security analysis"
    )

# Video Analysis
elif page == "Video Analysis":

    st.title("Video Analysis")
    st.caption("Upload a drone video and run frame extraction and YOLO detection")

    uploaded_file = st.file_uploader(
        "Upload a video",
        type=["mp4", "avi", "mov", "mkv"]
    )

    interval = st.number_input(
        "Frame sampling interval (seconds)",
        min_value=0.5,
        max_value=30.0,
        value=2.0,
        step=0.5
    )

    confidence = st.slider(
        "Detection confidence threshold",
        min_value=0.1,
        max_value=0.9,
        value=0.35,
        step=0.05
    )

    if uploaded_file and st.button("Process Video", type="primary"):

        safe_name = Path(uploaded_file.name).name
        video_path = VIDEO_DIR / safe_name

        with video_path.open("wb") as file:
            file.write(uploaded_file.getbuffer())

        try:
            with st.spinner("Extracting frames and running object detection..."):
                result = process_video(
                    video_path=str(video_path),
                    interval_seconds=interval,
                    confidence=confidence
                )

            st.success("Video processing completed.")

            a, b, c = st.columns(3)
            a.metric("Frames", result["total_analyzed_frames"])
            b.metric("Detections", result["total_detections"])
            c.metric("Object Classes", len(result["object_counts"]))

            st.json(result["object_counts"])

        except Exception as error:
            st.error(f"Video processing failed: {error}")

    st.divider()
    st.subheader("Previously Indexed Videos")

    videos = get_videos()

    if videos:
        st.dataframe(pd.DataFrame(videos), use_container_width=True)
    else:
        st.info("Upload a video to begin analysis.")



# Telemetry
elif page == "Telemetry":

    st.title("Drone Telemetry")
    st.caption(
        "Monitor simulated flight activity, battery health "
        "and movement metrics."
    )

    telemetry = load_json(
        TELEMETRY_DIR / "telemetry.json"
    )

    if st.button("Generate Simulated Telemetry", type="primary"):

        with st.spinner("Generating telemetry records..."):

            telemetry = generate_telemetry(
                records=30,
                interval_seconds=10
            )

            alerts = evaluate_telemetry(telemetry)

            with ALERT_FILE.open("w", encoding="utf-8") as file:
                json.dump(alerts, file, indent=4)

        st.success(
            f"Generated {len(telemetry)} telemetry records "
            f"and {len(alerts)} alerts."
        )

    if telemetry:

        df = pd.DataFrame(telemetry)

        if "timestamp" in df.columns:
            df = df.sort_values("timestamp")

        latest = df.iloc[-1]

        st.subheader("Current Flight Snapshot")

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "Battery",
            f"{latest.get('battery_percent', 0):.1f}%"
        )

        c2.metric(
            "Speed",
            f"{latest.get('speed_mps', 0):.2f} m/s"
        )

        c3.metric(
            "Altitude",
            f"{latest.get('altitude_m', 0):.1f} m"
        )

        c4.metric(
            "Current Zone",
            str(latest.get("zone", "Unknown"))
        )

        st.divider()

        st.subheader("Flight Performance")

        left, right = st.columns(2)

        with left:

            if "battery_percent" in df.columns:

                st.markdown("**Battery Level**")

                st.line_chart(
                    df.set_index("elapsed_seconds")[
                    ["battery_percent"]
                    ],
                    height=280
                )

        with right:

            if "speed_mps" in df.columns:

                st.markdown("**Drone Speed**")

                st.line_chart(
                    df.set_index("elapsed_seconds")[
                    ["battery_percent"]
                    ],
                    height=280
                )

        if "altitude_m" in df.columns:

            st.markdown("**Flight Altitude**")

            st.line_chart(
                df.set_index("elapsed_seconds")[
                ["battery_percent"]
                ],
                height=250
            )

        if "zone" in df.columns:

            st.subheader("Zone Activity")

            zone_counts = (
                df["zone"]
                .value_counts()
                .rename_axis("Zone")
                .reset_index(name="Records")
            )

            st.bar_chart(
                zone_counts.set_index("Zone")
            )

        st.divider()

        st.subheader("Telemetry Records")

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "No telemetry available. Generate simulated telemetry "
            "to view flight activity."
        )


# Security Alerts
elif page == "Security Alerts":

    st.title("Security Operations Center")
    st.caption(
        "Review detected security events, assess severity "
        "and inspect recommended actions."
    )

    alerts = load_json(ALERT_FILE)

    if alerts:

        high_count = sum(
            1 for item in alerts
            if item.get("severity", "").upper() == "HIGH"
        )

        medium_count = sum(
            1 for item in alerts
            if item.get("severity", "").upper() == "MEDIUM"
        )

        low_count = sum(
            1 for item in alerts
            if item.get("severity", "").upper() == "LOW"
        )

        st.subheader("Alert Overview")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Alerts", len(alerts))
        col2.metric("High Priority", high_count)
        col3.metric("Medium Priority", medium_count)
        col4.metric("Low Priority", low_count)

        st.divider()

        st.subheader("Security Event Log")

        severity_filter = st.selectbox(
            "Filter alerts by severity",
            ["ALL", "HIGH", "MEDIUM", "LOW"]
        )

        filtered = [
            item for item in alerts
            if severity_filter == "ALL"
            or item.get("severity", "").upper() == severity_filter
        ]

        st.caption(f"Showing {len(filtered)} matching alerts")

        severity_colors = {
            "HIGH": "red",
            "MEDIUM": "orange",
            "LOW": "green"
        }

        for index, alert in enumerate(filtered[::-1]):

            severity = str(
                alert.get("severity", "UNKNOWN")
            ).upper()

            alert_type = str(
                alert.get("alert_type", "Security Event")
            ).replace("_", " ")

            color = severity_colors.get(severity, "gray")

            with st.expander(
                f"{severity}  ·  {alert_type}  ·  "
                f"{alert.get('timestamp', 'Time unavailable')}",
                expanded=False
            ):

                st.markdown(
                    f"**Severity:** :{color}[{severity}]"
                )

                st.write(
                    "**Event:**",
                    alert_type
                )

                st.write(
                    "**Description:**",
                    alert.get("message", "No description available.")
                )

                st.write(
                    "**Timestamp:**",
                    alert.get("timestamp", "Unavailable")
                )

                st.write(
                    "**Zone:**",
                    alert.get("zone", "Unknown")
                )

                if alert.get("recommendation"):

                    st.info(
                        alert["recommendation"],
                        icon="🛡️"
                    )

                with st.expander("Inspect alert evidence"):

                    st.json(
                        alert.get("evidence", {})
                    )

    else:

        st.success("No security alerts currently recorded.")

        st.info(
            "Generate simulated telemetry from the Telemetry page "
            "to test the security rule engine."
        )


# Frame Explorer
elif page == "Frame Explorer":

    st.title("Frame Explorer")
    st.caption(
        "Search indexed frames, inspect detection evidence "
        "and explore persistent object tracking."
    )

    # Tracking overview
    st.subheader("Object Tracking Overview")

    tracking_data = get_tracking_summary()
    tracked_objects = tracking_data["tracked_objects"]

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Unique Tracked Objects",
        tracking_data["unique_tracked_objects"]
    )

    col2.metric(
        "Indexed Frames",
        tracking_data["total_indexed_frames"]
    )

    col3.metric(
        "Tracked Detections",
        sum(item["appearances"] for item in tracked_objects)
    )

    if tracked_objects:

        tracking_df = pd.DataFrame(tracked_objects).rename(
            columns={
                "label": "Object",
                "track_id": "Tracking ID",
                "appearances": "Frames Appeared",
                "average_confidence": "Average Confidence"
            }
        )

        st.dataframe(
            tracking_df,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No tracked objects available yet.")

    # Detection timeline
    st.subheader("Detection Activity Timeline")

    timeline_frames = get_all_frames()

    if timeline_frames:

        timeline_df = pd.DataFrame(timeline_frames)

        fig = px.line(
            timeline_df,
            x="frame_number",
            y="detection_count",
            color="video_id",
            markers=True,
            labels={
                "frame_number": "Frame Number",
                "detection_count": "Detections",
                "video_id": "Video"
            }
        )

        fig.update_layout(
            template="plotly_dark",
            height=350,
            paper_bgcolor="#0B1422",
            plot_bgcolor="#0B1422",
            margin=dict(l=15, r=15, t=25, b=15),
            font=dict(color="#C6D5E4"),
            legend_title_text="Indexed Video"
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={"displayModeBar": False}
        )

    else:
        st.info("Process a video to view detection activity.")

    st.divider()

    # Frame search
    st.subheader("Search Indexed Frames")

    label = st.text_input(
        "Filter by detected object",
        placeholder="Example: person, bus"
    )

    limit = st.slider(
        "Maximum results",
        min_value=5,
        max_value=100,
        value=50
    )

    if st.button("Search Frames"):

        results = search_frames(
            label=label.strip() or None,
            limit=limit
        )

        if results:

            st.success(
                f"Retrieved {len(results)} detection records."
            )

            # Hide internal paths from the search table
            results_df = pd.DataFrame(results)

            display_df = results_df.drop(
                columns=["image_path"],
                errors="ignore"
            )

            st.dataframe(
                display_df,
                use_container_width=True,
                hide_index=True
            )

            # Group detections by frame
            grouped_frames = {}

            for item in results:

                frame_id = item["frame_id"]

                if frame_id not in grouped_frames:

                    grouped_frames[frame_id] = {
                        "item": item,
                        "detections": [],
                        "annotation_detections": []
                    }

                if item["label"]:

                    track_id = item.get("track_id")

                    detection_text = (
                        f"{item['label']} "
                        f"(ID: {track_id if track_id is not None else 'N/A'}, "
                        f"Confidence: {item['confidence']:.2f})"
                    )

                    grouped_frames[frame_id]["detections"].append(
                        detection_text
                    )

                    # Store bounding-box information
                    grouped_frames[frame_id][
                        "annotation_detections"
                    ].append({
                        "label": item["label"],
                        "confidence": item["confidence"],
                        "track_id": track_id,
                        "bbox": [
                            item["x1"],
                            item["y1"],
                            item["x2"],
                            item["y2"]
                        ]
                    })

            # Display annotated frame evidence
            st.subheader("Frame Evidence")

            for frame_data in grouped_frames.values():

                item = frame_data["item"]

                image_path = Path(item["image_path"])

                if not image_path.is_absolute():
                    image_path = ROOT / image_path

                with st.container(border=True):

                    st.write(
                        f"**Frame:** {item['frame_number']} | "
                        f"**Timestamp:** {item['timestamp']}"
                    )

                    st.caption(
                        "Detections: "
                        + ", ".join(frame_data["detections"])
                    )

                    if image_path.is_file():

                        try:

                            annotated_path = annotate_frame(
                                image_path=str(image_path),
                                detections=frame_data[
                                    "annotation_detections"
                                ]
                            )

                            st.image(
                                annotated_path,
                                caption=(
                                    f"Annotated Frame "
                                    f"{item['frame_number']} "
                                    f"at {item['timestamp']}"
                                ),
                                width=600
                            )

                        except Exception as error:

                            st.warning(
                                f"Annotation failed: {error}. "
                                "Displaying original frame instead."
                            )

                            st.image(
                                str(image_path),
                                caption=(
                                    f"Original frame at "
                                    f"{item['timestamp']}"
                                ),
                                width=600
                            )

                    else:

                        st.error(
                            f"Image file not found: {image_path}"
                        )

        else:

            st.warning("No matching frame records found.")

    st.divider()

    # Complete indexed frame overview
    st.subheader("Indexed Frame Overview")

    all_frames = get_all_frames()

    if all_frames:

        overview_df = pd.DataFrame(all_frames).drop(
            columns=["image_path"],
            errors="ignore"
        )

        st.dataframe(
            overview_df,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No indexed frames found.")





# AI Analyst
elif page == "AI Analyst":

    st.title("AeroSentinel AI Analyst")
    st.caption("Ask questions about indexed video, telemetry and security events")

    st.info(
        "The analyst uses Groq tool calling and retrieves "
        "evidence from the project's local database."
    )

    if st.button("Clear Conversation"):
        st.session_state.chat_history = []
        st.session_state.analyst_session_id = str(uuid.uuid4())
        st.rerun()

    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

            if message.get("tools"):
                with st.expander("Tool execution details"):
                    st.json(message["tools"])

    question = st.chat_input("Ask AeroSentinel a question...")

    if question:
        st.session_state.chat_history.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):
            with st.spinner("Analyzing evidence and retrieving data..."):

                try:
                    result = run_analyst(
                        question=question,
                        session_id=st.session_state.analyst_session_id
                    )

                    answer = result["answer"]
                    st.markdown(answer)

                    if result["tool_activity"]:
                        with st.expander("Tool execution details"):
                            st.json(result["tool_activity"])

                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": answer,
                        "tools": result["tool_activity"]
                    })

                except Exception as error:
                    st.error(f"Analyst request failed: {error}")


st.sidebar.divider()
st.sidebar.caption("AeroSentinel | AI Drone Security Analyst")
