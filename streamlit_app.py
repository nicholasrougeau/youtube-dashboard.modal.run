"""
YouTube Strategy Dashboard
Streamlit app that displays YouTube channel metrics from Google Sheets
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# Page config
st.set_page_config(
    page_title="YouTube Strategy Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for dark theme matching the report style
st.markdown("""
<style>
    .stApp {
        background-color: #0f0f0f;
    }
    .metric-card {
        background: linear-gradient(135deg, #1a3a2a 0%, #0d1f15 100%);
        border: 1px solid #2d5a3d;
        border-radius: 12px;
        padding: 20px;
        text-align: center;
    }
    .metric-value {
        font-size: 36px;
        font-weight: 700;
        color: #fff;
    }
    .metric-label {
        font-size: 14px;
        color: #888;
        margin-top: 5px;
    }
    .health-card {
        background: linear-gradient(135deg, #2a1a3a 0%, #150d1f 100%);
        border: 1px solid #4a2d6a;
        border-radius: 12px;
        padding: 20px;
    }
    .pillar-card {
        background: linear-gradient(135deg, #1a2a3a 0%, #2a1a3a 100%);
        border: 1px solid #3a4a5a;
        border-radius: 12px;
        padding: 20px;
    }
    .action-card {
        background: #1a1a1a;
        border: 1px solid #333;
        border-radius: 12px;
        padding: 20px;
    }
    .red-flag {
        background: linear-gradient(135deg, #3a2a1a 0%, #2a1a0a 100%);
        border: 1px solid #6a4a2a;
        border-radius: 8px;
        padding: 12px;
        color: #f87171;
        margin-bottom: 8px;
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
</style>
""", unsafe_allow_html=True)

# Google Sheet URL (public CSV export)
SHEET_ID = "1B_JLv2hwTX3icWCwyb0S_keAKpsEFUUk5OqXnCQom8o"
SHEET_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv"

@st.cache_data(ttl=300)  # Cache for 5 minutes
def load_data():
    """Load data from Google Sheets"""
    try:
        df = pd.read_csv(SHEET_URL)
        df['Date'] = pd.to_datetime(df['Date'])
        return df.sort_values('Date', ascending=False)
    except Exception as e:
        st.error(f"Failed to load data: {e}")
        return pd.DataFrame()

# Load data
df = load_data()

if df.empty:
    st.warning("No data yet. Run the YouTube Strategy Report workflow to populate data.")
    st.stop()

# Get latest row
latest = df.iloc[0]

# Header
st.title("📊 YouTube Strategy Dashboard")
st.caption(f"Last updated: {latest['Date'].strftime('%B %d, %Y')}")

# Top metrics row
col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric(
        label="Subscribers",
        value=f"{latest['Subscribers']:,}",
        delta=int(latest['Subscribers'] - df.iloc[1]['Subscribers']) if len(df) > 1 else None
    )

with col2:
    st.metric(
        label="Total Views",
        value=f"{latest['Total_Views']:,}",
        delta=int(latest['Total_Views'] - df.iloc[1]['Total_Views']) if len(df) > 1 else None
    )

with col3:
    st.metric(
        label="Videos",
        value=latest['Video_Count'],
        delta=int(latest['Video_Count'] - df.iloc[1]['Video_Count']) if len(df) > 1 else None
    )

with col4:
    st.metric(
        label="Avg Views",
        value=f"{latest['Avg_Views']:,}"
    )

with col5:
    health = latest['Health_Score']
    color = "🟢" if health >= 70 else "🟡" if health >= 40 else "🔴"
    st.metric(
        label="Health Score",
        value=f"{color} {health}%",
        delta=int(latest['Health_Score'] - df.iloc[1]['Health_Score']) if len(df) > 1 else None
    )

st.divider()

# Charts row
col1, col2 = st.columns(2)

with col1:
    st.subheader("📈 Subscriber Growth")
    if len(df) > 1:
        fig = px.line(
            df.sort_values('Date'),
            x='Date',
            y='Subscribers',
            markers=True
        )
        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font_color='#888',
            xaxis=dict(gridcolor='#333'),
            yaxis=dict(gridcolor='#333'),
            showlegend=False
        )
        fig.update_traces(line_color='#4ade80', marker_color='#4ade80')
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Need more data points for trend chart")

with col2:
    st.subheader("💪 Health Score Trend")
    if len(df) > 1:
        fig = px.line(
            df.sort_values('Date'),
            x='Date',
            y='Health_Score',
            markers=True
        )
        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font_color='#888',
            xaxis=dict(gridcolor='#333'),
            yaxis=dict(gridcolor='#333', range=[0, 100]),
            showlegend=False
        )
        fig.update_traces(line_color='#c084fc', marker_color='#c084fc')
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Need more data points for trend chart")

# Content Pillars
st.subheader("🎯 Content Pillar Distribution")
col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(f"""
    <div style="background: linear-gradient(135deg, #1a3a2a 0%, #0d1f15 100%);
                border-radius: 12px; padding: 20px; text-align: center;">
        <div style="font-size: 32px; font-weight: 700; color: #4ade80;">{latest['Sovereignty_Pct']}%</div>
        <div style="color: #888; margin-top: 5px;">Sovereignty</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div style="background: linear-gradient(135deg, #1a2a3a 0%, #0d1520 100%);
                border-radius: 12px; padding: 20px; text-align: center;">
        <div style="font-size: 32px; font-weight: 700; color: #60a5fa;">{latest['Vocation_Pct']}%</div>
        <div style="color: #888; margin-top: 5px;">Vocation</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div style="background: linear-gradient(135deg, #2a1a3a 0%, #150d1f 100%);
                border-radius: 12px; padding: 20px; text-align: center;">
        <div style="font-size: 32px; font-weight: 700; color: #c084fc;">{latest['Community_Pct']}%</div>
        <div style="color: #888; margin-top: 5px;">Community</div>
    </div>
    """, unsafe_allow_html=True)

st.divider()

# Action items and insights
col1, col2 = st.columns(2)

with col1:
    st.subheader("🚨 Red Flags")
    red_flags = latest.get('Red_Flags', 'None')
    if red_flags and red_flags != 'None':
        for flag in str(red_flags).split(';'):
            st.markdown(f"""
            <div class="red-flag">⚠️ {flag.strip()}</div>
            """, unsafe_allow_html=True)
    else:
        st.success("No red flags - channel is on track!")

with col2:
    st.subheader("✅ Top Action Item")
    action = latest.get('Top_Action', '')
    if action:
        st.info(action)
    else:
        st.write("No action items")

# Latest insights
st.subheader("💡 Latest Insights")
col1, col2 = st.columns(2)

with col1:
    st.markdown("**Top Performing Video**")
    top_video = latest.get('Top_Video', 'N/A')
    st.write(f"🏆 {top_video}")

with col2:
    st.markdown("**Suggested Next Video**")
    next_idea = latest.get('Next_Video_Idea', 'N/A')
    st.write(f"🎬 {next_idea}")

# Engagement rate over time
if len(df) > 1:
    st.subheader("📊 Engagement Rate Trend")
    fig = px.bar(
        df.sort_values('Date'),
        x='Date',
        y='Engagement_Rate',
        color='Engagement_Rate',
        color_continuous_scale=['#f87171', '#facc15', '#4ade80']
    )
    fig.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font_color='#888',
        xaxis=dict(gridcolor='#333'),
        yaxis=dict(gridcolor='#333'),
        showlegend=False,
        coloraxis_showscale=False
    )
    st.plotly_chart(fig, use_container_width=True)

# Historical data table
with st.expander("📋 Historical Data"):
    st.dataframe(
        df.style.format({
            'Subscribers': '{:,}',
            'Total_Views': '{:,}',
            'Avg_Views': '{:,}',
            'Health_Score': '{:.0f}%',
            'Engagement_Rate': '{:.2f}%'
        }),
        use_container_width=True
    )

# Footer
st.divider()
st.caption("Dashboard powered by YouTube Strategy Report System • Data refreshes every 5 minutes")
