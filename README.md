# LearnMind — AI That Knows How You Learn

> Built for Technical Fair , CIENCIA 2026  
> A preparatory model for college-level technical events

---

## What Is This?

LearnMind is an AI-powered web application that detects how a student learns and explains any topic in their personal learning style.

The idea came from a simple frustration — in school, every student gets taught the same way. But not everyone learns the same way. Some people understand things better through diagrams. Some need to hear a story. Some just want to try it hands-on. And some want to know the logic behind everything before anything else.

So I built a system that first figures out how YOU learn, and then explains things YOUR way — using AI.

I learned Flask, databases, APIs, HTML/CSS, and JavaScript from scratch to build this. I took help to understand concepts — but every line here is something I understood before I typed it. That was my rule from day one.

---

## The Problem I'm Solving

For over 40 years, researchers like Howard Gardner (Multiple Intelligence Theory, 1984) and the VAK learning model have shown that students have different learning styles. But our classrooms still use one approach for everyone.

A visual learner sitting through a purely text-based lecture. A kinesthetic learner reading theory without ever trying it. These students aren't slow — they're just being taught the wrong way.

LearnMind tries to fix that, at least digitally.

---

## How It Works

```
Student registers
        ↓
Takes a 5-question quiz
        ↓
System detects dominant learning style
(Visual / Auditory / Kinesthetic / Reading / Social / Logical)
        ↓
Student asks any topic
        ↓
Groq AI explains it in their detected style
in their preferred language
        ↓
Progress saved — system remembers them forever
```

---

## Features

- **Learning Style Detection** — 5-question quiz detecting 6 styles based on Gardner + VAK theory
- **AI Personalization** — Every explanation tailored to the student's style using Groq AI
- **3 Languages** — English, Tamil, Hindi
- **Full Authentication** — Register, login, logout with hashed passwords
- **Persistent Memory** — SQLite database remembers every student and every topic they studied
- **Beautiful UI** — Light theme with animations, code formatting, copy buttons
- **Learning Journey** — Home page shows complete history of topics studied
- **Response Formatting** — Code blocks, headers, ASCII diagrams, numbered steps all render properly

---

## Tech Stack

| Layer      | Technology             | Why I Used It                          |
|------------|------------------------|----------------------------------------|
| Backend    | Python + Flask         | Lightweight, easy to learn, powerful   |
| Database   | SQLite3                | Built into Python, no server needed    |
| AI         | Groq API (LLaMA 70B)   | Free, fast, high quality responses     |
| Frontend   | HTML + CSS + Bootstrap | Standard web, works everywhere         |
| Templating | Jinja2                 | Flask's built-in templating engine     |
| Auth       | SHA256 + Sessions      | Password hashing, session management   |
| Env        | python-dotenv          | Keep API keys out of code              |

---

## What I Learned Building This

Before this project I knew basic Python. That's it.

For this project I had to learn:

- **Flask** — routing, decorators, render_template, request, session, jsonify, redirect
- **Jinja2** — templating, loops, conditionals, variable rendering inside HTML
- **SQLite3** — CREATE TABLE, INSERT, SELECT, UPDATE, FOREIGN KEY, row_factory
- **HTML + CSS** — full page layouts, animations, keyframes, flexbox, grid
- **JavaScript** — DOM manipulation, fetch API, async responses, formatters
- **REST APIs** — how to call external AI APIs, handle JSON responses
- **Git** — version control, commits, pushing to GitHub
- **Virtual Environments** — keeping project dependencies isolated
- **Security basics** — password hashing, never storing plain text, .env files

I learned each of these as I needed them. Not all at once. That's what made it stick.

---

## Database Structure

```
learnmind.db
│
├── students
│     id, name, username, password (hashed),
│     style, language, description, joined_date
│
├── progress
│     id, student_id, topic, asked_at
│     (every question ever asked, with timestamp)
│
└── scores
      id, student_id,
      visual, auditory, kinesthetic,
      reading, social, logical
      (all 6 style scores from quiz)
```

---

## The 6 Learning Styles

| Style        | How AI Explains                                     |
|--------------|-----------------------------------------------------|
| Visual       | ASCII diagrams, flowcharts, tables, visual layout   |
| Auditory     | Stories, analogies, conversational tone             |
| Kinesthetic  | Working code, hands-on exercises, try-it-yourself   |
| Reading      | Structured text, headings, definitions, detail      |
| Social       | We-language, discussion prompts, teach-a-friend     |
| Logical      | WHY before HOW, step-by-step reasoning, patterns    |

---

## How To Run This Locally

### Requirements
- Python 3.10+
- A free Groq API key from [console.groq.com](https://console.groq.com)

### Steps

```bash
# 1. Clone the repo
git clone https://github.com/yourusername/learnmind.git
cd learnmind

# 2. Create virtual environment
python3 -m venv venv_dev
source venv_dev/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Create .env file
touch .env
```

Inside `.env` add:
```
GROQ_API_KEY=your_groq_api_key_here
```

```bash
# 5. Run the app
python3 app.py
```

Visit `http://localhost:5000` in your browser.

---

## Project Structure

```
learnmind/
├── app.py                  # Main Flask application
├── .env                    # API key (not pushed to GitHub)
├── .gitignore              # Ignores venv, db, .env
├── requirements.txt        # Python dependencies
├── learnmind.db            # SQLite database (auto created)
└── templates/
    ├── register.html       # Account creation
    ├── login.html          # Sign in
    ├── quiz.html           # Learning style detection
    ├── result.html         # Quiz results + confetti
    ├── home.html           # Learning overview dashboard
    └── dashboard.html      # AI chat interface
```

---

## Requirements.txt

```
flask
groq
python-dotenv
```

---

## Why I Built This For Science Fair

Honestly, I wanted to build something that actually solves a real problem. Not a calculator. Not a to-do list.

Every student around me struggles at some point — not because they're not smart, but because the explanation didn't click for them. If someone had explained it differently, they would have understood immediately.

LearnMind is my attempt to build that. An AI that doesn't just answer — it answers in your language, in your style, the way your brain works.

This is also my preparation for college-level technical events. I wanted to prove to myself that I can build a full-stack application — backend, database, API integration, frontend — completely on my own with genuine understanding.

I think I did that.

---

## Future Plans

- Add more languages (Telugu, Malayalam, French)
- Track learning streaks
- Topic categories with subtopic progress
- Export learning report as PDF
- Mobile responsive design
- Support for uploading textbook pages and explaining them

---

## References

- Howard Gardner — *Frames of Mind: The Theory of Multiple Intelligences* (1984)
- VAK Learning Model — Fleming & Mills (1992)
- Groq API Documentation — [console.groq.com](https://console.groq.com)
- Flask Documentation — [flask.palletsprojects.com](https://flask.palletsprojects.com)

---

## Author

**Parthasarathi**  
1st Year Student  
 

*Built with curiosity, lots of debugging, and genuine understanding — not copy paste.*

---

> "The goal was never just to make it work.  
> The goal was to understand why it works."
