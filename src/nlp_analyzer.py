import mysql.connector
from textblob import TextBlob
from database_handler import DatabaseHandler

class NLPSentimentAnalyzer:
    def __init__(self):
        self.db = DatabaseHandler()
        
        # Specific linguistic triggers that validate emotional resonance ("Problem Awareness")
        self.resonance_triggers = [
            "felt this", "literally me", "close to home", "needed to hear", 
            "relate", "same here", "my life", "feel alone", "understands",
            "exactly this", "so true", "struggle with", "me too"
        ]

    def process_comments(self):
        """Fetches raw comments from MySQL, analyzes sentiment, and writes results back."""
        conn = self.db.get_connection()
        cursor = conn.cursor(dictionary=True)
        
        # 1. Fetch comments that haven't been processed yet
        print("🔍 Fetching raw unanalyzed comments from MySQL...")
        cursor.execute("SELECT comment_id, comment_text FROM post_comments WHERE sentiment_tag IS NULL")
        comments = cursor.fetchall()
        
        if not comments:
            print("✨ All comments are already processed and tagged!")
            cursor.close()
            conn.close()
            return

        print(f"🧠 Processing {len(comments)} raw comments through the NLP Engine...")
        
        # 2. Analyze and prepare bulk updates
        update_data = []
        for row in comments:
            comment_id = row['comment_id']
            text = row['comment_text']
            
            # Clean text lightly for processing
            clean_text = text.lower().strip()
            
            # Calculate general emotional polarity using TextBlob (-1.0 to 1.0)
            blob = TextBlob(clean_text)
            sentiment_score = blob.sentiment.polarity
            
            # Look for specific "Problem Awareness" triggers
            is_relatable = any(trigger in clean_text for trigger in self.resonance_triggers)
            
            # Tag the comment based on linguistic triggers and structural score
            if is_relatable or sentiment_score > 0.1:
                sentiment_tag = "Relatable"
            else:
                sentiment_tag = "Neutral"
                
            update_data.append((sentiment_score, sentiment_tag, comment_id))
            
        # 3. Write results back to MySQL in bulk
        update_query = """
            UPDATE post_comments 
            SET sentiment_score = %s, sentiment_tag = %s 
            WHERE comment_id = %s
        """
        try:
            cursor.executemany(update_query, update_data)
            conn.commit()
            print(f"✅ NLP Pipeline Complete! Successfully tagged {len(update_data)} comments in MySQL.")
        except mysql.connector.Error as err:
            print(f"❌ Database update failed: {err}")
        finally:
            cursor.close()
            conn.close()

if __name__ == "__main__":
    analyzer = NLPSentimentAnalyzer()
    analyzer.process_comments()