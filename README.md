# Student Grade Predictor

A Flask web application that helps teachers predict students' end-of-year (term 3) exam grades using a linear regression model built with scikit-learn. Teachers can enter a student's academic statistics, receive an instant prediction, record the true grade once it is known and review the history of students and predictions they have made.

Every true grade that is recorded is appended to the training dataset, so the model is retrained on a growing amount of data over time.

## Features

- **Teacher accounts** – Register and sign in with an email and password.
- **Grade prediction** – Enter a student's details and get a predicted term 3 grade (%).
- **Record true grades** – Once the real term 3 result is available, record it against the student. It is stored in the database and added to the training data.
- **Student history** – View all of your students and their predictions, filterable by year group and set.
- **Per-teacher data isolation** – Teachers can only view, predict for and update students they added.

## How the Prediction Works

The model is an ordinary least squares linear regression (`sklearn.linear_model.LinearRegression`) trained on `student_data.csv`.

**Input features**

| Feature                   | Description                                              |
|---------------------------|----------------------------------------------------------|
| `sex`                     | `M` / `F` (encoded 1 / 0)                                |
| `year_group`              | 9, 10 or 11 (one-hot encoded, year 9 as baseline)        |
| `class_set`, `total_sets` | Combined into `set_frac = class_set / total_sets`        |
| `moved_up`                | `N` (No, 0) or `Y` (Yes, 1) based on previous year's set |
| `moved_down`              | `N` (No, 0) or `Y` (Yes, 1) based on previous year's set |
| `exam_type`               | `F` (Foundation, 0) or `H` (Higher, 1)                   |
| `attendance`              | Current attendance (%)                                   |
| `class_size`              | Number of students in the class                          |
| `quiz_average`            | Current quiz average (%)                                 |
| `grade1`, `grade2`        | Term 1 and term 2 exam grades (%)                        |

**Target:** `grade3` – Term 3 exam grade (%).

## Project Structure

```
.
├── app/
│   ├── __init__.py        # Flask app, SQLAlchemy and Flask-Login setup
│   ├── forms.py           # Flask-WTF forms (registration, login, prediction, true grade)
│   ├── models.py          # SQLAlchemy models: Teacher, Student
│   ├── routes.py          # Application routes
│   └── templates/         # Jinja2 templates
├── lin_reg.py             # Data formatting and linear regression model
├── config.py              # App configuration (e.g. secret key, database URI)
├── student_data.csv       # Training data (grows as true grades are recorded)
├── requirements.txt       # Python package dependencies
├── .flaskenv              # Flask environment variables
└── README.md              # Project documentation
```

## Getting Started

### Prerequisites

- Python 3.10+
- pip

### Installation

```bash
# Clone the repository
git clone <your-repo-url>
cd <your-repo-folder>
 
# Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # On Windows: venv\Scripts\activate
 
# Install dependencies
pip install -r requirements.txt
```

### Running the app

Run the app from the project root.

```bash
flask run
```

Then open <http://127.0.0.1:5000> in your browser.

If you are running for the first time, make sure the database tables have been created (for example with Flask-Migrate, `flask db upgrade`, or `db.create_all()` inside an app context, depending on how your project is set up).

## Usage

1. **Register** a teacher account at `/register`, then **sign in** at `/login`.
2. Go to **Add student** (`/add_student`) and fill in the student's details. Submitting the form saves the student and takes you straight to their prediction.
3. The **prediction page** shows the predicted Term 3 grade, which is also saved against the student.
4. When the real exam result is known, go to **Record true grade** (`/true_grade`), confirm the student's ID and name, and enter the result. It is saved to the database and appended to `student_data.csv`.
5. Use **View students** (`/students`) to see your students and predictions. Filter with query parameters, e.g. `/students?year=10&set=2`.

## Known Limitations and Ideas for Improvement

- The model is retrained on every prediction request. Training a model on a small CSV is fast, but caching or periodically retraining and saving the model (e.g. with `joblib`) would scale better.
- Appending to `student_data.csv` from multiple simultaneous requests is not protected against race conditions.
- Re-recording a true grade for the same student appends another row to the CSV, which can duplicate training data.
- There is no model evaluation in the app. Adding a train/test split and reporting metrics such as MAE or R² would help assess accuracy.
- Possible extensions: prediction history charts, CSV export, and trying other models (e.g. ridge regression or gradient boosting).