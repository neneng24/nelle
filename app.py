from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column

# --- Configuration ---
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///students.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize the database
db = SQLAlchemy(app)

# --- Database Model ---
class Student(db.Model):
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    course: Mapped[str] = mapped_column(String(100), nullable=False)
    year: Mapped[str] = mapped_column(String(10), nullable=False)

    def __repr__(self):
        return f'<Student {self.id}: {self.name}>'

# Create the database tables before the first request
with app.app_context():
    db.create_all()

# --- Routes ---

# ... (add_student route is unchanged) ...
@app.route('/')
@app.route('/add', methods=['GET', 'POST'])
def add_student():
    if request.method == 'POST':
        name = request.form.get('name')
        course = request.form.get('course')
        year = request.form.get('year')

        new_student = Student(name=name, course=course, year=year)

        db.session.add(new_student)
        db.session.commit()

        return redirect(url_for('list_students'))
    
    return render_template('add.html')


# List Students Route (FIXED)
@app.route('/list')
def list_students():
    """Fetches and displays a list of all students."""
    # FIX: Use .all() or .scalars().all() to fully consume the result 
    # and return a list of Student objects.
    students = db.session.execute(db.select(Student).order_by(Student.id)).scalars().all()
    
    # Passing a list (students) is safe because the database connection 
    # for the query is closed immediately.
    return render_template('list.html', students=students)

# ... (delete_student route is unchanged) ...
@app.route('/delete/<int:student_id>')
def delete_student(student_id):
    student_to_delete = db.get_or_404(Student, student_id)
    
    db.session.delete(student_to_delete)
    db.session.commit()

    return redirect(url_for('list_students'))

# --- Run the App ---
if __name__ == '__main__':
    app.run(debug=True)
