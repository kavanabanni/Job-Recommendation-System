from flask import Flask, request, jsonify, render_template
import sqlite3
from model import recommend_jobs
import PyPDF2

app = Flask(__name__)


# 🔷 PDF TEXT EXTRACTION FUNCTION
def extract_text_from_pdf(file):
    reader = PyPDF2.PdfReader(file)
    text = ""

    for page in reader.pages:
        if page.extract_text():
            text += page.extract_text()

    return text


# 🔷 HOME PAGE
@app.route('/')
def home():
    return render_template("index.html", jobs=None)


# 🔷 ADD USER (API - for Postman testing)
@app.route('/add_user', methods=['POST'])
def add_user():
    data = request.json

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO users (name, email, skills, experience) VALUES (?, ?, ?, ?)",
        (data['name'], data['email'], data['skills'], data['experience'])
    )

    conn.commit()
    conn.close()

    return jsonify({"message": "User added successfully"})


# 🔷 RECOMMEND JOBS (MAIN FEATURE)
@app.route('/recommend', methods=['POST'])
def recommend():
    name = request.form.get('name')
    email = request.form.get('email')
    experience = request.form.get('experience')

    # 🔥 HANDLE RESUME OR MANUAL SKILLS
    resume = request.files.get('resume')

    if resume and resume.filename != "":
        resume_text = extract_text_from_pdf(resume)
        skills = resume_text
    else:
        skills = request.form.get('skills')

    # ✅ Save user in database
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO users (name, email, skills, experience) VALUES (?, ?, ?, ?)",
        (name, email, skills, experience)
    )

    user_id = cursor.lastrowid

    conn.commit()

    # ✅ Get ML recommendations
    result = recommend_jobs(skills)

    # ✅ Convert DataFrame → list
    jobs = []
    for _, row in result.iterrows():
        score = round(row['score'] * 100, 2)

        job_data = {
            "title": row['job_title'],
            "skills": row['skills_required'],
            "score": score,
            "company": row.get('company', ''),
            "location": row.get('location', ''),
            "salary": row.get('salary', '')
        }

        jobs.append(job_data)

        # ✅ Store recommendations (safe fallback if no job_id)
        job_id = row['job_id'] if 'job_id' in row else 0

        cursor.execute(
            "INSERT INTO recommendations (user_id, job_id, score) VALUES (?, ?, ?)",
            (user_id, job_id, score)
        )

    conn.commit()
    conn.close()

    return render_template("index.html", jobs=jobs)


# 🔷 VIEW USERS
@app.route('/users')
def view_users():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM users")
    data = cursor.fetchall()

    conn.close()

    return render_template("users.html", users=data)


# 🔷 REMOVE DUPLICATE USERS
@app.route('/remove_duplicates')
def remove_duplicates():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
    DELETE FROM users
    WHERE id NOT IN (
        SELECT MIN(id)
        FROM users
        GROUP BY email
    )
    """)

    conn.commit()
    conn.close()

    return "Duplicate users removed successfully!"


# 🔷 RUN APP
if __name__ == "__main__":
    app.run(debug=True)