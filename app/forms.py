from flask_wtf import FlaskForm
from wtforms import SelectField, StringField, FloatField, IntegerField, RadioField, SubmitField, PasswordField
from wtforms.validators import DataRequired, Regexp, NumberRange, ValidationError, Email, EqualTo
from app.models import Teacher
from app import db
import sqlalchemy as sa

class RegistrationForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    password2 = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Register')

    def validate_email(self, email):
        user = db.session.scalar(sa.select(Teacher).where(Teacher.email == email.data))
        if user is not None:
            raise ValidationError('Please use a different email address.')


def validate_student_set(form, field):
    if field.data and form.total_set.data:
        if int(field.data) > int(form.total_set.data):
            raise ValidationError("Student's set cannot be greater than the total number of sets")

class LoginForm(FlaskForm):
    email = StringField('Email:', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Sign In')

class PredictionForm(FlaskForm):
    student_id = StringField("Student ID:", validators=[DataRequired(message="Student ID required"), Regexp(r'^\d{4}$', message="Must be exactly 4 digits")])
    first_name = StringField("First name:", validators=[DataRequired(message="First name required")])
    surname = StringField("Surname:", validators=[DataRequired(message="Surname required")])
    sex = RadioField("Sex:", choices = [("M", "Male"), ("F", "Female")], validators = [DataRequired(message="Gender required")])
    year_group = RadioField("Year group:", choices = [("9", "Year 9"), ("10", "Year 10"), ("11", "Year 11")], validators = [DataRequired(message="Year group required")])
    student_set = SelectField("Student's set:", choices = [("1", "1"), ("2", "2"), ("3", "3"), ("4", "4"), ("5", "5"), ("6", "6"), ("7", "7"), ("8", "8"), ("9", "9"), ("10", "10")], validators = [DataRequired(message="Student's set required"), validate_student_set])
    total_set = SelectField("Total number of sets:", choices = [("1", "1"), ("2", "2"), ("3", "3"), ("4", "4"), ("5", "5"), ("6", "6"), ("7", "7"), ("8", "8"), ("9", "9"), ("10", "10")], validators = [DataRequired(message="Total number of sets required")])
    exam_type = RadioField("Level of exam:", choices = [("F", "Foundation"), ("H", "Higher")], validators = [DataRequired(message="Level of exam required")])
    attendance = FloatField("Current attendance (%):", validators = [DataRequired(message="Attendance required"), NumberRange(min=0, max =100, message = "Attendance must be between 0% and 100%")])
    class_size = IntegerField("Class size:", validators=[DataRequired(message="Class size required"), NumberRange(min = 0, max = 50, message = "Class size must be between 0 and 50")])
    quiz_average = FloatField("Current quiz average (%):", validators = [DataRequired(message="Quiz average required"), NumberRange(min=0, max =100, message = "Quiz average must be between 0% and 100%")])
    grade1 = FloatField("Term 1 exam grade (%):", validators = [DataRequired(message="Term 1 exam grade required"), NumberRange(min=0, max =100, message = "Term 1 exam grade must be between 0% and 100%")])
    grade2 = FloatField("Term 2 exam grade (%):", validators = [DataRequired(message="Term 2 exam grade required"), NumberRange(min=0, max =100, message = "Term 2 exam grade must be between 0% and 100%")])
    submit = SubmitField("Generate Prediction")

class TrueGradeForm(FlaskForm):
    student_id = StringField("Student ID:", validators=[DataRequired(message="Student ID required"), Regexp(r'^\d{4}$', message="Must be exactly 4 digits")])
    first_name = StringField("First name:", validators=[DataRequired(message="First name required")])
    surname = StringField("Surname:", validators=[DataRequired(message="Surname required")])
    grade3_true = FloatField("Term 3 true exam grade (%):", validators = [DataRequired(message="Term 3 true exam grade required"), NumberRange(min=0, max =100, message = "Term 3 true exam grade must be between 0% and 100%")])
    submit = SubmitField("Record Grade")