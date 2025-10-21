from app import db, Student, Instructor, Course, Enrollment, app

def seed():
    with app.app_context():
        db.drop_all()
        db.create_all()

        # Instructors
        i1 = Instructor(first_name="Grace", last_name="Hopper", email="grace@uni.edu", department="CS")
        i2 = Instructor(first_name="Edsger", last_name="Dijkstra", email="edsger@uni.edu", department="CS")
        db.session.add_all([i1, i2])

        # Students
        s1 = Student(first_name="Ada", last_name="Lovelace", email="ada@uni.edu", year=3)
        s2 = Student(first_name="Alan", last_name="Turing", email="alan@uni.edu", year=2)
        db.session.add_all([s1, s2])
        db.session.flush()

        # Courses
        c1 = Course(code="CS101", title="Intro to CS", credits=3, instructor_id=1)
        c2 = Course(code="CS201", title="Data Structures", credits=4, instructor_id=2)
        c3 = Course(code="CS301", title="Databases", credits=3, instructor_id=1)
        db.session.add_all([c1, c2, c3])
        db.session.flush()

        # Enrollments (with grades)
        e1 = Enrollment(student_id=s1.id, course_id=c1.id, term="Fall", year=2025, grade_letter="A", grade_points=4.0)
        e2 = Enrollment(student_id=s1.id, course_id=c2.id, term="Fall", year=2025, grade_letter="B+", grade_points=3.3)
        e3 = Enrollment(student_id=s2.id, course_id=c1.id, term="Fall", year=2025, grade_letter="A-", grade_points=3.7)
        db.session.add_all([e1, e2, e3])

        db.session.commit()
        print("Seeded database with sample data.")

if __name__ == "__main__":
    seed()
