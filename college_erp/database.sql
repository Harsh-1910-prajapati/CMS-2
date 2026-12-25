-- College ERP database
-- XAMPP MySQL (phpMyAdmin) me is file ko import karein
-- Database name: college_erp_simple

CREATE DATABASE IF NOT EXISTS college_erp_simple;
USE college_erp_simple;

DROP TABLE IF EXISTS activity;
DROP TABLE IF EXISTS complaints;
DROP TABLE IF EXISTS issued_books;
DROP TABLE IF EXISTS books;
DROP TABLE IF EXISTS events;
DROP TABLE IF EXISTS notices;
DROP TABLE IF EXISTS timetable;
DROP TABLE IF EXISTS results;
DROP TABLE IF EXISTS exams;
DROP TABLE IF EXISTS attendance;
DROP TABLE IF EXISTS fees;
DROP TABLE IF EXISTS subjects;
DROP TABLE IF EXISTS students;
DROP TABLE IF EXISTS faculty;
DROP TABLE IF EXISTS courses;
DROP TABLE IF EXISTS departments;
DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS settings;

CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL,
    name VARCHAR(100),
    email VARCHAR(100),
    phone VARCHAR(20)
);

CREATE TABLE departments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    code VARCHAR(20),
    hod VARCHAR(100)
);

CREATE TABLE courses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    code VARCHAR(20),
    dept_id INT,
    duration INT,
    FOREIGN KEY (dept_id) REFERENCES departments(id) ON DELETE SET NULL
);

CREATE TABLE faculty (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100),
    phone VARCHAR(20),
    dept_id INT,
    designation VARCHAR(50),
    user_id INT,
    FOREIGN KEY (dept_id) REFERENCES departments(id) ON DELETE SET NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

CREATE TABLE students (
    id INT AUTO_INCREMENT PRIMARY KEY,
    roll_no VARCHAR(20) NOT NULL UNIQUE,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100),
    phone VARCHAR(20),
    dept_id INT,
    course_id INT,
    semester INT,
    user_id INT,
    FOREIGN KEY (dept_id) REFERENCES departments(id) ON DELETE SET NULL,
    FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE SET NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

CREATE TABLE subjects (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    code VARCHAR(20),
    course_id INT,
    semester INT,
    faculty_id INT,
    FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE SET NULL,
    FOREIGN KEY (faculty_id) REFERENCES faculty(id) ON DELETE SET NULL
);

CREATE TABLE attendance (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    subject_id INT NOT NULL,
    att_date DATE NOT NULL,
    status VARCHAR(10) NOT NULL,
    marked_by VARCHAR(100),
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
    FOREIGN KEY (subject_id) REFERENCES subjects(id) ON DELETE CASCADE
);

CREATE TABLE exams (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    subject_id INT,
    exam_date DATE NOT NULL,
    max_marks INT DEFAULT 100,
    FOREIGN KEY (subject_id) REFERENCES subjects(id) ON DELETE CASCADE
);

CREATE TABLE results (
    id INT AUTO_INCREMENT PRIMARY KEY,
    exam_id INT NOT NULL,
    student_id INT NOT NULL,
    marks INT,
    grade VARCHAR(5),
    FOREIGN KEY (exam_id) REFERENCES exams(id) ON DELETE CASCADE,
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
);

CREATE TABLE fees (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    total_amount DECIMAL(10,2) DEFAULT 0,
    paid_amount DECIMAL(10,2) DEFAULT 0,
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
);

CREATE TABLE timetable (
    id INT AUTO_INCREMENT PRIMARY KEY,
    course_id INT,
    subject_id INT,
    day_name VARCHAR(15),
    start_time VARCHAR(10),
    end_time VARCHAR(10),
    room VARCHAR(20),
    faculty_id INT,
    FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE SET NULL,
    FOREIGN KEY (subject_id) REFERENCES subjects(id) ON DELETE SET NULL,
    FOREIGN KEY (faculty_id) REFERENCES faculty(id) ON DELETE SET NULL
);

CREATE TABLE notices (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(150) NOT NULL,
    message TEXT,
    posted_on DATE
);

CREATE TABLE events (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(150) NOT NULL,
    description TEXT,
    event_date DATE,
    venue VARCHAR(100)
);

CREATE TABLE books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(150) NOT NULL,
    author VARCHAR(100),
    isbn VARCHAR(30),
    total_copies INT DEFAULT 1,
    available INT DEFAULT 1
);

