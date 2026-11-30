# Ideatoon
Ideatoon is a platform where developers can post project ideas, browse and search other people's ideas, and like or comment on the ones that they are interested in.

## Problem
Developers often struggle with coming up with ideas for a project as well as pursuing current project ideas. Current solutions to this mainly consist of talking on broken subreddits, ChatGPT, or Discord, where chatting about their idea could be long, unhelpful, and inconvenient. I believe a project that could solve this issue could help developers in the development phase of creating their personal projects.

## How it Works:
- Users can submit project ideas with a title, description, tags, difficulty level, and author name.
- Browse existing ideas, search by keywords, or filter projects by tags.
- Like ideas and leave comments to share feedback or express interest.
- Users can update an idea's status to show its development progress.

## System design 
![System design diagram](docs/system-design.png)

The user views the HTML page and sends a request to the Flask server. The server then checks the input and decides what to do. It will then either read or save the particular data in the SQLite database and then sends back the updated page.

## Demo
Video Walkthrough: https://youtu.be/j3ix0OXmL0c 

## Features/MVP
 - [x] Post an idea with a title, description, tags, name, and difficulty (entry-level or senior, etc.) 
 - [x] Browse and search existing ideas 
 - [x] Like an idea 
 - [x] Comment on an idea 
 - [x] Error Handling 
 - [x] Tag Filtering

## Tech Stack
 - Application Language: Python
 - Framework: Flask
 - Data Storage: SQLite
 - Frontend: HTML
 - Version Control: GitHub
 - Development Environment: Visual Studio Code

## Future Plans
 - [x] Migrating to Spring Boot, Firebase, and/or React. 
 - [x] Adding Accounts and login 
 - [x] Editing ideas 
 - [x] Filtering by tags 
 - [x] Deploying the app Online 
 - [x] In-progress status bar for an idea/project 

## Project Roadmap
- [x] Setting up the repo, virtual environment, and README 
- [x] Making sure the Flask route works by creating a homepage that returns "Hello World" in the browser 
- [x] Creating a database file with an ideas table. The table would include columns for the title, description, tags, author name, difficulty, and timestamp 
- [x] Hardcoding a post idea where I would submit a title, description, and tag into the database and try showing the information in a browser. 
- [x] Create a page where you can search all the ideas within the database in the browser. 
- [x] Add a like button that would increase incrementally and would be saved 
- [x] Add a comment section where each comment would be stored in a list of comments in a database 
- [x] Add error handling and input validation  
- [x] Finishing README and testing 

## Setup
Python 3 must be installed. The following steps work on macOS/Linux. Windows variations will be mentioned as well.

Step 1 (download the project):
- ```git clone https://github.com/Aditya-Singh30/Ideatoon.git```
- ```cd Ideatoon```

Step 2 (Create and activate python virtual environment)
- ```python3 -m venv venv```
- ```source venv/bin/activate```
- (* Windows: ```venv\Scripts\activate``` *)

Step 3 (Install the dependencies):
- ```pip install -r requirements.txt```

Step 4 (Run the app):
- ```python src/app.py```

Once the app is running, navigate to http://127.0.0.1:5000 in your browser to view output.

Stopping the program:
- Run CTRL + C in the terminal to stop the application
- Run ```deactivate``` to stop the virtual environment

# Example Case (adding an idea)
![Example Case Ideas](docs/image2.png)
- Example Input:
    - Title: ```Test```
    - Description: ```Testing my test out for the application```
    - Tag: ```Hackathon```
    - Difficulty: ```Junior```
    - Name: ```Aditya Singh```
- Example ouput:

![Example Case Home](docs/image.png)


## Project Structure 
```
src/app.py      Flask app that routes, validates and considers errors
src/init_db.py  Creates ideas and comments table
html/           Html Template
css/            Stylesheet for html
docs/           System design diagram and planning documents
tests/          Includes a single idea insertion test
```


## Author
Aditya Singh
