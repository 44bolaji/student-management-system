import os
from flask import Flask, request, jsonify, abort
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("SQLALCHEMY_DATABASE_URI", "sqlite:///sms.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-secret")

db = SQLAlchemy(app)

# --- Models ---
class Student(db.Model):
    __tablename__ = "students"
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(80), nullable=False)
    last_name = db.Column(db.String(80), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    year = db.Column(db.Integer, nullable=False)

    enrollments = db.relationship("Enrollment", back_populates="student", cascade="all, delete-orphan")

class Instructor(db.Model):
    __tablename__ = "instructors"
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(80), nullable=False)
    last_name = db.Column(db.String(80), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    department = db.Column(db.String(80), nullable=False)

    courses = db.relationship("Course", back_populates="instructor")

class Course(db.Model):
    __tablename__ = "courses"
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(16), nullable=False, unique=True, index=True)
    title = db.Column(db.String(200), nullable=False)
    credits = db.Column(db.Float, nullable=False, default=3.0)
    instructor_id = db.Column(db.Integer, db.ForeignKey("instructors.id"), nullable=True)

    instructor = db.relationship("Instructor", back_populates="courses")
    enrollments = db.relationship("Enrollment", back_populates="course", cascade="all, delete-orphan")

class Enrollment(db.Model):
    __tablename__ = "enrollments"
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("students.id"), nullable=False, index=True)
    course_id = db.Column(db.Integer, db.ForeignKey("courses.id"), nullable=False, index=True)
    term = db.Column(db.String(16), nullable=False)  # e.g., Fall, Winter
    year = db.Column(db.Integer, nullable=False)
    grade_letter = db.Column(db.String(2), nullable=True)  # e.g., A, B+, C
    grade_points = db.Column(db.Float, nullable=True)      # 4.0 scale

    student = db.relationship("Student", back_populates="enrollments")
    course = db.relationship("Course", back_populates="enrollments")

with app.app_context():
    db.create_all()

# --- Helpers ---
def student_to_dict(s: Student):
    return {
        "id": s.id,
        "first_name": s.first_name,
        "last_name": s.last_name,
        "email": s.email,
        "year": s.year,
    }

def instructor_to_dict(i: Instructor):
    return {
        "id": i.id,
        "first_name": i.first_name,
        "last_name": i.last_name,
        "email": i.email,
        "department": i.department,
    }

def course_to_dict(c: Course):
    return {
        "id": c.id,
        "code": c.code,
        "title": c.title,
        "credits": c.credits,
        "instructor_id": c.instructor_id,
    }

def enrollment_to_dict(e: Enrollment):
    return {
        "id": e.id,
        "student_id": e.student_id,
        "course_id": e.course_id,
        "term": e.term,
        "year": e.year,
        "grade_letter": e.grade_letter,
        "grade_points": e.grade_points,
    }

# --- Routes: Students ---
@app.post("/students")
def create_student():
    data = request.get_json(force=True)
    required = ["first_name", "last_name", "email", "year"]
    if not all(k in data for k in required):
        abort(400, "Missing required fields")
    s = Student(
        first_name=data["first_name"],
        last_name=data["last_name"],
        email=data["email"],
        year=int(data.get("year", 1))
    )
    db.session.add(s)
    db.session.commit()
    return jsonify(student_to_dict(s)), 201

@app.get("/students")
def list_students():
    q = request.args.get("q")
    query = Student.query
    if q:
        like = f"%{q}%"
        query = query.filter(
            db.or_(
                Student.first_name.ilike(like),
                Student.last_name.ilike(like),
                Student.email.ilike(like),
            )
        )
    items = [student_to_dict(s) for s in query.order_by(Student.id.desc()).all()]
    return jsonify(items), 200

@app.get("/students/<int:student_id>")
def get_student(student_id):
    s = Student.query.get_or_404(student_id)
    return jsonify(student_to_dict(s)), 200

@app.put("/students/<int:student_id>")
def update_student(student_id):
    s = Student.query.get_or_404(student_id)
    data = request.get_json(force=True)
    for field in ["first_name", "last_name", "email", "year"]:
        if field in data:
            setattr(s, field, data[field] if field != "year" else int(data[field]))
    db.session.commit()
    return jsonify(student_to_dict(s)), 200

@app.delete("/students/<int:student_id>")
def delete_student(student_id):
    s = Student.query.get_or_404(student_id)
    db.session.delete(s)
    db.session.commit()
    return jsonify({"deleted": student_id}), 200

