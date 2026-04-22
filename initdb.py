import sqlite3
import os

# Create DB file
db_path = "songs.db"
if os.path.exists(db_path):
    os.remove(db_path)

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Create table
cursor.execute('''
    CREATE TABLE songs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        mood TEXT NOT NULL,
        filepath TEXT NOT NULL
    )
''')

# Example data: add songs from your folders
moods = ["Happy", "Sad", "Angry", "Neutral", "Motivated", "Trending"]

for mood in moods:
    folder_path = f"static/{mood}"
    if os.path.exists(folder_path):
        for fname in os.listdir(folder_path):
            if fname.lower().endswith(".mp4"):
                filepath = f"/static/{mood}/{fname}"
                cursor.execute(
                    "INSERT INTO songs (name, mood, filepath) VALUES (?, ?, ?)",
                    (fname, mood, filepath)
                )

conn.commit()
conn.close()
print("✅ Database initialized with songs.")