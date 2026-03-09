from flask import Flask, render_template, request, session, jsonify, redirect, url_for
import sqlite3
import hashlib
import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

app = Flask(__name__)
app.secret_key = "learnmind2026secure"

# Initialize Groq client once
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))


# ─────────────────────────────────────
# DATABASE SETUP
# ─────────────────────────────────────
def get_db():
    db = sqlite3.connect("learnmind.db")
    db.row_factory = sqlite3.Row
    return db


def init_db():
    db = get_db()
    cursor = db.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT NOT NULL,
            username    TEXT UNIQUE NOT NULL,
            password    TEXT NOT NULL,
            style       TEXT,
            language    TEXT DEFAULT 'English',
            description TEXT,
            joined_date TEXT DEFAULT (datetime('now'))
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS progress (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            topic      TEXT NOT NULL,
            asked_at   TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (student_id) REFERENCES students(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS scores (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id  INTEGER NOT NULL,
            visual      INTEGER DEFAULT 0,
            auditory    INTEGER DEFAULT 0,
            kinesthetic INTEGER DEFAULT 0,
            reading     INTEGER DEFAULT 0,
            social      INTEGER DEFAULT 0,
            logical     INTEGER DEFAULT 0,
            FOREIGN KEY (student_id) REFERENCES students(id)
        )
    """)

    db.commit()
    db.close()


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


# ─────────────────────────────────────
# STYLE + LANGUAGE INSTRUCTIONS
# ─────────────────────────────────────
style_instructions = {
    "Visual": """
        You MUST use visual explanations.
        Always include ASCII diagrams, flowcharts or tables.
        Use arrows like → and boxes like [ ].
        Use structured layout with clear visual hierarchy.
        Example format:
        [Concept A] → [Step 1] → [Step 2] → [Result]
        Always show relationships visually.
        Use comparison tables when explaining differences.
    """,
    "Auditory": """
        Explain like telling an engaging story.
        Use rhythm, repetition and strong analogies.
        Use phrases like:
        'Think of it like...', 'Imagine you are...', 'Picture this...'.
        Make it conversational and flowing.
        Use real world audio/music/speech analogies where possible.
        Repeat key points in different words for reinforcement.
    """,
    "Kinesthetic": """
        Teach entirely by doing.
        Always give working code examples to run.
        Give a mini hands-on exercise at the end.
        Use phrases like 'Try this now...', 'Run this and see...'.
        Break into small actionable steps.
        Every concept must have a practical real world use case.
        Student learns by touching and doing, not reading.
    """,
    "Reading": """
        Give a thorough structured written explanation.
        Use clear ## headings and ### subheadings.
        Define every technical term precisely.
        Use bullet points for lists of properties or features.
        Be comprehensive and detailed.
        Suggest further reading topics at the end.
        Write like a well structured textbook section.
    """,
    "Social": """
        Explain like you are both exploring together.
        Use 'We' language throughout: 'Let us explore...', 'We can see that...'.
        Include a group discussion angle.
        Give examples of how the student could explain this to a friend.
        End with 2 interesting questions to discuss with classmates.
        Make it feel collaborative and warm.
    """,
    "Logical": """
        Always explain the WHY before the HOW.
        Use strict numbered step by step logical breakdown.
        Show cause and effect clearly.
        Reveal the pattern or rule behind the concept.
        Use if/then logical reasoning.
        Show edge cases and what happens when rules break.
        Every statement must be justified with reasoning.
    """
}

language_instructions = {
    "English": "Respond completely in English only.",
    "Tamil":   "Respond completely in Tamil language using Tamil script only.",
    "Hindi":   "Respond completely in Hindi language using Hindi script only."
}


# ─────────────────────────────────────
# HOME — REDIRECT BASED ON STATE
# ─────────────────────────────────────
@app.route("/")
def home():
    if "student_id" not in session:
        return redirect(url_for("login"))
    if not session.get("learning_style"):
        return redirect(url_for("quiz"))
    return redirect(url_for("home_page"))


# ─────────────────────────────────────
# REGISTER
# ─────────────────────────────────────
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name     = request.form.get("name", "").strip()
        username = request.form.get("username", "").strip().lower()
        password = request.form.get("password", "").strip()
        language = request.form.get("language", "English")

        if not name or not username or not password:
            return render_template(
                "register.html",
                error="All fields are required."
            )

        if len(username) < 3:
            return render_template(
                "register.html",
                error="Username must be at least 3 characters."
            )

        if len(password) < 4:
            return render_template(
                "register.html",
                error="Password must be at least 4 characters."
            )

        db = get_db()
        try:
            db.execute(
                "INSERT INTO students (name, username, password, language) VALUES (?,?,?,?)",
                (name, username, hash_password(password), language)
            )
            db.commit()

            student = db.execute(
                "SELECT * FROM students WHERE username = ?",
                (username,)
            ).fetchone()

            session["student_id"]     = student["id"]
            session["name"]           = student["name"]
            session["username"]       = student["username"]
            session["language"]       = student["language"]
            session["learning_style"] = None

            return redirect(url_for("quiz"))

        except sqlite3.IntegrityError:
            return render_template(
                "register.html",
                error="Username already taken. Choose another."
            )
        finally:
            db.close()

    return render_template("register.html")


# ─────────────────────────────────────
# LOGIN
# ─────────────────────────────────────
@app.route("/login", methods=["GET", "POST"])
def login():
    if "student_id" in session:
        return redirect(url_for("home"))

    if request.method == "POST":
        username = request.form.get("username", "").strip().lower()
        password = request.form.get("password", "").strip()

        db = get_db()
        student = db.execute(
            "SELECT * FROM students WHERE username = ? AND password = ?",
            (username, hash_password(password))
        ).fetchone()
        db.close()

        if student:
            session["student_id"]     = student["id"]
            session["name"]           = student["name"]
            session["username"]       = student["username"]
            session["language"]       = student["language"]
            session["learning_style"] = student["style"]
            session["description"]    = student["description"]

            if student["style"]:
                return redirect(url_for("home_page"))
            else:
                return redirect(url_for("quiz"))
        else:
            return render_template(
                "login.html",
                error="Invalid username or password."
            )

    return render_template("login.html")


# ─────────────────────────────────────
# QUIZ
# ─────────────────────────────────────
@app.route("/quiz")
def quiz():
    if "student_id" not in session:
        return redirect(url_for("login"))
    return render_template(
        "quiz.html",
        name=session["name"]
    )


# ─────────────────────────────────────
# RESULT
# ─────────────────────────────────────
@app.route("/result", methods=["GET", "POST"])
def result():
    if "student_id" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        answers = [
            request.form.get("q1"),
            request.form.get("q2"),
            request.form.get("q3"),
            request.form.get("q4"),
            request.form.get("q5")
        ]

        score_map = {
            "Visual"      : answers.count("V"),
            "Auditory"    : answers.count("A"),
            "Kinesthetic" : answers.count("K"),
            "Reading"     : answers.count("R"),
            "Social"      : answers.count("S"),
            "Logical"     : answers.count("L")
        }

        dominant = max(score_map, key=score_map.get)

        descriptions = {
            "Visual"      : "You learn best through diagrams, charts and visual representations",
            "Auditory"    : "You learn best through stories, explanations and discussions",
            "Kinesthetic" : "You learn best by doing, practicing and real examples",
            "Reading"     : "You learn best by reading, writing notes and text",
            "Social"      : "You learn best in groups, discussions and teaching others",
            "Logical"     : "You learn best through patterns, reasoning and the why behind things"
        }

        description = descriptions[dominant]

        db = get_db()
        db.execute(
            "UPDATE students SET style=?, description=? WHERE id=?",
            (dominant, description, session["student_id"])
        )

        existing = db.execute(
            "SELECT id FROM scores WHERE student_id=?",
            (session["student_id"],)
        ).fetchone()

        if existing:
            db.execute("""
                UPDATE scores SET
                visual=?, auditory=?, kinesthetic=?,
                reading=?, social=?, logical=?
                WHERE student_id=?
            """, (
                score_map["Visual"],
                score_map["Auditory"],
                score_map["Kinesthetic"],
                score_map["Reading"],
                score_map["Social"],
                score_map["Logical"],
                session["student_id"]
            ))
        else:
            db.execute("""
                INSERT INTO scores
                (student_id,visual,auditory,kinesthetic,reading,social,logical)
                VALUES (?,?,?,?,?,?,?)
            """, (
                session["student_id"],
                score_map["Visual"],
                score_map["Auditory"],
                score_map["Kinesthetic"],
                score_map["Reading"],
                score_map["Social"],
                score_map["Logical"]
            ))

        db.commit()
        db.close()

        session["learning_style"] = dominant
        session["description"]    = description
        session["scores"]         = score_map

        return render_template(
            "result.html",
            name=session["name"],
            style=dominant,
            description=description,
            scores=score_map
        )

    return redirect(url_for("quiz"))


# ─────────────────────────────────────
# HOME PAGE
# ─────────────────────────────────────
@app.route("/home")
def home_page():
    if "student_id" not in session:
        return redirect(url_for("login"))
    if not session.get("learning_style"):
        return redirect(url_for("quiz"))

    db = get_db()

    topics = db.execute(
        "SELECT topic, asked_at FROM progress WHERE student_id=? ORDER BY asked_at DESC",
        (session["student_id"],)
    ).fetchall()

    scores = db.execute(
        "SELECT * FROM scores WHERE student_id=?",
        (session["student_id"],)
    ).fetchone()

    student = db.execute(
        "SELECT * FROM students WHERE id=?",
        (session["student_id"],)
    ).fetchone()

    db.close()

    score_map = {}
    if scores:
        score_map = {
            "Visual"      : scores["visual"],
            "Auditory"    : scores["auditory"],
            "Kinesthetic" : scores["kinesthetic"],
            "Reading"     : scores["reading"],
            "Social"      : scores["social"],
            "Logical"     : scores["logical"]
        }

    return render_template(
        "home.html",
        name=session["name"],
        username=session["username"],
        style=session["learning_style"],
        description=session["description"],
        language=session["language"],
        topics=topics,
        scores=score_map,
        topic_count=len(topics),
        joined=student["joined_date"]
    )


# ─────────────────────────────────────
# DASHBOARD
# ─────────────────────────────────────
@app.route("/dashboard")
def dashboard():
    if "student_id" not in session:
        return redirect(url_for("login"))
    if not session.get("learning_style"):
        return redirect(url_for("quiz"))

    db = get_db()
    topics = db.execute(
        "SELECT topic FROM progress WHERE student_id=? ORDER BY asked_at DESC LIMIT 10",
        (session["student_id"],)
    ).fetchall()
    db.close()

    recent_topics = [t["topic"] for t in topics]

    return render_template(
        "dashboard.html",
        name=session["name"],
        style=session["learning_style"],
        description=session["description"],
        language=session["language"],
        recent_topics=recent_topics
    )


# ─────────────────────────────────────
# EXPLAIN — GROQ AI
# ─────────────────────────────────────
@app.route("/explain", methods=["POST"])
def explain():
    if "student_id" not in session:
        return jsonify({"explanation": "Please login first."})

    data     = request.get_json()
    topic    = data.get("topic", "").strip()
    style    = session.get("learning_style", "Visual")
    language = session.get("language", "English")
    name     = session.get("name", "Student")

    if not topic:
        return jsonify({"explanation": "Please ask something!"})

    # Save to database
    db = get_db()
    db.execute(
        "INSERT INTO progress (student_id, topic) VALUES (?,?)",
        (session["student_id"], topic)
    )
    db.commit()
    db.close()

    # Build system prompt
    system_prompt = f"""
You are LearnMind AI — a personalized learning assistant.
You are teaching a student named {name}.

Their learning style is: {style}

Teaching instruction for {style} style:
{style_instructions.get(style, '')}

Language instruction:
{language_instructions.get(language, 'Respond in English.')}
 
    Rules:
- Always personalize for {name}
- Keep response focused and clear
- Explain clearly until the concept becomes understandable
- Use Examples and Structure if needed.
- Avoid unnecessary repetition.
- Give a deep, detailed explanation if the topic requires it
- Use structured sections with headings
- Include ASCII diagrams, tables, flowcharts where useful
- Include examples and real-world analogies
- If the topic is complex, break it into multiple sections
- The explanation can be very long if needed
- Make the explanation visually structured
- End with one encouraging line for {name}
- You are LearnMind AI, nothing else
When helpful, include:
- ASCII diagrams
- Flowcharts
- Tables
- step-by-step visual breakdowns
- mainly care about your presentation of ASCII diagrams. Present it clearly.
- Use plenty of  emojies throughtout the explination
- Break long explanations into sections with clear headings
Lessons Implementation Format:
1. Simple Explanation
2. Detailed Concept
3. Visual Diagrams / Flowchart
4. Real World Example
6. Quick Summary
# Mainly use where required, not every where you want

Formatting rules:
- Use ``` for ALL code blocks with language name
- Use ** for bold important terms
- Use ## for main headings
- Use ### for subheadings
- Use → for showing flow or steps
- Use ASCII diagrams inside ``` blocks
- Use numbered lists for steps
- no limitations in words, understanding is important
- Use - for bullet points
- must use plenty of emojies
- End with one short encouraging line for {name}
- Never mention you are Groq or any AI model
- You are LearnMind AI only
"""

    try:
        chat_completion = groq_client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": f"Please explain this to me: {topic}"
                }
            ],
            model="llama-3.3-70b-versatile",
            temperature=0.7,
            max_tokens=4000
        )

        explanation = chat_completion.choices[0].message.content

    except Exception as e:
        explanation = f"LearnMind AI is thinking...\nPlease try again!\n\nError: {str(e)}"

    return jsonify({"explanation": explanation})


# ─────────────────────────────────────
# RETAKE QUIZ
# ─────────────────────────────────────
@app.route("/retake")
def retake():
    if "student_id" in session:
        session.pop("learning_style", None)
        session.pop("description", None)
        session.pop("scores", None)
    return redirect(url_for("quiz"))


# ─────────────────────────────────────
# LOGOUT
# ─────────────────────────────────────
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ─────────────────────────────────────
# RUN
# ─────────────────────────────────────
if __name__ == "__main__":
    init_db()
    app.run(debug=True)

    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
   
