import sys
import os
import streamlit as pd_st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Ensure the app can import modules from the src/ folder smoothly
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from database_handler import DatabaseHandler
from virality_engine import ViralityEngine
from recommender import EngagementRecommender

# Initialize core handler classes
db = DatabaseHandler()
v_engine = ViralityEngine()
rec_engine = EngagementRecommender()

# --- STREAMLIT PAGE CONFIGURATION ---
pd_st.set_page_config(page_title="Social Engagement Dashboard", layout="wide", page_icon="📈")

pd_st.title("📊 Data-Driven Social Engagement Analytics Platform")
pd_st.markdown("Replacing intuition with advanced statistical modeling and natural language processing to optimize human connection.")
pd_st.markdown("---")

# --- DATA EXTRACTION LAYER ---
conn = db.get_connection()
posts_df = pd.read_sql("SELECT * FROM content_posts", conn)
comments_df = pd.read_sql("SELECT * FROM post_comments", conn)
conn.close()

if posts_df.empty:
    pd_st.warning("⚠️ No records found in your local MySQL instance. Please run your ingestion pipeline script first.")
else:
    # Compute the Virality metrics on the fly for visualization
    posts_df = v_engine.calculate_viral_metrics(posts_df)
    
    # --- TOP ROW: CORE PERFORMANCE KPI CARDS ---
    col1, col2, col3, col4 = pd_st.columns(4)
    with col1:
        pd_st.metric(label="🎥 Total Analyzed Videos", value=len(posts_df))
    with col2:
        pd_st.metric(label="👁️ Aggregated Channel Views", value=f"{posts_df['views'].sum():,}")
    with col3:
        pd_st.metric(label="💬 Human Comments Collected", value=len(comments_df))
    with col4:
        avg_viral = posts_df['viral_coefficient'].mean()
        pd_st.metric(label="🔥 Average System Virality Coefficient", value=f"{avg_viral:.3f}%")

    pd_st.markdown("---")

    # --- MIDDLE ROW: INTERACTIVE SECTIONS & GRAPHS ---
    left_chart, right_chart = pd_st.columns(2)

    with left_chart:
        pd_st.subheader("🎯 Organic Virality Score by Struggle Topic")
        # Aggregate mean virality per topic to build a crisp Seaborn plot
        topic_chart_data = posts_df.groupby('struggle_topic')['viral_coefficient'].mean().sort_values(ascending=False).reset_index()
        
        fig, ax = plt.subplots(figsize=(6, 3.5))
        sns.barplot(data=topic_chart_data, x='viral_coefficient', y='struggle_topic', palette='viridis', ax=ax)
        ax.set_xlabel("Viral Coefficient (%)")
        ax.set_ylabel("Struggle Theme")
        pd_st.pyplot(fig)

    with right_chart:
        pd_st.subheader("💬 NLP Sentiment & Resonance Distribution")
        sentiment_distribution = comments_df['sentiment_tag'].value_counts()
        
        if not sentiment_distribution.empty:
            fig2, ax2 = plt.subplots(figsize=(4, 4))
            ax2.pie(sentiment_distribution, labels=sentiment_distribution.index, autopct='%1.1f%%', colors=['#4CAF50', '#FFC107'], startangle=90)
            ax2.axis('equal')  # Equal aspect ratio ensures that pie is drawn as a circle.
            pd_st.pyplot(fig2)
        else:
            pd_st.info("Run your nlp_analyzer.py script to display text sentiment metrics.")

    pd_st.markdown("---")

    # --- BOTTOM ROW: STRATEGIC RECOMMENDER ENGINE FEED ---
    pd_st.subheader("🔮 Weekly Prescriptive Optimization Feed")
    
    # Isolate performance benchmarks programmatically
    top_topic = posts_df.groupby('struggle_topic')['viral_coefficient'].mean().idxmax()
    top_format = posts_df.groupby('content_type')['viral_coefficient'].mean().idxmax()
    top_hook = posts_df.groupby('hook_type')['viral_coefficient'].mean().idxmax()
    
    pd_st.info(f"""
    **🎯 RECOMMENDED NEXT PRODUCTION CYCLE TARGETS:**
    *   **Core Content Struggle Theme:** {top_topic}
    *   **Optimal Video Structural Layout:** {top_format} form asset length
    *   **Strategic Hook Orientation:** {top_hook}-focused introduction sequence
    
    *Data-backed reasoning:* Based on the calculated historical weights of shares and saves combined with emotional validation tags, content built around **{top_topic}** yields optimal viewer stickiness.
    """)

    # --- DATA EXPLORER TABULATED PREVIEW ---
    pd_st.subheader("🗄️ Ingested Performance Dataset Preview")
    pd_st.dataframe(posts_df[['post_id', 'platform', 'content_type', 'hook_type', 'struggle_topic', 'views', 'likes', 'viral_coefficient']].sort_values(by='viral_coefficient', ascending=False))