from flask import render_template, redirect, url_for, flash, request
from flask_login import login_user, current_user, login_required, logout_user
from app import app, db
from app.models import Student, Teacher
from app.forms import PredictionForm, LoginForm, RegistrationForm, TrueGradeForm
from sqlalchemy.exc import IntegrityError
from lin_reg import format_data, generate_reg_model
from urllib.parse import urlsplit
import pandas as pd
import sqlalchemy as sa
import csv

@app.route('/', methods=['GET', 'POST'])
@login_required
def index():
    return render_template('index.html', title = "Home")

@app.route('/add_student', methods=['GET', 'POST'])
@login_required
def add_student():
    form = PredictionForm()

    if form.validate_on_submit():
        student = Student(id=int(form.student_id.data), teacher_id=current_user.id, first_name=form.first_name.data, surname=form.surname.data, sex=form.sex.data, year_group=int(form.year_group.data), class_set=int(form.student_set.data), total_sets=int(form.total_set.data), exam_type=form.exam_type.data, attendance=form.attendance.data, class_size=form.class_size.data, quiz_average=form.quiz_average.data, grade1=form.grade1.data, grade2=form.grade2.data)
        try:
            db.session.add(student)
            db.session.commit()
            flash("Student data entered successfully")
            return redirect(url_for('prediction', student_id=student.id))
        except IntegrityError:
            db.session.rollback()
            flash(f"Student already has a predicted grade")

    return render_template("prediction_form.html", form=form, title = "Prediction Form")

@app.route("/remove_student/<int:student_id>", methods=["GET", "POST"])
@login_required
def remove_student(student_id):
    student = Student.query.get_or_404(student_id)

    if current_user.id == student.teacher_id:
        with open("student_data.csv", "r") as f:
            reader = csv.reader(f)
            rows = [row for row in reader if row[0] != str(student.id)]         

        with open("student_data.csv", "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerows(rows)  

        db.session.delete(student)
        db.session.commit()
        flash(f"Student {student.first_name} {student.surname} has been successfully deleted")
    else:
        flash(f"Only the teacher is allowed to delete the student")

    return redirect(url_for('index'))       

@app.route('/prediction/<int:student_id>', methods=['GET', 'POST'])
@login_required
def prediction(student_id):
    student = Student.query.filter_by(id=student_id, teacher_id=current_user.id).first_or_404()

    if student is None:
        flash("You do not have permission to generate a prediction for this student")
        return redirect(url_for('index'))

    X_student = pd.DataFrame({"id":[student.id], "sex":[student.sex], "year_group":[student.year_group], "class_set":[student.class_set], "total_sets":[student.total_sets], "exam_type":[student.exam_type], "attendance":[student.attendance], "class_size":[student.class_size], "quiz_average":[student.quiz_average], "grade1":[student.grade1], "grade2":[student.grade2]})
    X_student = format_data(X_student)
    grade3_student = generate_reg_model("student_data.csv").predict(X_student)
    student.grade3_predicted = round(grade3_student[0], 1)
    db.session.commit()
    return render_template('prediction.html', title = "Prediction", grade3=student.grade3_predicted, name=student.first_name + " " + student.surname)

@app.route('/true_grade', methods=['GET', 'POST'])
@login_required
def true_grade():
    student_id = request.args.get('student_id', type=int)

    if request.method == 'GET' and student_id:
        student = Student.query.filter_by(id=student_id, teacher_id=current_user.id).first()
        if student is None:
            flash("You do not have permission to record a grade for this student")
            return redirect(url_for('index'))

        form = TrueGradeForm(student_id=str(student.id), first_name=student.first_name, surname=student.surname)
    else:
        form = TrueGradeForm()

    if form.validate_on_submit():
        try:
            student = Student.query.filter_by(id=int(form.student_id.data), teacher_id=current_user.id).first()

            if student is None:
                flash(f"Invalid student ID")
                return redirect(url_for('index'))

            elif student.first_name.lower().strip() == form.first_name.data.lower().strip() and student.surname.lower().strip() == form.surname.data.lower().strip():
                student.grade3_true = form.grade3_true.data
                db.session.commit()

                new_data = [str(student.id), student.sex, str(student.year_group), str(student.class_set), str(student.total_sets), student.exam_type, str(student.attendance), str(student.class_size), str(student.quiz_average), str(student.grade1), str(student.grade2), str(student.grade3_true)]

                #Remove any existing entry for the student in the CSV file before appending the new data
                with open("student_data.csv", "r") as f:
                    reader = csv.reader(f)
                    rows = [row for row in reader if row[0] != str(student.id)]         

                with open("student_data.csv", "w", newline="") as f:
                    writer = csv.writer(f)
                    writer.writerows(rows)  

                with open("student_data.csv", "a", newline="") as f:
                    writer = csv.writer(f)
                    writer.writerow(new_data)

                generate_reg_model.cache_clear()  # Clear the cache to ensure the model is retrained with the new data    

                flash("Student's grade has successfully been recorded")
                return redirect(url_for('index'))
            else:
                flash("Student details do not match those on record")

        except IntegrityError:
            db.session.rollback()
            flash("Error when recording student's grade")

    return render_template('true_grade.html', form=form)

@app.route('/students', methods=['GET', 'POST'])
@login_required
def view_students():
    query = Student.query

    year_group = request.args.get("year")
    class_set = request.args.get("set")

    if year_group:
        try:
            query = query.filter(Student.year_group == int(year_group))
        except ValueError:
            pass

    if class_set:
        try:
            query = query.filter(Student.class_set == int(class_set))
        except ValueError:
            pass

    students = query.filter_by(teacher_id=current_user.id).all()
    return render_template('view_students.html', students=students, year=year_group, set=class_set)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    form = RegistrationForm()
    if form.validate_on_submit():
        user = Teacher(email=form.email.data, password_hash = None)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash('Registration successful')
        return redirect(url_for('login'))
    return render_template('register.html', title='Register', form=form)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    form = LoginForm()
    if form.validate_on_submit():
        user = db.session.scalar(sa.select(Teacher).where(Teacher.email == form.email.data))
        if user is None or not user.check_password(form.password.data):
            flash('Invalid email or password')
            return redirect(url_for('login'))
        login_user(user)
        next_page = request.args.get('next')
        if not next_page or urlsplit(next_page).netloc != '':
            next_page = url_for('index')
        return redirect(next_page)
    return render_template('login.html', title='Sign In', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))