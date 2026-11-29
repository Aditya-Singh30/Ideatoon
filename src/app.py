# importing flask module in app.py file. 
from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3

from init_db import create_tables


app = Flask(__name__, template_folder="../html", static_folder="../css")
# Needed for flash messages to work. In a real application, use a secure random key and keep it secret.
app.secret_key = "your_secret_key"  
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

# adjusted to encount for tag filters
@app.route("/ideas")
def list_ideas():
    # gets the serach text from the URL, uses "" if none
    search = request.args.get("q", "").strip()
    tag = request.args.get("tag", "").strip()
    difficulty = request.args.get("difficulty", "").strip()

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

    if tag in TAGS:
        ideas = [idea for idea in ideas if idea["tags"] == tag]
    else:
        tag = ""
    if difficulty in DIFFICULTIES:
        ideas = [idea for idea in ideas if idea["difficulty"] == difficulty]
    else:
        difficulty = ""

    # Show index.html and give it the ideas and the search text 
    return render_template("index.html", ideas=ideas, search=search, tag=tag, difficulty=difficulty, tags=TAGS, difficulties=DIFFICULTIES)

@app.route("/ideas/new", methods=["GET", "POST"])
def new_idea():
    # starts with an empty list of errors. This will be used to store any validation errors that occur when the user submits the form.
    errors = []
    # starts with default values for the form fields. This will be used to pre-fill the form when it is displayed to the user.
    form = {"title": "", "description": "", "tags": "Hackathon", "author": "", "difficulty": "Junior"}

    # checks if the request method is POST 
    if request.method == "POST":
        # Read each of the values from the form and store this in the dictonary with removing whitespaces
        form["title"] = request.form.get("title", "").strip()
        form["description"] = request.form.get("description", "").strip()
        form["tags"] = request.form.get("tags", "")
        form["author"] = request.form.get("author", "").strip()
        form["difficulty"] = request.form.get("difficulty", "")

        # Checks if title empty
        if form["title"] == "":
            # add to error list
            errors.append("Title is required.")
        # checks if title is too long
        elif len(form["title"]) > 100:
            # add to error list
            errors.append("Title must be 100 characters or fewer.")

        # check if description is too short
        if len(form["description"]) < 10:
            errors.append("Description must be at least 10 characters.")
        # Check if the description is too long
        elif len(form["description"]) > 5000:
            errors.append("Description must be 5000 characters or fewer.")

        # check if the tags is one of the choices
        if form["tags"] not in TAGS:
            errors.append("Please choose a valid tag.")

        # check if the author name is empty
        if form["author"] == "":
            errors.append("Your name is required.")
        # check if the author name is too long
        elif len(form["author"]) > 50:
            errors.append("Name must be 50 characters or fewer.")

        # check if the difficulty is one of the choices
        if form["difficulty"] not in DIFFICULTIES:
            errors.append("Please choose a valid difficulty.")

        # If there are no errors, add the idea to the database 
        if not errors:
            # Open the database.
            connection = get_connection()
            # Insert the new idea into the databased. The ? placeholders are used for security.
            cursor = connection.execute(
                "INSERT INTO ideas (title, description, tags, author, difficulty) VALUES (?, ?, ?, ?, ?)",
                (form["title"], form["description"], form["tags"], form["author"], form["difficulty"]),
            )
            # save the new idea to the database
            connection.commit()
            # get the id the new idea gave
            new_id = cursor.lastrowid
            # close the database connection to prevent leaks
            connection.close()
            # store message to be displayed to the user after the redirect.  
            flash("Your idea was posted!")
            # send the user to the page of the new idea.  
            return redirect(url_for("idea_detail", idea_id=new_id))

    # If no errors, show the form 
    # if error status is 400 then the form will display the errors, otherwise it will display the form with a status of 200
    status = 400 if errors else 200
    return render_template("newIdea.html", form=form, errors=errors, tags=TAGS, difficulties=DIFFICULTIES), status

