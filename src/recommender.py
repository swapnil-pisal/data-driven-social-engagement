import pandas as pd
import mysql.connector
from database_handler import DatabaseHandler
from virality_engine import ViralityEngine

class EngagementRecommender:
    def __init__(self):
        self.db = DatabaseHandler()
        self.virality_engine = ViralityEngine()

    def get_nlp_insights(self):
        """Fetches comment sentiment distributions to gauge community resonance."""
        conn = self.db.get_connection()
        query = """
            SELECT post_id, 
                   COUNT(CASE WHEN sentiment_tag = 'Relatable' THEN 1 END) as relatable_count,
                   COUNT(*) as total_comments
            FROM post_comments
            GROUP BY post_id
        """
        df_nlp = pd.read_sql(query, conn)
        conn.close()
        
        # Calculate a custom Connection Ratio (% of comments that are deeply relatable)
        if not df_nlp.empty:
            df_nlp['connection_ratio'] = df_nlp['relatable_count'] / df_nlp['total_comments']
        else:
            df_nlp['connection_ratio'] = 0
        return df_nlp

    def generate_strategy(self):
        """Processes historical metrics to prescribe the upcoming content strategy."""
        print("🔮 Analyzing dataset to formulate next week's prescriptive strategy...")
        
        # 1. Fetch performance and calculate viral scores
        raw_posts = self.virality_engine.load_data_from_db()
        posts_with_virality = self.virality_engine.calculate_viral_metrics(raw_posts)
        
        # 2. Blend with NLP sentiment data
        nlp_insights = self.get_nlp_insights()
        
        if posts_with_virality.empty or nlp_insights.empty:
            print("⚠️ Insufficient data to generate recommendations. Ensure tables are populated.")
            return

        # Merge metrics together on post_id
        final_df = pd.merge(posts_with_virality, nlp_insights, on='post_id', how='left')

        # 3. Extract the highest performing combinations
        top_topic = final_df.groupby('struggle_topic')['viral_coefficient'].mean().idxmax()
        top_format = final_df.groupby('content_type')['viral_coefficient'].mean().idxmax()
        top_hook = final_df.groupby('hook_type')['viral_coefficient'].mean().idxmax()
        
        # Calculate average baseline benchmarks
        avg_virality = final_df['viral_coefficient'].mean()
        avg_connection = final_df['connection_ratio'].mean() * 100

        # Print the formal Prescriptive Report
        print("\n📋 ========================================================")
        print("🎯  PRESCRIPTIVE ANALYTICS REPORT: NEXT WEEK'S CONTENT STRATEGY")
        print("============================================================")
        print(f"📊 SYSTEM BENCHMARKS | Avg Virality: {avg_virality:.2f}% | Avg Relatability: {avg_connection:.1f}%")
        print("------------------------------------------------------------")
        print(f"🔥 RECOMMENDED TOPIC   : {top_topic}")
        print(f"⏳ RECOMMENDED FORMAT  : {top_format} Form Video")
        print(f"🪝 RECOMMENDED HOOK    : {top_hook}-Based Opening")
        print("------------------------------------------------------------")
        print("💡 STRATEGIC ACTIONABLE INSIGHT:")
        print(f"   Based on user sentiment data, content discussing '{top_topic}' using a \n"
              f"   '{top_format}' format combined with a '{top_hook}' hook yields the maximum \n"
              f"   organic connection. Prioritize this configuration for the coming week's batch production.")
        print("============================================================\n")

if __name__ == "__main__":
    recommender = EngagementRecommender()
    recommender.generate_strategy()