@app.get("/students/<int:student_id>/gpa")
def student_gpa(student_id):
    s = Student.query.get_or_404(student_id)
    # Weighted by course credits
    rows = (
        db.session.query(Enrollment.grade_points, Course.credits)
        .join(Course, Enrollment.course_id == Course.id)
        .filter(Enrollment.student_id == s.id, Enrollment.grade_points.isnot(None))
        .all()
    )
    if not rows:
        return jsonify({"student_id": s.id, "gpa": None, "message": "No graded enrollments"}), 200
    total_points = sum(gp * cr for gp, cr in rows)
    total_credits = sum(cr for _, cr in rows)
    gpa = round(total_points / total_credits, 3) if total_credits else None
    return jsonify({"student_id": s.id, "gpa": gpa, "credits_counted": total_credits}), 200

# --- Routes: Instructors ---
@app.post("/instructors")
def create_instructor():
    data = request.get_json(force=True)
    required = ["first_name", "last_name", "email", "department"]
    if not all(k in data for k in required):
        abort(400, "Missing required fields")
    i = Instructor(**data)
    db.session.add(i)
    db.session.commit()
    return jsonify(instructor_to_dict(i)), 201

@app.get("/instructors")
def list_instructors():
    items = [instructor_to_dict(i) for i in Instructor.query.order_by(Instructor.id.desc()).all()]
    return jsonify(items), 200

@app.get("/instructors/<int:instructor_id>")
def get_instructor(instructor_id):
    i = Instructor.query.get_or_404(instructor_id)
    return jsonify(instructor_to_dict(i)), 200

@app.put("/instructors/<int:instructor_id>")
def update_instructor(instructor_id):
    i = Instructor.query.get_or_404(instructor_id)
    data = request.get_json(force=True)
    for field in ["first_name", "last_name", "email", "department"]:
        if field in data:
            setattr(i, field, data[field])
    db.session.commit()
    return jsonify(instructor_to_dict(i)), 200

@app.delete("/instructors/<int:instructor_id>")
def delete_instructor(instructor_id):
    i = Instructor.query.get_or_404(instructor_id)
    db.session.delete(i)
    db.session.commit()
    return jsonify({"deleted": instructor_id}), 200

# --- Routes: Courses ---
@app.post("/courses")
def create_course():
    data = request.get_json(force=True)
    required = ["code", "title", "credits"]
    if not all(k in data for k in required):
        abort(400, "Missing required fields")
    c = Course(
        code=data["code"],
        title=data["title"],
        credits=float(data.get("credits", 3.0)),
        instructor_id=data.get("instructor_id"),
    )
    db.session.add(c)
    db.session.commit()
    return jsonify(course_to_dict(c)), 201

@app.get("/courses")
def list_courses():
    items = [course_to_dict(c) for c in Course.query.order_by(Course.id.desc()).all()]
    return jsonify(items), 200

@app.get("/courses/<int:course_id>")
def get_course(course_id):
    c = Course.query.get_or_404(course_id)
    return jsonify(course_to_dict(c)), 200

@app.put("/courses/<int:course_id>")
def update_course(course_id):
    c = Course.query.get_or_404(course_id)
    data = request.get_json(force=True)
    for field in ["code", "title", "credits", "instructor_id"]:
        if field in data:
            setattr(c, field, float(data[field]) if field == "credits" else data[field])
    db.session.commit()
    return jsonify(course_to_dict(c)), 200

@app.delete("/courses/<int:course_id>")
def delete_course(course_id):
    c = Course.query.get_or_404(course_id)
    db.session.delete(c)
    db.session.commit()
    return jsonify({"deleted": course_id}), 200

# --- Routes: Enrollments ---
@app.post("/enrollments")
def create_enrollment():
    data = request.get_json(force=True)
    required = ["student_id", "course_id", "term", "year"]
    if not all(k in data for k in required):
        abort(400, "Missing required fields")
    e = Enrollment(
        student_id=int(data["student_id"]),
        course_id=int(data["course_id"]),
        term=data["term"],
        year=int(data["year"]),
        grade_letter=data.get("grade_letter"),
        grade_points=float(data["grade_points"]) if data.get("grade_points") is not None else None
    )
    db.session.add(e)
    db.session.commit()
    return jsonify(enrollment_to_dict(e)), 201

@app.get("/enrollments")
def list_enrollments():
    query = Enrollment.query
    # Optional filters
    if (sid := request.args.get("student_id")):
        query = query.filter(Enrollment.student_id == int(sid))
    if (cid := request.args.get("course_id")):
        query = query.filter(Enrollment.course_id == int(cid))
    if (term := request.args.get("term")):
        query = query.filter(Enrollment.term.ilike(term))
    if (yr := request.args.get("year")):
        query = query.filter(Enrollment.year == int(yr))
    items = [enrollment_to_dict(e) for e in query.order_by(Enrollment.id.desc()).all()]
    return jsonify(items), 200

@app.delete("/enrollments/<int:enrollment_id>")
def delete_enrollment(enrollment_id):
    e = Enrollment.query.get_or_404(enrollment_id)
    db.session.delete(e)
    db.session.commit()
    return jsonify({"deleted": enrollment_id}), 200

if __name__ == "__main__":
    app.run(debug=True)
