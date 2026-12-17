import sqlite3
from config import DATABASE
def connect():
    c=sqlite3.connect(DATABASE); c.row_factory=sqlite3.Row; return c
def init_db():
    c=connect()
    c.execute("""CREATE TABLE IF NOT EXISTS predictions(
    id INTEGER PRIMARY KEY AUTOINCREMENT, display_name TEXT NOT NULL,
    personality TEXT NOT NULL, confidence REAL NOT NULL,
    openness REAL NOT NULL, conscientiousness REAL NOT NULL,
    extraversion REAL NOT NULL, agreeableness REAL NOT NULL,
    neuroticism REAL NOT NULL, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
    c.commit(); c.close()
