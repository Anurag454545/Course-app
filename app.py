import os
from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv

# Optional OpenAI
try:
    from openai import OpenAI
except ImportError:
    OpenAI = None

load_dotenv()
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///courses.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Database model
class Course(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(250), nullable=False)
    duration = db.Column(db.String(80), nullable=False)

# Setup OpenAI client
OPENAI_KEY = os.getenv('OPENAI_API_KEY')
client = OpenAI(api_key=OPENAI_KEY) if (OpenAI is not None and OPENAI_KEY) else None

@app.route('/')
def index():
    courses = Course.query.order_by(Course.id.desc()).all()
    return render_template('index.html', courses=courses)

@app.route('/add', methods=['GET', 'POST'])
def add():
    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']
        duration = request.form['duration']
        new_course = Course(name=name, description=description, duration=duration)
        db.session.add(new_course)
        db.session.commit()
        return redirect(url_for('index'))
    return render_template('add.html')

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):
    course = Course.query.get_or_404(id)
    if request.method == 'POST':
        course.name = request.form['name']
        course.description = request.form['description']
        course.duration = request.form['duration']
        db.session.commit()
        return redirect(url_for('index'))
    return render_template('edit.html', course=course)

@app.route('/delete/<int:id>')
def delete(id):
    course = Course.query.get_or_404(id)
    db.session.delete(course)
    db.session.commit()
    return redirect(url_for('index'))

@app.route('/recommend', methods=['POST'])
def recommend():
    keyword = request.form['keyword']
    courses = Course.query.all()
    if not courses:
        return render_template("recommend.html", reply="No courses available. Please add some first.")

    course_list = "\n".join([f"- {c.name}: {c.description} ({c.duration})" for c in courses])
    prompt = f"""
    You are an EdTech assistant. Based on the following courses:
    {course_list}

    Recommend the best course for someone interested in: {keyword}.
    """

    if client:
        try:
            resp = client.chat.completions.create(
                model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3
            )
            reply = resp.choices[0].message.content.strip()
        except Exception as e:
            reply = f"(AI error) {e}"
    else:
        # Simple fallback: keyword match
        matches = [c for c in courses if keyword.lower() in c.name.lower() or keyword.lower() in c.description.lower()]
        reply = f"I recommend '{matches[0].name}' — {matches[0].description} ({matches[0].duration})." if matches else "No match found."

    return render_template("recommend.html", reply=reply)
@app.route('/test')
def test():
    return "Test page is working!"


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
