"""
YouTube Strategy Dashboard
Streamlit app that displays YouTube channel metrics from Google Sheets
"""

import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime

# Page config
st.set_page_config(
    page_title="YouTube Strategy Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS
st.markdown("""
<style>
    .stApp {
        background-color: #0f0f0f;
    }
    h1, h2, h3 {
        color: #fff !important;
    }
    .stMetric label {
        color: #888 !important;
    }
    .stMetric [data-testid="stMetricValue"] {
        color: #fff !important;
    }
    .video-card {
        background: #1a1a1a;
        border: 1px solid #333;
        border-radius: 8px;
        padding: 12px;
        margin-bottom: 8px;
    }
</style>
""", unsafe_allow_html=True)

# Google Sheet URLs - specify gid for each tab
SHEET_ID = "1B_JLv2hwTX3icWCwyb0S_keAKpsEFUUk5OqXnCQom8o"
OVERVIEW_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&sheet=overview"
VIDEOS_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&sheet=Videos"

@st.cache_data(ttl=300)
def load_overview():
    """Load overview data from Google Sheets"""
    try:
        df = pd.read_csv(OVERVIEW_URL)
        # Clean column names
        df.columns = df.columns.str.strip()
        if 'Date' in df.columns:
            df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
        return df.sort_values('Date', ascending=False) if 'Date' in df.columns else df
    except Exception as e:
        st.error(f"Failed to load overview data: {e}")
        return pd.DataFrame()

@st.cache_data(ttl=300)
def load_videos():
    """Load video data from Google Sheets"""
    try:
        df = pd.read_csv(VIDEOS_URL)
        df.columns = df.columns.str.strip()
        return df.sort_values('Views', ascending=False) if 'Views' in df.columns else df
    except Exception as e:
        st.error(f"Failed to load video data: {e}")
        return pd.DataFrame()

# Header
st.title("YouTube Strategy Dashboard")

# Tab selection
tab1, tab2 = st.tabs(["Overview", "Videos"])

with tab1:
    df = load_overview()

    if df.empty:
        st.warning("No overview data yet. Make sure the Google Sheet is shared publicly and run the workflow.")
        st.info("Sheet URL: https://docs.google.com/spreadsheets/d/1B_JLv2hwTX3icWCwyb0S_keAKpsEFUUk5OqXnCQom8o")
    else:
        # Get latest row
        latest = df.iloc[0]

        st.caption(f"Last updated: {latest.get('Date', 'N/A')}")

        # Top metrics row
        col1, col2, col3, col4, col5 = st.columns(5)

        with col1:
            val = latest.get('Subscribers', 0)
            st.metric(label="Subscribers", value=f"{int(val):,}" if pd.notna(val) else "N/A")

        with col2:
            val = latest.get('Total_Views', 0)
            st.metric(label="Total Views", value=f"{int(val):,}" if pd.notna(val) else "N/A")

        with col3:
            val = latest.get('Video_Count', 0)
            st.metric(label="Videos", value=int(val) if pd.notna(val) else "N/A")

        with col4:
            val = latest.get('Avg_Views', 0)
            st.metric(label="Avg Views", value=f"{int(val):,}" if pd.notna(val) else "N/A")

        with col5:
            health = latest.get('Health_Score', 0)
            if pd.notna(health):
                color = "🟢" if health >= 70 else "🟡" if health >= 40 else "🔴"
                st.metric(label="Health Score", value=f"{color} {int(health)}%")
            else:
                st.metric(label="Health Score", value="N/A")

        st.divider()

        # Content Pillars
        st.subheader("Content Pillar Distribution")
        col1, col2, col3 = st.columns(3)

        with col1:
            val = latest.get('Sovereignty_Pct', 0)
            st.markdown(f"""
            <div style="background: linear-gradient(135deg, #1a3a2a 0%, #0d1f15 100%);
                        border-radius: 12px; padding: 20px; text-align: center;">
                <div style="font-size: 32px; font-weight: 700; color: #4ade80;">{int(val) if pd.notna(val) else 0}%</div>
                <div style="color: #888; margin-top: 5px;">Sovereignty</div>
            </div>
            """, unsafe_allow_html=True)

        with col2:
            val = latest.get('Vocation_Pct', 0)
            st.markdown(f"""
            <div style="background: linear-gradient(135deg, #1a2a3a 0%, #0d1520 100%);
                        border-radius: 12px; padding: 20px; text-align: center;">
                <div style="font-size: 32px; font-weight: 700; color: #60a5fa;">{int(val) if pd.notna(val) else 0}%</div>
                <div style="color: #888; margin-top: 5px;">Vocation</div>
            </div>
            """, unsafe_allow_html=True)

        with col3:
            val = latest.get('Community_Pct', 0)
            st.markdown(f"""
            <div style="background: linear-gradient(135deg, #2a1a3a 0%, #150d1f 100%);
                        border-radius: 12px; padding: 20px; text-align: center;">
                <div style="font-size: 32px; font-weight: 700; color: #c084fc;">{int(val) if pd.notna(val) else 0}%</div>
                <div style="color: #888; margin-top: 5px;">Community</div>
            </div>
            """, unsafe_allow_html=True)

        st.divider()

        # Action items
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Red Flags")
            red_flags = latest.get('Red_Flags', 'None')
            if pd.notna(red_flags) and red_flags != 'None':
                for flag in str(red_flags).split(';'):
                    if flag.strip():
                        st.error(flag.strip())
            else:
                st.success("No red flags - channel is on track!")

        with col2:
            st.subheader("Top Action Item")
            action = latest.get('Top_Action', '')
            if pd.notna(action) and action:
                st.info(action)
            else:
                st.write("No action items")

        # Insights
        st.subheader("Latest Insights")
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**Top Performing Video**")
            top_video = latest.get('Top_Video', 'N/A')
            st.write(f"🏆 {top_video if pd.notna(top_video) else 'N/A'}")

        with col2:
            st.markdown("**Suggested Next Video**")
            next_idea = latest.get('Next_Video_Idea', 'N/A')
            st.write(f"🎬 {next_idea if pd.notna(next_idea) else 'N/A'}")

        # Raw data
        with st.expander("Raw Overview Data"):
            st.dataframe(df, use_container_width=True)

with tab2:
    videos_df = load_videos()

    if videos_df.empty:
        st.warning("No video data yet. Run the workflow to populate video data.")
    else:
        st.subheader(f"All Videos ({len(videos_df)} total)")

        # Summary metrics
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Views", f"{videos_df['Views'].sum():,}" if 'Views' in videos_df.columns else "N/A")
        with col2:
            st.metric("Total Likes", f"{videos_df['Likes'].sum():,}" if 'Likes' in videos_df.columns else "N/A")
        with col3:
            st.metric("Total Comments", f"{videos_df['Comments'].sum():,}" if 'Comments' in videos_df.columns else "N/A")
        with col4:
            avg_eng = videos_df['Engagement_Rate'].mean() if 'Engagement_Rate' in videos_df.columns else 0
            st.metric("Avg Engagement", f"{avg_eng:.2f}%")

        st.divider()

        # Video list
        for _, video in videos_df.iterrows():
            with st.container():
                col1, col2 = st.columns([3, 1])
                with col1:
                    title = video.get('Title', 'Untitled')
                    url = video.get('URL', '#')
                    st.markdown(f"**[{title}]({url})**")
                    st.caption(f"Published: {video.get('Published', 'N/A')}")
                with col2:
                    st.write(f"👁 {video.get('Views', 0):,}")
                    st.write(f"👍 {video.get('Likes', 0)} | 💬 {video.get('Comments', 0)}")
                st.divider()

        # Raw data
        with st.expander("Raw Video Data"):
            st.dataframe(videos_df, use_container_width=True)

# Footer
st.caption("Dashboard powered by YouTube Strategy Report System")