CREATE TABLE issued_books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    book_id INT NOT NULL,
    student_id INT NOT NULL,
    issue_date DATE NOT NULL,
    return_date DATE,
    status VARCHAR(20) DEFAULT 'issued',
    FOREIGN KEY (book_id) REFERENCES books(id) ON DELETE CASCADE,
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
);

CREATE TABLE complaints (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    subject VARCHAR(150) NOT NULL,
    message TEXT,
    reply TEXT,
    status VARCHAR(20) DEFAULT 'open',
    created_on DATE,
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
);

CREATE TABLE settings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    college_name VARCHAR(150),
    academic_year VARCHAR(20)
);

CREATE TABLE activity (
    id INT AUTO_INCREMENT PRIMARY KEY,
    message VARCHAR(255),
    activity_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ---------------- sample users ----------------
-- Admin:   admin / Admin@123
-- Students: student1 ... student12 / student@123
-- Faculty:  faculty1 ... faculty10 / faculty@123
INSERT INTO users (id, username, password, role, name, email, phone) VALUES
(1, 'admin', 'pbkdf2:sha256:600000$0Hk92V2mmHW6z7Ny$7ef0cbd35f5fdd2e01ed46237a2f4e0804cecd181f9f74ce8e9513ebaea28f45', 'admin', 'College Admin', 'admin@college.edu', '9876500001'),
(2, 'faculty1', 'pbkdf2:sha256:600000$5DxhklDHbb5gmhsG$0665fabcdfd94953529801ebb930497ac3a18ee0bb2eacca7404ff84274009e2', 'faculty', 'Dr. Meera Nair', 'meera@college.edu', '9876500002'),
(3, 'student1', 'pbkdf2:sha256:600000$r1xCPQ8gbrGSJv6X$92ea98be6181e22c71e4bbbbc4c3ccf486c9dadc92a5c78dfb95ca2bcc60dc16', 'student', 'Rohan Sharma', 'rohan@college.edu', '9876500003'),
(4, 'student2', 'pbkdf2:sha256:600000$r1xCPQ8gbrGSJv6X$92ea98be6181e22c71e4bbbbc4c3ccf486c9dadc92a5c78dfb95ca2bcc60dc16', 'student', 'Priya Patel', 'priya@college.edu', '9876510001'),
(5, 'student3', 'pbkdf2:sha256:600000$r1xCPQ8gbrGSJv6X$92ea98be6181e22c71e4bbbbc4c3ccf486c9dadc92a5c78dfb95ca2bcc60dc16', 'student', 'Aman Verma', 'aman@college.edu', '9876510002'),
(6, 'student4', 'pbkdf2:sha256:600000$r1xCPQ8gbrGSJv6X$92ea98be6181e22c71e4bbbbc4c3ccf486c9dadc92a5c78dfb95ca2bcc60dc16', 'student', 'Sneha Reddy', 'sneha@college.edu', '9876510003'),
(7, 'student5', 'pbkdf2:sha256:600000$r1xCPQ8gbrGSJv6X$92ea98be6181e22c71e4bbbbc4c3ccf486c9dadc92a5c78dfb95ca2bcc60dc16', 'student', 'Karan Mehta', 'karan@college.edu', '9876510004'),
(8, 'student6', 'pbkdf2:sha256:600000$r1xCPQ8gbrGSJv6X$92ea98be6181e22c71e4bbbbc4c3ccf486c9dadc92a5c78dfb95ca2bcc60dc16', 'student', 'Divya Nair', 'divya@college.edu', '9876510005'),
(9, 'student7', 'pbkdf2:sha256:600000$r1xCPQ8gbrGSJv6X$92ea98be6181e22c71e4bbbbc4c3ccf486c9dadc92a5c78dfb95ca2bcc60dc16', 'student', 'Nikhil Joshi', 'nikhil@college.edu', '9876510006'),
(10, 'student8', 'pbkdf2:sha256:600000$r1xCPQ8gbrGSJv6X$92ea98be6181e22c71e4bbbbc4c3ccf486c9dadc92a5c78dfb95ca2bcc60dc16', 'student', 'Ananya Das', 'ananya@college.edu', '9876510007'),
(11, 'student9', 'pbkdf2:sha256:600000$r1xCPQ8gbrGSJv6X$92ea98be6181e22c71e4bbbbc4c3ccf486c9dadc92a5c78dfb95ca2bcc60dc16', 'student', 'Saurabh Yadav', 'saurabh@college.edu', '9876510008'),
(12, 'student10', 'pbkdf2:sha256:600000$r1xCPQ8gbrGSJv6X$92ea98be6181e22c71e4bbbbc4c3ccf486c9dadc92a5c78dfb95ca2bcc60dc16', 'student', 'Isha Kapoor', 'isha@college.edu', '9876510009'),
(13, 'student11', 'pbkdf2:sha256:600000$r1xCPQ8gbrGSJv6X$92ea98be6181e22c71e4bbbbc4c3ccf486c9dadc92a5c78dfb95ca2bcc60dc16', 'student', 'Ravi Kumar', 'ravi@college.edu', '9876510010'),
(14, 'student12', 'pbkdf2:sha256:600000$r1xCPQ8gbrGSJv6X$92ea98be6181e22c71e4bbbbc4c3ccf486c9dadc92a5c78dfb95ca2bcc60dc16', 'student', 'Tanvi Shah', 'tanvi@college.edu', '9876510011'),
(15, 'faculty2', 'pbkdf2:sha256:600000$5DxhklDHbb5gmhsG$0665fabcdfd94953529801ebb930497ac3a18ee0bb2eacca7404ff84274009e2', 'faculty', 'Dr. Arjun Rao', 'arjun@college.edu', '9876500004'),
(16, 'faculty3', 'pbkdf2:sha256:600000$5DxhklDHbb5gmhsG$0665fabcdfd94953529801ebb930497ac3a18ee0bb2eacca7404ff84274009e2', 'faculty', 'Dr. Kavita Menon', 'kavita@college.edu', '9876500005'),
(17, 'faculty4', 'pbkdf2:sha256:600000$5DxhklDHbb5gmhsG$0665fabcdfd94953529801ebb930497ac3a18ee0bb2eacca7404ff84274009e2', 'faculty', 'Dr. Suresh Patil', 'suresh@college.edu', '9876500006'),
(18, 'faculty5', 'pbkdf2:sha256:600000$5DxhklDHbb5gmhsG$0665fabcdfd94953529801ebb930497ac3a18ee0bb2eacca7404ff84274009e2', 'faculty', 'Dr. Anil Kulkarni', 'anil@college.edu', '9876500007'),
(19, 'faculty6', 'pbkdf2:sha256:600000$5DxhklDHbb5gmhsG$0665fabcdfd94953529801ebb930497ac3a18ee0bb2eacca7404ff84274009e2', 'faculty', 'Dr. Ritu Jain', 'ritu@college.edu', '9876500008'),
(20, 'faculty7', 'pbkdf2:sha256:600000$5DxhklDHbb5gmhsG$0665fabcdfd94953529801ebb930497ac3a18ee0bb2eacca7404ff84274009e2', 'faculty', 'Prof. Neha Gupta', 'neha@college.edu', '9876500009'),
(21, 'faculty8', 'pbkdf2:sha256:600000$5DxhklDHbb5gmhsG$0665fabcdfd94953529801ebb930497ac3a18ee0bb2eacca7404ff84274009e2', 'faculty', 'Prof. Vikram Singh', 'vikram@college.edu', '9876500010'),
(22, 'faculty9', 'pbkdf2:sha256:600000$5DxhklDHbb5gmhsG$0665fabcdfd94953529801ebb930497ac3a18ee0bb2eacca7404ff84274009e2', 'faculty', 'Prof. Pooja Iyer', 'pooja@college.edu', '9876500011'),
(23, 'faculty10', 'pbkdf2:sha256:600000$5DxhklDHbb5gmhsG$0665fabcdfd94953529801ebb930497ac3a18ee0bb2eacca7404ff84274009e2', 'faculty', 'Prof. Rahul Verma', 'rahul@college.edu', '9876500012');

-- ---------------- departments ----------------
INSERT INTO departments (id, name, code, hod) VALUES
(1, 'Computer Science', 'CSE', 'Dr. Meera Nair'),
(2, 'Information Technology', 'IT', 'Dr. Arjun Rao'),
(3, 'Electronics', 'ECE', 'Dr. Kavita Menon'),
(4, 'Mechanical', 'ME', 'Dr. Suresh Patil'),
(5, 'Civil', 'CE', 'Dr. Anil Kulkarni'),
(6, 'Business Administration', 'BBA', 'Dr. Ritu Jain');

-- ---------------- courses ----------------
INSERT INTO courses (id, name, code, dept_id, duration) VALUES
(1, 'B.Tech Computer Science', 'CSE101', 1, 4),
(2, 'B.Tech Information Technology', 'IT101', 2, 4),
(3, 'B.Tech Electronics', 'ECE101', 3, 4),
(4, 'B.Tech Mechanical', 'ME101', 4, 4),
(5, 'B.Tech Civil', 'CE101', 5, 4),
(6, 'BBA', 'BBA101', 6, 3);

-- ---------------- faculty ----------------
INSERT INTO faculty (id, name, email, phone, dept_id, designation, user_id) VALUES
(1, 'Dr. Meera Nair', 'meera@college.edu', '9876500002', 1, 'Professor', 2),
(2, 'Dr. Arjun Rao', 'arjun@college.edu', '9876500004', 2, 'Professor', 15),
(3, 'Dr. Kavita Menon', 'kavita@college.edu', '9876500005', 3, 'Associate Professor', 16),
(4, 'Dr. Suresh Patil', 'suresh@college.edu', '9876500006', 4, 'Professor', 17),
(5, 'Dr. Anil Kulkarni', 'anil@college.edu', '9876500007', 5, 'Assistant Professor', 18),
(6, 'Dr. Ritu Jain', 'ritu@college.edu', '9876500008', 6, 'Professor', 19),
(7, 'Prof. Neha Gupta', 'neha@college.edu', '9876500009', 1, 'Assistant Professor', 20),
(8, 'Prof. Vikram Singh', 'vikram@college.edu', '9876500010', 2, 'Assistant Professor', 21),
(9, 'Prof. Pooja Iyer', 'pooja@college.edu', '9876500011', 3, 'Assistant Professor', 22),
(10, 'Prof. Rahul Verma', 'rahul@college.edu', '9876500012', 1, 'Lab Instructor', 23);

-- ---------------- students ----------------
INSERT INTO students (id, roll_no, name, email, phone, dept_id, course_id, semester, user_id) VALUES
(1, 'CS2023001', 'Rohan Sharma', 'rohan@college.edu', '9876500003', 1, 1, 5, 3),
(2, 'CS2023002', 'Priya Patel', 'priya@college.edu', '9876510001', 1, 1, 5, 4),
(3, 'CS2023003', 'Aman Verma', 'aman@college.edu', '9876510002', 1, 1, 5, 5),
(4, 'IT2023001', 'Sneha Reddy', 'sneha@college.edu', '9876510003', 2, 2, 5, 6),
(5, 'IT2023002', 'Karan Mehta', 'karan@college.edu', '9876510004', 2, 2, 5, 7),
(6, 'IT2023003', 'Divya Nair', 'divya@college.edu', '9876510005', 2, 2, 5, 8),
(7, 'EC2023001', 'Nikhil Joshi', 'nikhil@college.edu', '9876510006', 3, 3, 5, 9),
(8, 'EC2023002', 'Ananya Das', 'ananya@college.edu', '9876510007', 3, 3, 5, 10),
(9, 'ME2023001', 'Saurabh Yadav', 'saurabh@college.edu', '9876510008', 4, 4, 5, 11),
(10, 'ME2023002', 'Isha Kapoor', 'isha@college.edu', '9876510009', 4, 4, 5, 12),
(11, 'CE2023001', 'Ravi Kumar', 'ravi@college.edu', '9876510010', 5, 5, 5, 13),
(12, 'BB2023001', 'Tanvi Shah', 'tanvi@college.edu', '9876510011', 6, 6, 3, 14);

-- ---------------- subjects ----------------
INSERT INTO subjects (id, name, code, course_id, semester, faculty_id) VALUES
(1, 'Data Structures', 'CS201', 1, 3, 7),
(2, 'Database Systems', 'CS301', 1, 5, 1),
(3, 'Operating Systems', 'CS302', 1, 5, 10),
(4, 'Computer Networks', 'CS303', 1, 5, 1),
(5, 'Web Technology', 'IT301', 2, 5, 8),
(6, 'Java Programming', 'IT302', 2, 5, 2),
(7, 'Digital Electronics', 'EC301', 3, 5, 3),
(8, 'Signals and Systems', 'EC302', 3, 5, 9),
(9, 'Thermodynamics', 'ME301', 4, 5, 4),
(10, 'Fluid Mechanics', 'ME302', 4, 5, 4),
(11, 'Structural Analysis', 'CE301', 5, 5, 5),
(12, 'Business Statistics', 'BB301', 6, 3, 6);

-- ---------------- attendance ----------------
INSERT INTO attendance (student_id, subject_id, att_date, status, marked_by) VALUES
(1, 1, '2026-11-02', 'present', 'Prof. Neha Gupta'),
(1, 2, '2026-11-02', 'present', 'Dr. Meera Nair'),
(1, 3, '2026-11-03', 'absent', 'Prof. Rahul Verma'),
(1, 1, '2026-11-04', 'late', 'Prof. Neha Gupta'),
(1, 2, '2026-11-05', 'present', 'Dr. Meera Nair'),
(1, 3, '2026-11-06', 'present', 'Prof. Rahul Verma'),
(2, 1, '2026-11-02', 'present', 'Prof. Neha Gupta'),
(2, 2, '2026-11-02', 'present', 'Dr. Meera Nair'),
(2, 3, '2026-11-03', 'present', 'Prof. Rahul Verma'),
(2, 1, '2026-11-04', 'absent', 'Prof. Neha Gupta'),
(2, 2, '2026-11-05', 'present', 'Dr. Meera Nair'),
(3, 1, '2026-11-02', 'present', 'Prof. Neha Gupta'),
(3, 2, '2026-11-02', 'absent', 'Dr. Meera Nair'),
(3, 3, '2026-11-03', 'present', 'Prof. Rahul Verma'),
(3, 1, '2026-11-04', 'present', 'Prof. Neha Gupta'),
(4, 5, '2026-11-02', 'present', 'Prof. Vikram Singh'),
(4, 6, '2026-11-02', 'late', 'Dr. Arjun Rao'),
(4, 5, '2026-11-04', 'present', 'Prof. Vikram Singh'),
(4, 6, '2026-11-05', 'present', 'Dr. Arjun Rao'),
(5, 5, '2026-11-02', 'absent', 'Prof. Vikram Singh'),
(5, 6, '2026-11-03', 'present', 'Dr. Arjun Rao'),
(5, 5, '2026-11-06', 'absent', 'Prof. Vikram Singh'),
(7, 7, '2026-11-02', 'present', 'Dr. Kavita Menon'),
(7, 8, '2026-11-03', 'present', 'Prof. Pooja Iyer'),
(7, 7, '2026-11-05', 'late', 'Dr. Kavita Menon');

-- ---------------- exams + results ----------------
INSERT INTO exams (id, name, subject_id, exam_date, max_marks) VALUES
(1, 'Mid Term - Data Structures', 1, '2026-11-10', 100),
(2, 'Mid Term - Database Systems', 2, '2026-11-12', 100),
(3, 'Mid Term - Operating Systems', 3, '2026-11-14', 100),
(4, 'Mid Term - Web Technology', 5, '2026-11-16', 100),
(5, 'Database Practical', 2, '2026-12-05', 50);

INSERT INTO results (exam_id, student_id, marks, grade) VALUES
(1, 1, 82, 'A'),
(2, 1, 74, 'B'),
(3, 1, 88, 'A'),
(1, 2, 65, 'C'),
(2, 2, 71, 'B'),
(3, 3, 90, 'A'),
(4, 4, 79, 'B'),
(4, 5, 58, 'D'),
(5, 1, 44, 'A');

-- ---------------- fees ----------------
INSERT INTO fees (student_id, total_amount, paid_amount) VALUES
(1, 50000, 50000),
(2, 50000, 35000),
(3, 50000, 20000),
(4, 50000, 50000),
(5, 50000, 25000),
(6, 50000, 30000),
(7, 50000, 45000),
(8, 50000, 15000),
(9, 50000, 50000),
(10, 50000, 40000),
(11, 50000, 10000),
(12, 40000, 35000);

-- ---------------- timetable ----------------
INSERT INTO timetable (course_id, subject_id, day_name, start_time, end_time, room, faculty_id) VALUES
(1, 1, 'Monday', '09:00', '10:00', 'A-101', 7),
(1, 2, 'Monday', '10:00', '11:00', 'A-101', 1),
(1, 3, 'Tuesday', '09:00', '10:00', 'A-102', 10),
(1, 4, 'Tuesday', '11:00', '12:00', 'A-102', 1),
(1, 1, 'Wednesday', '09:00', '10:00', 'A-101', 7),
(1, 2, 'Wednesday', '10:00', '11:00', 'Lab-1', 1),
(1, 3, 'Thursday', '10:00', '11:00', 'A-102', 10),
(1, 4, 'Friday', '09:00', '10:00', 'A-101', 1),
(2, 5, 'Monday', '11:00', '12:00', 'B-201', 8),
(2, 6, 'Tuesday', '10:00', '11:00', 'B-201', 2),
(2, 5, 'Thursday', '09:00', '10:00', 'Lab-2', 8),
(2, 6, 'Friday', '11:00', '12:00', 'B-202', 2);

-- ---------------- notices ----------------
INSERT INTO notices (title, message, posted_on) VALUES
('Semester Exam Form', 'Last date to fill the semester exam form is 20 December 2026.', '2026-12-01'),
('Fee Payment Reminder', 'Students with pending fees should pay before 15 January 2027.', '2026-12-05'),
('Library Book Return', 'All issued library books must be returned before the winter break.', '2026-12-08'),
('Guest Lecture on AI', 'A guest lecture on Artificial Intelligence will be held on 18 December.', '2026-12-10'),
('Holiday Notice', 'The college will remain closed on 25 December for Christmas.', '2026-12-11'),
('Sports Day', 'Annual sports day registrations are open till 10 January.', '2026-12-12');

-- ---------------- events ----------------
INSERT INTO events (title, description, event_date, venue) VALUES
('Tech Fest 2027', 'Coding, robotics and project competitions for all departments.', '2027-01-20', 'Main Auditorium'),
('Annual Sports Day', 'Inter department sports competitions and prize distribution.', '2027-01-28', 'College Ground'),
('Industrial Visit', 'One day industrial visit for final year students.', '2027-02-05', 'Pune'),
('Cultural Night', 'Music, dance and drama performances by students.', '2027-02-14', 'Open Air Theatre'),
('Placement Drive', 'Campus placement drive for 2027 passing out batch.', '2027-03-02', 'Seminar Hall');

-- ---------------- library ----------------
INSERT INTO books (id, title, author, isbn, total_copies, available) VALUES
(1, 'Introduction to Algorithms', 'Thomas H. Cormen', '9780262033848', 5, 4),
(2, 'Database System Concepts', 'Abraham Silberschatz', '9780078022159', 4, 4),
(3, 'Operating System Concepts', 'Peter B. Galvin', '9781118063330', 3, 3),
(4, 'Computer Networks', 'Andrew S. Tanenbaum', '9780132126953', 6, 5),
(5, 'Head First Java', 'Kathy Sierra', '9780596009205', 4, 3),
(6, 'Clean Code', 'Robert C. Martin', '9780132350884', 3, 3),
(7, 'Let Us C', 'Yashavant Kanetkar', '9788183331630', 5, 5),
(8, 'Engineering Mathematics', 'B. S. Grewal', '9788193328491', 8, 8),
(9, 'Thermodynamics', 'P. K. Nag', '9789332901131', 4, 4),
(10, 'Business Communication', 'Meenakshi Raman', '9780199459230', 3, 3);

INSERT INTO issued_books (id, book_id, student_id, issue_date, return_date, status) VALUES
(1, 1, 1, '2026-11-20', NULL, 'issued'),
(2, 3, 2, '2026-10-01', '2026-10-15', 'returned'),
(3, 5, 4, '2026-11-25', NULL, 'issued'),
(4, 2, 5, '2026-09-10', '2026-09-24', 'returned'),
(5, 7, 1, '2026-08-05', '2026-08-19', 'returned'),
(6, 4, 7, '2026-12-01', NULL, 'issued');

-- ---------------- complaints ----------------
INSERT INTO complaints (student_id, subject, message, reply, status, created_on) VALUES
(1, 'Hostel Wi-Fi is very slow', 'Internet speed in hostel block B is very poor at night.', 'The IT team will check the routers this week.', 'closed', '2026-11-18'),
(2, 'Library timing', 'Please open the library on Sunday during exams.', NULL, 'open', '2026-12-02'),
(4, 'Canteen food quality', 'Food quality in the canteen has gone down recently.', 'We have spoken to the canteen owner.', 'closed', '2026-11-25'),
(5, 'Classroom projector not working', 'Projector in room B-201 is not working since Monday.', NULL, 'open', '2026-12-09');

-- ---------------- settings + activity ----------------
INSERT INTO settings (id, college_name, academic_year) VALUES
(1, 'Gujarat College', '2026-2027');

INSERT INTO activity (message) VALUES
('Database setup completed'),
('Sample data loaded successfully'),
('College Admin logged in');
