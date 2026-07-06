import yaml
from googleapiclient.discovery import build
from database_handler import DatabaseHandler
from datetime import datetime

class RealDataPipeline:
    def __init__(self, config_path="config/config.yaml"):
        self.db = DatabaseHandler()
        
        # Load API key from config
        with open(config_path, "r") as file:
            config = yaml.safe_load(file)
            self.youtube_key = config["api"]["youtube_key"]
            
        self.youtube = build("youtube", "v3", developerKey=self.youtube_key)

    def fetch_by_keyword(self, keyword, max_videos=10):
        """Searches YouTube for a specific keyword and ingests the top videos found."""
        print(f"\n🔍 Searching YouTube for trending videos about: '{keyword}'...")
        
        try:
            # 1. Search for videos matching the keyword
            search_response = self.youtube.search().list(
                q=keyword,
                part="id",
                type="video",
                maxResults=max_videos,
                videoDuration="medium"  # Filters for realistic video lengths
            ).execute()

            video_ids = [item["id"]["videoId"] for item in search_response.get("items", [])]
            print(f"🎯 Found {len(video_ids)} relevant videos. Starting bulk ingestion pipeline...")

            # 2. Loop through each found video and save its live metrics/comments
            for video_id in video_ids:
                self.fetch_and_save_real_video(video_id, struggle_topic=keyword)

        except Exception as e:
            print(f"⚠️ Search failed: {e}")

    def fetch_and_save_real_video(self, video_id, struggle_topic):
        """Fetches live metrics and real comments for a single video ID."""
        try:
            # Fetch live metrics
            video_response = self.youtube.videos().list(
                part="snippet,statistics",
                id=video_id
            ).execute()
            
            if not video_response["items"]:
                return

            video_data = video_response["items"][0]
            stats = video_data["statistics"]
            snippet = video_data["snippet"]

            views = int(stats.get("viewCount", 0))
            likes = int(stats.get("likeCount", 0))
            
            # Formulating proxy metrics for high-intent actions (Shares/Saves)
            shares = int(likes * 0.15) 
            saves = int(likes * 0.22)
            
            published_at_raw = snippet["publishedAt"].replace("Z", "")
            posted_at = datetime.fromisoformat(published_at_raw)

            # Insert into content_posts table
            post_record = (video_id, "YouTube", "Long", "Visual", struggle_topic, views, likes, shares, saves, posted_at)
            self.db.insert_post(post_record)
            print(f"  📺 Video {video_id} saved -> Views: {views}")

            # Fetch real user comments
            comment_response = self.youtube.commentThreads().list(
                part="snippet",
                videoId=video_id,
                maxResults=25,  # Fetch 25 real human comments per video
                textFormat="plainText"
            ).execute()

            comments_list = []
            for item in comment_response.get("items", []):
                top_comment = item["snippet"]["topLevelComment"]
                comment_id = top_comment["id"][:50]
                comment_text = top_comment["snippet"]["textDisplay"]
                
                comments_list.append((comment_id, video_id, comment_text))

            if comments_list:
                self.db.insert_comments(comments_list)

        except Exception as e:
            # Some videos have comment sections disabled; skip them gracefully
            print(f"  ⚠️ Skipping video {video_id} (Comments might be turned off/restricted).")

if __name__ == "__main__":
    pipeline = RealDataPipeline()
    
    # Core architectural topics defined in '4856977-Data_Science_Major_Project_December (1).pdf'
    target_topics = ["Social Anxiety", "Career Burnout", "Imposter Syndrome", "Loneliness"]
    
    # Loop through each topic and grab 10 highly active real videos per topic
    for topic in target_topics:
        pipeline.fetch_by_keyword(keyword=topic, max_videos=10)
        
    print("\n🏆 BULK DATA ACQUISITION LAYER IS COMPLETE! Check your MySQL tables.")