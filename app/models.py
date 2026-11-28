from app import db, login
import sqlalchemy.orm as so
import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

class Teacher(db.Model, UserMixin):
    __tablename__ = 'teacher'
    id: so.Mapped[int] = so.mapped_column(db.Integer, primary_key=True, index=True)
    email: so.Mapped[str] = so.mapped_column(db.String, unique=True)
    password_hash: so.Mapped[str] = so.mapped_column(db.String)

    students: Mapped[list['Student']] = relationship(back_populates="teacher")

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Student(db.Model):
    __tablename__ = 'student'
    id: so.Mapped[int] = so.mapped_column(primary_key=True, autoincrement=False)
    teacher_id: Mapped[int] = mapped_column(sa.ForeignKey("teacher.id"),nullable=True, index=True,)

    first_name: so.Mapped[str] = so.mapped_column(sa.String(50), index=True, nullable = False)
    surname: so.Mapped[str] = so.mapped_column(sa.String(50), nullable=False)
    sex: so.Mapped[str] = so.mapped_column(sa.String(50), nullable=False)
    year_group: so.Mapped[int] = so.mapped_column(sa.Integer, nullable = False)
    class_set: so.Mapped[int] = so.mapped_column(sa.Integer, nullable = False)
    total_sets: so.Mapped[int] = so.mapped_column(sa.Integer, nullable = False)
    exam_type: so.Mapped[str] = so.mapped_column(sa.String(50), nullable=False)
    attendance: so.Mapped[float] = so.mapped_column(sa.Float, nullable = False)
    class_size: so.Mapped[int] = so.mapped_column(sa.Integer, nullable = False)
    quiz_average: so.Mapped[float] = so.mapped_column(sa.Float, nullable = False)
    grade1: so.Mapped[float] = so.mapped_column(sa.Float, nullable = False)
    grade2: so.Mapped[float] = so.mapped_column(sa.Float, nullable = False)
    grade3_predicted: so.Mapped[float] = so.mapped_column(sa.Float, nullable = True)
    grade3_true: so.Mapped[float] = so.mapped_column(sa.Float, nullable = True)

    teacher: Mapped[Teacher] = relationship(back_populates="students", foreign_keys=[teacher_id],)

@login.user_loader
def load_user(id):
    return db.session.get(Teacher, int(id))