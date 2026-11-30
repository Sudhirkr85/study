import re, sys, os
from datetime import datetime
sys.path.insert(0, r"C:\Users\sudhi\OneDrive\Desktop\all-exam-notification")
from config import MONGO_URI, DB_NAME
from pymongo import MongoClient

client = MongoClient(MONGO_URI)
db = client[DB_NAME]
collection = db["channel_completed_videos"]

# Create unique index on video_number and title
collection.create_index("video_number", unique=True)
collection.create_index("title")
collection.create_index("keywords")

tracker_md = r"C:\Users\sudhi\Desktop\study\CHANNEL_PRODUCTION_TRACKER.md"
with open(tracker_md, "r", encoding="utf-8") as f:
    content = f.read()

# Parse the table in Section 1
# | # | Video Topic | Type | Format | Voice | Status |
lines = content.splitlines()
in_table = False
synced_count = 0

for line in lines:
    stripped = line.strip()
    if stripped.startswith("| # | Video Topic |"):
        in_table = True
        continue
    if in_table and stripped.startswith("---"):
        in_table = False
        break
    if in_table and stripped.startswith("|") and not stripped.startswith("|-"):
        cols = [c.strip() for c in stripped.split("|") if c.strip()]
        if len(cols) >= 5 and cols[0].isdigit():
            v_num = int(cols[0])
            title = cols[1]
            cat = cols[2]
            fmt = cols[3]
            voice = cols[4]
            status = cols[5] if len(cols) > 5 else "✅ Uploaded"
            
            # Generate keywords for easy search and matching
            clean_title = re.sub(r"[^a-zA-Z0-9\s]", " ", title).lower()
            words = list(set([w for w in clean_title.split() if len(w) > 2]))
            
            doc = {
                "video_number": v_num,
                "title": title,
                "category": cat,
                "format": fmt,
                "voice": voice,
                "status": status,
                "keywords": words,
                "updated_at": datetime.utcnow()
            }
            
            collection.update_one(
                {"video_number": v_num},
                {"$set": doc},
                upsert=True
            )
            synced_count += 1
            print(f"[{v_num:2d}] Synced: {title} ({status})")

total_in_db = collection.count_documents({})
print(f"\n✅ Total Videos Permanently Synced to MongoDB '{collection.name}': {total_in_db} videos!")