# Loads the idea detail page with comments and a form to add a comment. If there are any errors, they will be displayed on the page. The status code is used to indicate whether the request was successful or not.
def show_idea_page(idea_id, errors, form, status):
    # Open the database 
    connection = get_connection()
    # Look up the idea by its id. ? placeholder is used for security. Fechone returns a single row if result or none if no result.
    idea = connection.execute("SELECT * FROM ideas WHERE id = ?", (idea_id,)).fetchone()
    # If idea does not exist, show error with 404 status code.
    if idea is None:
        # closes connection to prevent leaks
        connection.close()
        # renders errorPage.html with 404 status code and message. 
        return render_template("errorPage.html", code=404, message="That idea does not exist."), 404
    # Find every comment connected to this idea and order them by id in ascending order
    comments = connection.execute(
        "SELECT * FROM comments WHERE idea_id = ? ORDER BY id ASC", (idea_id,)
    ).fetchall()
    # Close the database connection.
    connection.close()
    # Show detailPage.html with the idea, its comments, any errors, and the form values.
    return render_template("detailPage.html", idea=idea, comments=comments, errors=errors, form=form), status


# Show one idea and its comments. <int:idea_id> pulls the number out of the URL.
@app.route("/ideas/<int:idea_id>")
def idea_detail(idea_id):
    # Use the helper with no errors and an empty comment form.
    return show_idea_page(idea_id, [], {}, 200)


# Handle the like button. Only POST is allowed because liking changes data.
@app.route("/ideas/<int:idea_id>/like", methods=["POST"])
def like_idea(idea_id):
    # Open the database.
    connection = get_connection()
    # Look up the idea to make sure it exists.
    idea = connection.execute("SELECT id FROM ideas WHERE id = ?", (idea_id,)).fetchone()
    # If it does not exist, show the error page.
    if idea is None:
        connection.close()
        return render_template("errorPage.html", code=404, message="That idea does not exist."), 404
    # Add 1 to the likes column for this idea.
    connection.execute("UPDATE ideas SET likes = likes + 1 WHERE id = ?", (idea_id,))
    # Save the change.
    connection.commit()
    # Close the database connection.
    connection.close()
    # Go back to the page the user clicked from. If we cannot tell, go to the list of ideas.
    return redirect(request.referrer or url_for("list_ideas"))


# Handle the comment form. Only POST is allowed because it adds data.
@app.route("/ideas/<int:idea_id>/comments", methods=["POST"])
def add_comment(idea_id):
    # Read the name and comment text from the form and remove extra spaces.
    author = request.form.get("author", "").strip()
    body = request.form.get("body", "").strip()
    # Start with an empty list of error messages.
    errors = []

    # Check the name is not empty.
    if author == "":
        errors.append("Your name is required.")
    # Check the name is not too long.
    elif len(author) > 50:
        errors.append("Name must be 50 characters or fewer.")

    # Check the comment is not empty.
    if body == "":
        errors.append("Comment cannot be empty.")
    # Check the comment is not too long.
    elif len(body) > 1000:
        errors.append("Comment must be 1000 characters or fewer.")

    # If there were errors, show the idea page again with the errors and keep what the user typed.
    if errors:
        return show_idea_page(idea_id, errors, {"author": author, "body": body}, 400)

    # Open the database.
    connection = get_connection()
    # Look up the idea to make sure it exists.
    idea = connection.execute("SELECT id FROM ideas WHERE id = ?", (idea_id,)).fetchone()
    # If it does not exist, show the error page.
    if idea is None:
        connection.close()
        return render_template("errorPage.html", code=404, message="That idea does not exist."), 404
    # Insert the new comment into the comments table.
    connection.execute(
        "INSERT INTO comments (idea_id, author, body) VALUES (?, ?, ?)", (idea_id, author, body)
    )
    # Save the new comment.
    connection.commit()
    # Close the database connection.
    connection.close()
    # Store a one-time success message.
    flash("Comment added!")
    # Send the user back to the idea page, jumping down to the comments section.
    return redirect(url_for("idea_detail", idea_id=idea_id) + "#comments")


@app.errorhandler(404)
def page_not_found(error):
    return render_template("errorPage.html", code=404, message="That page does not exist."), 404

@app.errorhandler(405)
def method_not_allowed(error):
    return render_template("errorPage.html", code=405, message="That action is not allowed here."), 405


@app.errorhandler(500)
def server_error(error):
    return render_template("errorPage.html", code=500, message="Something went wrong on our end."), 500


@app.errorhandler(sqlite3.Error)
def database_error(error):
    return render_template("errorPage.html", code=500, message="A database error happened."), 500


if __name__ == "__main__":
    # runs the app in debug mode, detecting errors. 
    app.run(debug=True) 