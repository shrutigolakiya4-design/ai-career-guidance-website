# AI Career Guidance System

A beginner-friendly web application that suggests career paths from a student's selected interests and skills.

## Current features
- Student input form for education, interests and skills
- Transparent career matching baseline
- Top three career suggestions
- Matched and missing skill lists
- Suggested learning steps for each career

> The current matching score is a transparent rule-based baseline, not a trained machine-learning model or a validated prediction of employment outcomes. ML, NLP, deep learning and generative AI integrations are planned next.

## Run locally
1. Install Python 3.10 or newer.
2. Create and activate a virtual environment.
3. Install dependencies: `pip install -r requirements.txt`
4. Start the app: `python app.py`
5. Open `http://127.0.0.1:5000` in your browser.

## Project structure
```text
AI-Career-Guidance-System/
├── app.py
├── recommender.py
├── requirements.txt
├── templates/
│   ├── index.html
│   └── results.html
└── static/
    └── style.css
```
