from flask import Flask,render_template,request, redirect
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import SQLAlchemyError

app= Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///week7_database.sqlite3"
db=SQLAlchemy(app)

class student (db.Model):
    student_id=db.Column(db.Integer,primary_key=True)
    roll_number=db.Column(db.String, unique=True, nullable=False)
    first_name=db.Column( db.String, nullable=False)
    last_name= db.Column(db.String)


class course (db.Model):
    course_id=db.Column( db.Integer, primary_key=True)
    course_code=db.Column( db.String, unique=True, nullable=False)
    course_name=db.Column( db.String,nullable=False)
    course_description=db.Column( db.String)


class enrollments (db.Model):
    enrollment_id=db.Column(db.Integer,primary_key=True)
    estudent_id=db.Column(db.Integer, db.ForeignKey("student.student_id"),nullable=False)
    ecourse_id=db.Column(db.Integer, db.ForeignKey("course.course_id"),nullable=False)


@app.route("/",methods=["GET"])
def index():
    students=student.query.all()
    return render_template("index.html",students=students)

@app.route("/student/create",methods=["GET"])
def new_student():
    return render_template("add_student.html")

@app.route("/student/create",methods=["POST"])
def n_stud():
    try:
        s=student(roll_number=request.form["roll"],
                first_name=request.form["f_name"],
                last_name=request.form["l_name"]
                )

        db.session.add(s)
        db.session.commit()
        return redirect("/")
    except SQLAlchemyError as e:
        return render_template("student_exists.html")

@app.route("/student/<int:student_id>/update",methods=["GET","POST"])
def update(student_id):
    c=course.query.all()
    s=student.query.get_or_404(student_id)
    if request.method=="GET":
        return render_template("update_student.html",student=s,courses=c)
    else:
        s.first_name=request.form["f_name"]
        s.last_name=request.form["l_name"]
        try:
            e=enrollments(estudent_id=student_id,ecourse_id=request.form["course"])
            db.session.add(e)
        except:
            pass
        db.session.commit()
        return redirect("/")
        
@app.route("/student/<int:student_id>/delete",methods=["GET"])
def delete(student_id):
    s=student.query.get_or_404(student_id)
    db.session.delete(s)
    db.session.commit()
    return redirect("/")

@app.route("/student/<int:student_id>",methods=["GET"])
def student_details(student_id):
    c = db.session.query(course).join(enrollments).filter(
    enrollments.estudent_id == student_id).all()

    s=student.query.get_or_404(student_id)
    return render_template("student_details.html",student=s,courses=c)

@app.route("/courses",methods=["GET"])
def course_page():
    c=course.query.all()
    return render_template("courses.html",courses=c)

@app.route("/course/create",methods=["GET","POST"])
def create_course():
    if request.method=="GET":
        return render_template("add_course.html")
    else:
        try:
            c=course(
                course_name=request.form["c_name"],
                course_code=request.form["code"],
                course_description=request.form["desc"]
            )
            db.session.add(c)
            db.session.commit()
            return redirect("/courses")
        except SQLAlchemyError as e:
            return render_template("course_exists.html")

@app.route("/course/<int:course_id>/update",methods=["GET","post"])
def course_update(course_id):
    c=course.query.get_or_404(course_id)
    if request.method=="GET":
        return render_template("update_course.html",course=c)
    else:
        c.course_name=request.form["c_name"]
        c.course_description=request.form["desc"]   
        db.session.commit()
        return redirect("/courses")
    
@app.route("/course/<int:course_id>/delete",methods=["GET"])
def del_course(course_id):
    c=course.query.get_or_404(course_id)
    db.session.delete(c)
    db.session.commit()
    return redirect("/courses")

@app.route("/course/<int:course_id>")
def course_details(course_id):
    c=course.query.get_or_404(course_id)
    s = db.session.query(student).join(enrollments).filter(enrollments.ecourse_id == course_id).all()
    return render_template("course_detail.html",course=c,students=s)

@app.route("/student/<int:student_id>/withdraw/<int:course_id>")

def withdraw(student_id, course_id):
    e = enrollments.query.filter_by(
        estudent_id=student_id,
        ecourse_id=course_id
    ).first()

    if e:
        db.session.delete(e)
        db.session.commit()
    return redirect("/")

with app.app_context():
    db.create_all()
app.run(debug=True)