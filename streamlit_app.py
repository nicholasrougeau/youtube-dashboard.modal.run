"""
YouTube Strategy Dashboard v2
AI-powered insights, not just metrics
"""

import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="YouTube Strategy Advisor",
    page_icon="🎯",
    layout="wide"
)

# Minimal clean CSS
st.markdown("""
<style>
    .main { padding: 1rem 2rem; }
    .insight-card {
        background: #fef3c7;
        border-left: 4px solid #f59e0b;
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
    }
    .diagnosis-good { border-left: 4px solid #10b981; background: #ecfdf5; }
    .diagnosis-weak { border-left: 4px solid #ef4444; background: #fef2f2; }
    .diagnosis-avg { border-left: 4px solid #f59e0b; background: #fffbeb; }
    .metric-box {
        background: #f8fafc;
        padding: 1rem;
        border-radius: 0.5rem;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

# Data sources
SHEET_ID = "1B_JLv2hwTX3icWCwyb0S_keAKpsEFUUk5OqXnCQom8o"
OVERVIEW_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&sheet=overview"
VIDEOS_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&sheet=Videos"
RECS_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&sheet=Recommendations"

@st.cache_data(ttl=300)
def load_data(url):
    try:
        df = pd.read_csv(url)
        df.columns = df.columns.str.strip()
        return df
    except:
        return pd.DataFrame()

# Header
st.title("YouTube Strategy Advisor")
st.caption("AI-powered channel analysis")

# Tabs
tab1, tab2, tab3 = st.tabs(["Overview", "Video Analysis", "Recommendations"])

# ============================================================================
# TAB 1: OVERVIEW
# ============================================================================
with tab1:
    overview_df = load_data(OVERVIEW_URL)

    if overview_df.empty:
        st.warning("No data yet. Run the n8n workflow to generate your first analysis.")
        st.info("Make sure your Google Sheet is shared publicly.")
    else:
        latest = overview_df.iloc[0] if len(overview_df) > 0 else {}

        # Key Insight (most important)
        key_insight = latest.get('Key_Insight', '')
        if key_insight:
            st.markdown(f"""
            <div class="insight-card">
                <strong>KEY INSIGHT</strong><br>
                {key_insight}
            </div>
            """, unsafe_allow_html=True)

        # Health Score
        col1, col2, col3 = st.columns([1, 2, 1])
        with col1:
            score = latest.get('Health_Score', 0)
            if pd.notna(score):
                color = "#10b981" if score >= 70 else "#f59e0b" if score >= 40 else "#ef4444"
                st.markdown(f"""
                <div style="text-align: center; padding: 1rem;">
                    <div style="width: 80px; height: 80px; border-radius: 50%; background: {color};
                                display: inline-flex; align-items: center; justify-content: center;
                                font-size: 28px; font-weight: bold; color: white;">
                        {int(score)}
                    </div>
                    <p style="margin-top: 8px; font-weight: 600;">{latest.get('Health_Label', '')}</p>
                </div>
                """, unsafe_allow_html=True)

        with col2:
            st.subheader("Channel Metrics")
            m1, m2, m3 = st.columns(3)
            with m1:
                subs = latest.get('Subscribers', 0)
                st.metric("Subscribers", f"{int(subs):,}" if pd.notna(subs) else "N/A")
            with m2:
                views = latest.get('Total_Views', 0)
                st.metric("Total Views", f"{int(views):,}" if pd.notna(views) else "N/A")
            with m3:
                vids = latest.get('Video_Count', 0)
                st.metric("Videos", int(vids) if pd.notna(vids) else "N/A")

        st.divider()

        # Pillar Balance
        st.subheader("Content Pillar Balance")
        st.caption("Based on your framework: Sovereignty / Vocation / Community")

        p1, p2, p3 = st.columns(3)
        with p1:
            sov = latest.get('Sovereignty_Pct', 0)
            target = 40  # From framework
            st.metric("Sovereignty", f"{int(sov) if pd.notna(sov) else 0}%", f"{int(sov) - target:+d}% vs target")
            st.progress(min(int(sov) if pd.notna(sov) else 0, 100) / 100)

        with p2:
            voc = latest.get('Vocation_Pct', 0)
            target = 35
            st.metric("Vocation", f"{int(voc) if pd.notna(voc) else 0}%", f"{int(voc) - target:+d}% vs target")
            st.progress(min(int(voc) if pd.notna(voc) else 0, 100) / 100)

        with p3:
            com = latest.get('Community_Pct', 0)
            target = 25
            st.metric("Community", f"{int(com) if pd.notna(com) else 0}%", f"{int(com) - target:+d}% vs target")
            st.progress(min(int(com) if pd.notna(com) else 0, 100) / 100)

        # Historical trend
        if len(overview_df) > 1:
            st.divider()
            st.subheader("Health Score Trend")
            chart_df = overview_df[['Date', 'Health_Score']].dropna()
            if not chart_df.empty:
                chart_df['Date'] = pd.to_datetime(chart_df['Date'])
                st.line_chart(chart_df.set_index('Date')['Health_Score'])

# ============================================================================
# TAB 2: VIDEO ANALYSIS
# ============================================================================
with tab2:
    videos_df = load_data(VIDEOS_URL)

    if videos_df.empty:
        st.warning("No video analysis data yet. Run the workflow to analyze your videos.")
    else:
        st.subheader("Per-Video AI Diagnosis")
        st.caption("Each video analyzed against YouTube best practices")

        # Filter by performance
        perf_filter = st.selectbox(
            "Filter by performance",
            ["All", "Strong", "Average", "Weak"],
            index=0
        )

        filtered_df = videos_df
        if perf_filter != "All" and 'Performance' in videos_df.columns:
            filtered_df = videos_df[videos_df['Performance'].str.lower() == perf_filter.lower()]

        # Display videos
        for _, video in filtered_df.iterrows():
            perf = video.get('Performance', 'average')
            if perf == 'strong':
                card_class = 'diagnosis-good'
                icon = "✅"
            elif perf == 'weak':
                card_class = 'diagnosis-weak'
                icon = "⚠️"
            else:
                card_class = 'diagnosis-avg'
                icon = "📊"

            title = video.get('Title', 'Untitled')
            views = video.get('Views', 0)
            likes = video.get('Likes', 0)
            comments = video.get('Comments', 0)
            like_rate = video.get('Like_Rate', 0)
            comment_rate = video.get('Comment_Rate', 0)
            diagnosis = video.get('Diagnosis', 'No diagnosis available')
            fix = video.get('Fix', '')
            pillar = video.get('Pillar', '')

            st.markdown(f"""
            <div style="padding: 1rem; margin-bottom: 1rem; border-radius: 0.5rem;" class="{card_class}">
                <div style="display: flex; justify-content: space-between; align-items: start;">
                    <div>
                        <strong>{icon} {title[:60]}{'...' if len(str(title)) > 60 else ''}</strong>
                        <span style="background: #e2e8f0; padding: 2px 8px; border-radius: 4px; font-size: 11px; margin-left: 8px;">{pillar}</span>
                    </div>
                    <span style="font-size: 12px; color: #64748b;">{perf.upper()}</span>
                </div>
                <div style="display: flex; gap: 16px; margin: 8px 0; font-size: 13px; color: #64748b;">
                    <span>👁 {int(views):,} views</span>
                    <span>👍 {int(likes):,} ({like_rate:.1f}%)</span>
                    <span>💬 {int(comments):,} ({comment_rate:.2f}%)</span>
                </div>
                <p style="margin: 8px 0 0; font-size: 14px;"><strong>Diagnosis:</strong> {diagnosis}</p>
                {"<p style='margin: 4px 0 0; font-size: 13px; color: #166534;'><strong>Fix:</strong> " + fix + "</p>" if fix else ""}
            </div>
            """, unsafe_allow_html=True)

        # Summary stats
        st.divider()
        st.subheader("Benchmarks vs Your Performance")

        if 'Like_Rate' in videos_df.columns and 'Comment_Rate' in videos_df.columns:
            avg_like = videos_df['Like_Rate'].mean()
            avg_comment = videos_df['Comment_Rate'].mean()
            avg_eng = videos_df['Engagement_Rate'].mean() if 'Engagement_Rate' in videos_df.columns else avg_like + avg_comment

            c1, c2, c3 = st.columns(3)
            with c1:
                benchmark = "3-5%"
                status = "Good" if 3 <= avg_like <= 5 else "Excellent" if avg_like > 5 else "Needs work"
                st.metric("Like Rate", f"{avg_like:.2f}%", f"Benchmark: {benchmark}")
                st.caption(status)

            with c2:
                benchmark = "0.5-1%"
                status = "Good" if 0.5 <= avg_comment <= 1 else "Excellent" if avg_comment > 1 else "Needs CTAs"
                st.metric("Comment Rate", f"{avg_comment:.2f}%", f"Benchmark: {benchmark}")
                st.caption(status)

            with c3:
                benchmark = "4-6%"
                status = "Good" if 4 <= avg_eng <= 6 else "Excellent" if avg_eng > 6 else "Below average"
                st.metric("Engagement Rate", f"{avg_eng:.2f}%", f"Benchmark: {benchmark}")
                st.caption(status)

# ============================================================================
# TAB 3: RECOMMENDATIONS
# ============================================================================
with tab3:
    recs_df = load_data(RECS_URL)

    if recs_df.empty:
        st.warning("No recommendations yet. Run the workflow to get AI-powered suggestions.")
    else:
        st.subheader("Tactical Recommendations")
        st.caption("Prioritized actions to improve your channel")

        # Group by priority
        for priority in ['high', 'medium', 'low']:
            priority_recs = recs_df[recs_df['Priority'].str.lower() == priority] if 'Priority' in recs_df.columns else pd.DataFrame()

            if not priority_recs.empty:
                if priority == 'high':
                    st.markdown("### 🔴 High Priority")
                elif priority == 'medium':
                    st.markdown("### 🟡 Medium Priority")
                else:
                    st.markdown("### 🟢 Low Priority")

                for _, rec in priority_recs.iterrows():
                    category = rec.get('Category', '')
                    issue = rec.get('Issue', '')
                    action = rec.get('Action', '')
                    impact = rec.get('Expected_Impact', '')

                    with st.expander(f"**{category.upper()}**: {action[:60]}{'...' if len(str(action)) > 60 else ''}"):
                        st.markdown(f"**Issue:** {issue}")
                        st.markdown(f"**Action:** {action}")
                        st.markdown(f"**Expected Impact:** {impact}")

        # Weekly goals
        st.divider()
        st.subheader("This Week's Focus")

        # Get from most recent overview
        overview_df = load_data(OVERVIEW_URL)
        if not overview_df.empty:
            latest = overview_df.iloc[0]
            key_insight = latest.get('Key_Insight', '')
            if key_insight:
                st.info(f"**Focus:** {key_insight}")

# Footer
st.divider()
st.caption("YouTube Strategy Advisor | AI-powered analysis")
