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
        # creates a search pattern for SQL matches with %
        pattern = "%" + search + "%"
        # runs a SQL query to select all ideas from the database that match the search pattern in title, description, tags, author, or difficulty. It also counts the number of comments for each idea.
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
    # Otherwrise there is no serach provided, so it selects all ideas from the database and counts the number of comments for each idea.
    else:
        ideas = connection.execute(
            """
            SELECT ideas.*,
                   (SELECT COUNT(*) FROM comments WHERE comments.idea_id = ideas.id) AS comment_count
            FROM ideas
            ORDER BY id DESC
            """
        ).fetchall()

    # closes the connection to the database after executing the query to prevent leaks.
    connection.close()
    # Show index.html and give it the ideas and the search text 
    return render_template("index.html", ideas=ideas, search=search)

@app.route("/ideas/new", methods=["GET", "POST"])
def new_idea():
    # Start with an empty list of error messages.
    errors = []
    # Start with default values for the form fields.
    form = {"title": "", "description": "", "tags": "Hackathon", "author": "", "difficulty": "Junior"}

    # Check if the user pressed the submit button (a POST request).
    if request.method == "POST":
        # Read each value from the form. strip() removes spaces at the start and end.
        form["title"] = request.form.get("title", "").strip()
        form["description"] = request.form.get("description", "").strip()
        form["tags"] = request.form.get("tags", "")
        form["author"] = request.form.get("author", "").strip()
        form["difficulty"] = request.form.get("difficulty", "")

        # Check the title is not empty.
        if form["title"] == "":
            # Add a message to the errors list.
            errors.append("Title is required.")
        # Check the title is not too long.
        elif len(form["title"]) > 100:
            errors.append("Title must be 100 characters or fewer.")

        # Check the description is at least 10 characters.
        if len(form["description"]) < 10:
            errors.append("Description must be at least 10 characters.")
        # Check the description is not too long.
        elif len(form["description"]) > 5000:
            errors.append("Description must be 5000 characters or fewer.")

        # Check the tag is one of the allowed choices.
        if form["tags"] not in TAGS:
            errors.append("Please choose a valid tag.")

        # Check the author name is not empty.
        if form["author"] == "":
            errors.append("Your name is required.")
        # Check the author name is not too long.
        elif len(form["author"]) > 50:
            errors.append("Name must be 50 characters or fewer.")

        # Check the difficulty is one of the allowed choices.
        if form["difficulty"] not in DIFFICULTIES:
            errors.append("Please choose a valid difficulty.")

        # If the errors list is still empty, everything was valid, so save the idea.
        if not errors:
            # Open the database.
            connection = get_connection()
            # Insert a new row into the ideas table. The ? marks keep the data safe from SQL injection.
            cursor = connection.execute(
                "INSERT INTO ideas (title, description, tags, author, difficulty) VALUES (?, ?, ?, ?, ?)",
                (form["title"], form["description"], form["tags"], form["author"], form["difficulty"]),
            )
            # Save the new row to the file.
            connection.commit()
            # Get the id SQLite gave the new idea.
            new_id = cursor.lastrowid
            # Close the database connection.
            connection.close()
            # Store a one-time success message to show on the next page.
            flash("Your idea was posted!")
            # Send the user to the page for their new idea.
            return redirect(url_for("idea_detail", idea_id=new_id))

    # If it was a normal page visit or there were errors, show the form.
    # An error status (400) tells the browser the submitted data was bad. 200 means everything is fine.
    status = 400 if errors else 200
    return render_template("new.html", form=form, errors=errors, tags=TAGS, difficulties=DIFFICULTIES), status

# Ensures the application runs when app.py is executed. 
if __name__ == "__main__":
    # app.run()
    # runs the app in debug mode, detecting errors. 
    app.run(debug=True) 