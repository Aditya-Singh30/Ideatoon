# importing sqlite3 module in init_db.py file.
import sqlite3

def create_tables(path="ideas.db"):
    """"Creates the ideas table in the database if it does not already exist."""
    # opens a connection to the database file named ideas.db.  
    connect = sqlite3.connect(path)
    try:
        # Creates the ideas and comments table in the database if it does not already exist. 
        connect.execute(""" 
            CREATE TABLE IF NOT EXISTS ideas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL, 
                description TEXT NOT NULL CHECK (length(description) BETWEEN 10 AND 50000),
                tags TEXT NOT NULL CHECK (tags IN ('Hackathon', 'Startup', 'Innovation', 'All')),
                author TEXT NOT NULL,
                difficulty TEXT NOT NULL CHECK (difficulty IN ('Senior', 'Junior', 'Intern', 'All')),
                likes INTEGER NOT NULL DEFAULT 0,
                created_time TEXT DEFAULT CURRENT_TIMESTAMP 
            );

            CREATE TABLE IF NOT EXISTS comments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,,
                idea_id INTEGER NOT NULL,,
                author TEXT NOT NULL,
                body Text NOT NULL,
                created_time TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (idea_id) REFERENCES ideas(id) ON DELETE CASCADE
            );

            CREATE INDEX IF NOT EXISTS idx_ideas_tags ON ideas(tags);
            """)
        # commits the connection
        connect.commit()
    finally:
        connect.close() 

# main method to run method
if __name__ == "__main__":
    create_tables()
    print("Database is good")
