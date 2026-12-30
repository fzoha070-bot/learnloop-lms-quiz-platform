# LearnLoop | Learning Management & Quiz System
JBAS internship • Team 7 • Python Flask, SQLite, Jinja, HTML, CSS and JavaScript

## Run the project in VS Code
Extract the full ZIP into a writable folder. Install Python 3.11–3.13 with pip. Open the folder containing app.py in VS Code. Select Terminal > New Terminal and enter these PowerShell commands one line at a time.

    py -3 -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe app.py

If py is unavailable, use python instead of py -3. Alternatively double-click Start.bat on Windows. Internet is required for the initial Flask installation. Leave the terminal running and open http://127.0.0.1:8007 in Chrome or Edge. Stop with Ctrl+C. On later runs use only the final command. If the port is busy, change 8007 at the end of app.py and in the browser address.

On macOS or Linux use:

    python3 -m venv .venv
    .venv/bin/python -m pip install -r requirements.txt
    .venv/bin/python app.py

## Demo accounts
Use the quick demo buttons or sign in with password Team7Demo!

| Email | Role | What to demonstrate |
| --- | --- | --- |
| student@demo.test | Student | Enroll, finish lessons, take quizzes, review personal scores |
| instructor@demo.test | Instructor | Create courses and review all attempts |
| admin@demo.test | Admin | Instructor tools plus the registered user directory |

Registration creates student accounts only. Browser tabs share a login. Use a private window for a second account or sign out before changing roles.

## Five-minute classroom demonstration
1. Sign in as Student. Open Python foundations and enroll. Show how the quiz stays locked until both lessons are marked complete.
2. Read the Python price example and ask which items remain if >= changes to >. Mark both lessons complete.
3. Start the quiz. Choose one answer per question. For a threshold demonstration, select the second, third, first, first and first options in order. Submit to see 3/5 and 60%, a pass.
4. Read the explanations. Try again with the second, third, first, fourth and second options for 5/5. Print the result or save it as a PDF using the browser print menu.
5. Return to the dashboard. Both attempts are preserved. Export the CSV and show the score, percentage, outcome and IST timestamp.
6. Sign out and open Instructor. Create a draft course, add a lesson and a question with four distinct choices, choose the correct option and explain why. Review the draft. Remove and replace incorrect items before publishing. Publishing locks content to preserve score history. Students can now enroll.
7. Open Admin and check the user directory. Create a second student to demonstrate separate progress and scores.

## Project structure and rules
- app.py creates learn.db, authenticates users and handles enrollment, lesson tracking, publishing, quizzes and reports.
- courses.py supplies the initial three courses, six lessons and fifteen multiple-choice questions. The sample data is inserted only on first setup.
- templates holds the Jinja pages. static contains CSS and JavaScript for course search, answer counts and confirmations.
- users and courses are linked through enrolled. progress records one completion per student and lesson. attempts stores submitted choices, score, question count and time. Answer evaluation happens on the server. A unique submission token prevents accidental repeat submissions.
- Each correct response earns one point. All questions are required. There is no negative marking or time limit. Passing requires at least 60% without rounding. Students may retry as often as needed. Completion is self-reported.
- Run .\.venv\Scripts\python.exe test_learning.py in PowerShell or .venv/bin/python test_learning.py on macOS/Linux. The tests use an isolated temporary database and leave the classroom records unchanged.

## Classroom scope
Use fictional accounts and data. Demo access is deliberately open, including the admin button. This is a local practice system, unsuitable for public deployment or confidential exams. All teaching accounts share the course library and score reports. Restarting signs users out. Progress persists in learn.db. For a fresh demo, stop the server and move learn.db to a private backup folder. Share only the original ZIP without the database or virtual environment.
