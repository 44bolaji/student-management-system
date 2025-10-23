# Student Management System (Flask + SQLite)

Author: Samuel Owolabi

## Overview
I built this backend project to practice and demonstrate my skills in database management and REST API development.
It manages students, instructors, courses, and enrollments while automatically computing GPAs based on grades and course credits.

The project is designed to show my ability to work with relational databases, create well-structured APIs, and use modern Python tools like Flask and SQLAlchemy.

## Features
- CRUD for Students, Instructors, Courses, Enrollments
- GPA calculation per student (credit-weighted)
- Search/filter students
- Sample seed data for easy testing
- Lightweight, easy to extend

## Tech Stack
Language: Python
Framework: Flask
Database: SQLite (can be switched to PostgreSQL)
ORM: SQLAlchemy
Environment Management: python-dotenv
Version Control: Git and GitHub

## Database Design
Entities:
Student: Basic student data and year of study.
Instructor: Instructor name, email, and department.
Course: Course details, credit hours, and instructor.
Enrollment: Links students and courses while storing term, year, and grades.

Schema Relationships:
One instructor → Many courses
One student → Many enrollments
One course → Many enrollments

## Future Improvements
Add authentication and role-based access (Admin, Instructor, Student)
Create a small frontend using React or Streamlit
Move the database to PostgreSQL for production use
Add reporting and export features (PDF/CSV)

##  Notes
This project represents how I approach backend development in a practical, organized way.
I focused on writing clean and well-structured code that is easy to test, understand, and extend.
Every part of the system — from the database models to the API routes — follows a logical flow, making it easier to maintain or scale in the future.
It also shows how I think about data relationships in real-world systems.
For example, the way students, courses, and enrollments are connected demonstrates a solid understanding of how databases store and link information. 
Finally, I made sure the API includes clear documentation and simple endpoints so anyone can run and test it easily.
This reflects my ability to build software that’s not only functional but also readable, reusable, and professional — the same mindset I would bring to a real development or data engineering role.

## Run Locally
```bash
# Windows PowerShell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python app.py
# optional: load sample data
python seed_data.py

App starts at: http://127.0.0.1:5000

##Endpoints (examples)
GET /students
POST /students
GET /students/{id}
PUT /students/{id}
DELETE /students/{id}
GET /students/{id}/gpa
GET /students/count
GET /about



