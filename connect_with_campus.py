# connect_with_campus.py
from flask import Flask, request, jsonify, render_template, redirect, url_for
from flask_mysqldb import MySQL
from flask_cors import CORS
import random

app = Flask(__name__)
CORS(app)

# Configure MySQL
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = '1234'
app.config['MYSQL_DB'] = 'srm_students'

mysql = MySQL(app)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")

@app.route("/admin")
def admin_dashboard():
    return render_template("admin_dashboard.html")

@app.route("/signup", methods=["POST"])
def signup():
    data = request.form if request.form else request.json
    roll = data.get('roll')
    if not roll:
        return "Missing roll number", 400

    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM students WHERE roll_number = %s", [roll])
    if cur.fetchone():
        cur.close()
        return "Roll number already registered.", 400

    cur.execute("INSERT INTO students (name, roll_number, year, department, branch, emailid) VALUES (%s, %s, %s, %s, %s, %s)",
                (data.get('name'), roll, data.get('year'), data.get('department'), data.get('branch'), data.get('email')))
    mysql.connection.commit()
    cur.close()
    return "Sign up successful!"

@app.route("/signin", methods=["POST"])
def signin():
    data = request.form if request.form else request.json
    roll = data.get('roll')
    if not roll:
        return "Missing roll number", 400

    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM students WHERE roll_number = %s", [roll])
    student = cur.fetchone()
    cur.close()
    return jsonify({"message": "Sign-in successful", "roll": roll}) if student else ("Not registered", 401)

@app.route("/student/<roll>")
def get_student(roll):
    cur = mysql.connection.cursor()
    cur.execute("SELECT name, roll_number, emailid, department, branch FROM students WHERE roll_number = %s", [roll])
    row = cur.fetchone()
    cur.close()
    return jsonify(dict(zip(["name", "roll_number", "emailid", "department", "branch"], row)))

@app.route("/subjects/<roll>")
def get_subjects(roll):
    cur = mysql.connection.cursor()
    cur.execute("SELECT subject_name FROM subjects WHERE roll_number = %s", [roll])
    rows = cur.fetchall()
    cur.close()
    return jsonify([{"subject": r[0]} for r in rows])

@app.route("/seating/<roll>/<subject>")
def get_seating(roll, subject):
    cur = mysql.connection.cursor()
    cur.execute("SELECT block, floor, room, seat_number FROM subjects WHERE roll_number = %s AND subject_name = %s", (roll, subject))
    row = cur.fetchone()
    cur.close()
    return jsonify(dict(zip(["block", "floor", "room", "seat_number"], row)))

@app.route("/add_subject", methods=["POST"])
def add_subject():
    data = request.form if request.form else request.json
    roll = data.get('roll')
    subject = data.get('subject')
    if not roll or not subject:
        return "Missing data", 400

    cur = mysql.connection.cursor()
    block = random.choice(['SR', 'V', 'CV'])
    floor = random.randint(1, 7)
    room = random.randint(1, 15 if block == 'SR' else 11 if block == 'V' else 14)
    seat_number = random.randint(1, 60)

    cur.execute("INSERT INTO subjects (roll_number, subject_name, block, floor, room, seat_number) VALUES (%s, %s, %s, %s, %s, %s)",
                (roll, subject, block, floor, room, seat_number))
    mysql.connection.commit()
    cur.close()
    return "Subject and seating added."

@app.route("/delete_subject", methods=["POST"])
def delete_subject():
    data = request.form if request.form else request.json
    roll = data.get('roll')
    subject = data.get('subject')
    if not roll or not subject:
        return "Missing data", 400

    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM subjects WHERE roll_number = %s AND subject_name = %s", (roll, subject))
    mysql.connection.commit()
    cur.close()
    return "Subject deleted."

@app.route("/add_news", methods=["POST"])
def add_news():
    data = request.form if request.form else request.json
    title = data.get('news')
    if not title:
        return "Missing news text", 400

    cur = mysql.connection.cursor()
    cur.execute("INSERT INTO news (title, date) VALUES (%s, CURDATE())", [title])
    mysql.connection.commit()
    cur.close()
    return "News added."

@app.route("/news")
def get_news():
    cur = mysql.connection.cursor()
    cur.execute("SELECT title, date FROM news")
    news_list = [{"title": row[0], "date": row[1]} for row in cur.fetchall()]
    cur.close()
    return jsonify(news_list)

@app.route("/delete_news/<int:index>", methods=["DELETE"])
def delete_news(index):
    cur = mysql.connection.cursor()
    cur.execute("SELECT id FROM news")
    ids = [row[0] for row in cur.fetchall()]
    if 0 <= index < len(ids):
        cur.execute("DELETE FROM news WHERE id = %s", [ids[index]])
        mysql.connection.commit()
        cur.close()
        return "News deleted"
    cur.close()
    return "Invalid index", 400

@app.route("/student_dashboard/<roll>")
def student_dashboard(roll):
    cur = mysql.connection.cursor()

    # Personal Details
    cur.execute("SELECT name, roll_number, emailid, department, branch FROM students WHERE roll_number = %s", [roll])
    personal = cur.fetchone()
    personal_info = dict(zip(["name", "roll_number", "emailid", "department", "branch"], personal)) if personal else {}

    # Subjects
    cur.execute("SELECT subject_name FROM subjects WHERE roll_number = %s", [roll])
    subjects = [r[0] for r in cur.fetchall()]

    # News
    cur.execute("SELECT title, date FROM news")
    news_list = [{"title": row[0], "date": str(row[1])} for row in cur.fetchall()]

    cur.close()

    return jsonify({
        "personal_info": personal_info,
        "subjects": subjects,
        "news": news_list
    })

if __name__ == '__main__':
    app.run(debug=True)
