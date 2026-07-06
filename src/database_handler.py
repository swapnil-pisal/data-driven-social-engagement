import mysql.connector
import yaml
import os

class DatabaseHandler:
    def __init__(self, config_path="config/config.yaml"):
        # Load database credentials from YAML config
        with open(config_path, "r") as file:
            self.config = yaml.safe_load(file)["database"]
        
    def get_connection(self):
        """Establishes and returns a connection to the MySQL database."""
        return mysql.connector.connect(
            host=self.config["host"],
            user=self.config["user"],
            password=self.config["password"],
            database=self.config["database"]
        )

    def insert_post(self, post_data):
        """Inserts a content piece record into content_posts table."""
        query = """
        INSERT INTO content_posts 
        (post_id, platform, content_type, hook_type, struggle_topic, views, likes, shares, saves, posted_at)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE 
        views=VALUES(views), likes=VALUES(likes), shares=VALUES(shares), saves=VALUES(saves);
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(query, post_data)
            conn.commit()
        except mysql.connector.Error as err:
            print(f"Error: {err}")
        finally:
            cursor.close()
            conn.close()

    def insert_comments(self, comments_list):
        """Bulk inserts community comments into post_comments table."""
        query = """
        INSERT IGNORE INTO post_comments (comment_id, post_id, comment_text)
        VALUES (%s, %s, %s);
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.executemany(query, comments_list)
            conn.commit()
        except mysql.connector.Error as err:
            print(f"Error: {err}")
        finally:
            cursor.close()
            conn.close()