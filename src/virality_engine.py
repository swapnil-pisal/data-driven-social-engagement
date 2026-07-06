import pandas as pd
import mysql.connector
from database_handler import DatabaseHandler

class ViralityEngine:
    def __init__(self):
        self.db = DatabaseHandler()

    def load_data_from_db(self):
        """Loads live post metrics from MySQL into a Pandas DataFrame."""
        conn = self.db.get_connection()
        query = "SELECT * FROM content_posts"
        df = pd.read_sql(query, conn)
        conn.close()
        return df

    def calculate_viral_metrics(self, df):
        """
        Calculates the custom 'Viral Coefficient' for each post.
        Formula weights high-intent actions (Saves & Shares) over passive Likes.
        """
        if df.empty:
            print("⚠️ No data found in content_posts table.")
            return df

        # Custom statistical weights representing audience connection depth
        W_like = 0.1
        W_share = 0.4
        W_save = 0.5

        # Mathematical implementation of the Viral Coefficient formula
        df['viral_coefficient'] = (
            (df['likes'] * W_like) + 
            (df['shares'] * W_share) + 
            (df['saves'] * W_save)
        ) / df['views']
        
        # Scale coefficient for clearer presentation (multiplied by 100 for percentage scale)
        df['viral_coefficient'] = df['viral_coefficient'] * 100
        return df

    def run_ab_test_analysis(self, df):
        """
        Aggregates performance across content variables (Formats and Topics)
        to identify statistically optimal variations.
        """
        print("\n📊 --- A/B TESTING FRAMEWORK: CONTENT PERFORMANCE SUMMARY ---")
        
        # 1. Performance by Content Type (Short vs Long Formats)
        format_analysis = df.groupby('content_type').agg(
            total_views=('views', 'sum'),
            avg_likes=('likes', 'mean'),
            avg_viral_coefficient=('viral_coefficient', 'mean')
        ).reset_index()
        
        print("\n💡 Performance Breakdown by Format (Short vs Long):")
        print(format_analysis.to_string(index=False))

        # 2. Performance by Struggle Topic
        topic_analysis = df.groupby('struggle_topic').agg(
            total_posts=('post_id', 'count'),
            avg_views=('views', 'mean'),
            avg_viral_coefficient=('viral_coefficient', 'mean')
        ).sort_values(by='avg_viral_coefficient', ascending=False).reset_index()

        print("\n🔥 Performance Breakdown by Struggle Topic:")
        print(topic_analysis.to_string(index=False))
        
        return format_analysis, topic_analysis

    def execute_analysis_pipeline(self):
        """Runs the end-to-end statistical modeling workflow."""
        print("🚀 Extracting content logs from MySQL for statistical analysis...")
        raw_df = self.load_data_from_db()
        
        # Calculate custom weights
        processed_df = self.calculate_viral_metrics(raw_df)
        
        # Run comparative evaluations
        self.run_ab_test_analysis(processed_df)
        print("\n✅ Statistical modeling and engine computation complete!")

if __name__ == "__main__":
    engine = ViralityEngine()
    engine.execute_analysis_pipeline()