# importing flask module in app.py file. 
from flask import Flask, app, render_template, request, redirect, url_for, flash
import sqlite3

from init_db import create_tables


# database name
DATABASE = "ideas.db"

TAGS = ["Hackathon", "Startup", "Innovation", "All"]
DIFFICULTIES = ["Intern", "Junior", "Senior", "All"]

create_tables(DATABASE)

def get_connection():
    # gets the path to the database file and stores it in connection
    connection = sqlite3.connect(DATABASE)
    # sets the row factory to sqlite3.Row. Allows to access columns by their names instead of python tuples (idexes).
    connection.row_factory = sqlite3.Row
    # closes connection after executing a query to prevent leaks.
    return connection


# Maps the root URL to the hello() function.  
@app.route("/") 
# Returns the string "Hello, World" when the the root URL is accessed.
def home(): 
    # Sends the user to the list of ideas page when the root URL is accessed.
    return redirect(url_for("list_ideas"))

@app.route("/ideas")
def list_ideas():
    # gets the serach text from the URL, uses "" if none
    search = request.args.get("q", "").strip()
    # establishes a connection to the database using the get_connection() function.
    connection = get_connection()

    # if search provided
    if search:
        pattern = "%" + search + "%"
        ideas = connection.execute(
            """
            SELECT ideas.*,
                   (SELECT COUNT(*) FROM comments WHERE comments.idea_id = ideas.id) AS comment_count
            FROM ideas
            WHERE title LIKE ? OR description LIKE ? OR tags LIKE ? OR author LIKE ? OR difficulty LIKE ?
            ORDER BY id DESC
            """,
            (pattern, pattern, pattern, pattern, pattern),
        ).fetchall()
    else:
        ideas = connection.execute(
            """
            SELECT ideas.*,
                   (SELECT COUNT(*) FROM comments WHERE comments.idea_id = ideas.id) AS comment_count
            FROM ideas
            ORDER BY id DESC
            """
        ).fetchall()

    connection.close()
    return render_template("index.html", ideas=ideas, search=search)

    

# Ensures the application runs when app.py is executed. 
if __name__ == "__main__":
    # app.run()
    # runs the app in debug mode, detecting errors. 
    app.run(debug=True) 