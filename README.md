# Student Management System (Flask + SQLite)

A portfolio-ready backend showcasing database design, SQL querying, and CRUD for a Student Management System.

## Features
- Normalized schema: Students, Instructors, Courses, Enrollments
- CRUD endpoints for core entities
- GPA calculation per student
- Seed script with sample data
- Ready to switch from SQLite to PostgreSQL

## Quickstart

```bash
# 1) Create a virtual env (optional but recommended)
python -m venv .venv
# Windows:
#   .venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

# 2) Install requirements
pip install -r requirements.txt

# 3) Set environment vars (or copy .env.example to .env)
cp .env.example .env

# 4) Run the dev server
python app.py
# Flask will listen on http://127.0.0.1:5000

# 5) Seed sample data (in another terminal or after first run)
python seed_data.py
```

## Entity-Relationship (ER) Overview

- Student( id, first_name, last_name, email, year )
- Instructor( id, first_name, last_name, email, department )
- Course( id, code, title, credits, instructor_id -> Instructor.id )
- Enrollment( id, student_id -> Student.id, course_id -> Course.id, term, year, grade_letter, grade_points )

`Enrollment` is the association (many-to-many) between Students and Courses with grade info.

## Endpoints (Selected)

- `POST /students` — create student
- `GET /students` — list students (with optional search query param `q`)
- `GET /students/<id>` — fetch student by id
- `PUT /students/<id>` — update student
- `DELETE /students/<id>` — delete student
- `GET /students/<id>/gpa` — compute GPA

- `POST /instructors`, `GET /instructors`, `GET/PUT/DELETE /instructors/<id>`
- `POST /courses`, `GET /courses`, `GET/PUT/DELETE /courses/<id>`
- `POST /enrollments` — enroll a student in a course with grade
- `GET /enrollments?student_id=...&term=...&year=...` — list enrollments

### GPA Definition
GPA is the weighted average of `grade_points` by `credits` across a student's enrollments:  
`sum(grade_points * course.credits) / sum(course.credits)`

## Switching to PostgreSQL
- Set `SQLALCHEMY_DATABASE_URI` to something like:
  `postgresql+psycopg2://<user>:<password>@localhost:5432/sms`
- Install `psycopg2-binary` and run migrations manually (or add Alembic).

## Sample cURL
```bash
# Create a student
curl -X POST http://127.0.0.1:5000/students -H "Content-Type: application/json" -d '{"first_name":"Ada","last_name":"Lovelace","email":"ada@uni.edu","year":3}'

# List students
curl http://127.0.0.1:5000/students

# Create a course and instructor
curl -X POST http://127.0.0.1:5000/instructors -H "Content-Type: application/json" -d '{"first_name":"Grace","last_name":"Hopper","email":"grace@uni.edu","department":"CS"}'
curl -X POST http://127.0.0.1:5000/courses -H "Content-Type: application/json" -d '{"code":"CS101","title":"Intro to CS","credits":3,"instructor_id":1}'

# Enroll with grade
curl -X POST http://127.0.0.1:5000/enrollments -H "Content-Type: application/json" -d '{"student_id":1,"course_id":1,"term":"Fall","year":2025,"grade_letter":"A","grade_points":4.0}'

# Compute GPA
curl http://127.0.0.1:5000/students/1/gpa
```

## Notes
- This is intentionally minimal and easy to extend with auth, pagination, and RBAC.
- Add indexes for commonly filtered columns (e.g., `email`, `code`, `(student_id, course_id)`).

