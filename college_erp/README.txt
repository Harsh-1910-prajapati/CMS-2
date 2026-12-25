COLLEGE MANAGEMENT SYSTEM (ERP)
===============================

Simple Flask + MySQL project for XAMPP.
Frontend: plain HTML, CSS, JavaScript.
Packages: Flask, mysql-connector-python, Werkzeug.

FILES
-----
app.py              - all routes
database.sql        - tables + sample data
templates/          - all html pages
static/style.css    - stylesheet
static/script.js    - delete confirm + table search
requirements.txt    - python packages
README.txt          - this file


HOW TO RUN (XAMPP)
------------------
1) Open XAMPP Control Panel and start MySQL.
   (Apache is not needed.)

2) Open http://localhost/phpmyadmin
   Create a database named: college_erp_simple
   (If a database with this name already exists, take a backup
   and drop it first, then create a fresh empty database.)

3) Select the college_erp_simple database, open the Import tab
   and import database.sql.
   (Or use the SQL tab and paste the file content.)

4) Open a terminal in the college_erp folder and run:

       pip install -r requirements.txt

5) Start the app:

       python app.py

6) Open http://127.0.0.1:5000 in your browser.


LOGIN DETAILS
-------------
Admin:
  admin / Admin@123

Students (12 logins):
  student1  / student@123
  student2  / student@123
  student3  / student@123
  student4  / student@123
  student5  / student@123
  student6  / student@123
  student7  / student@123
  student8  / student@123
  student9  / student@123
  student10 / student@123
  student11 / student@123
  student12 / student@123

Faculty (10 logins):
  faculty1  / faculty@123
  faculty2  / faculty@123
  faculty3  / faculty@123
  faculty4  / faculty@123
  faculty5  / faculty@123
  faculty6  / faculty@123
  faculty7  / faculty@123
  faculty8  / faculty@123
  faculty9  / faculty@123
  faculty10 / faculty@123

Passwords are case-sensitive: use lowercase student@123 and
faculty@123. Usernames are also lowercase (no spaces).


FEATURES
--------
- Login with admin, faculty and student roles
- Dashboard with counts and recent activity
- Students, faculty, departments, courses, subjects
- Attendance marking and attendance percentage
- Exams and results
- Fees and payments
- Timetable
- Notices and events
- Library issue and return
- Complaints with admin reply
- Simple table reports
- College settings and own profile edit


IF SOMETHING DOES NOT WORK
--------------------------
- Make sure MySQL is running in XAMPP (green light).
- Check the DB settings at the top of app.py:
  host 127.0.0.1, user root, password empty, database college_erp_simple.
- If port 3306 is busy, stop the other MySQL service.
- Import database.sql again if tables are missing.
