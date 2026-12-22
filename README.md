# AI Career Guidance System

**Live website:** https://shrutigolakiya4-design.github.io/ai-career-guidance-website/

A full multi-page Flask web application that helps students explore technology careers from their interests, current skills, and preferred work style — combining a transparent rule-based overlap baseline with a starter `scikit-learn` Decision Tree classifier.

> **Transparency note:** The current matching scores and `DecisionTreeClassifier` (trained on 40 hand-authored illustrative profiles across 10 careers) are designed for **exploratory student guidance** and educational demonstration — not as validated predictions of employment or salary outcomes.

## Features

- **Landing page (`/`)** — Overview of the guidance flow, featured careers, and transparent methodology callout.
- **Interactive assessment (`/assessment`)** — Selectable interest and skill chips, optional work style preference, one-click sample student profiles, and a choice between **Hybrid**, **Rule-based Baseline**, and **Decision Tree (ML)** scoring modes.
- **Career match report (`/recommend`)** — Top 3 ranked recommendations with score breakdowns (interest overlap, skill overlap, ML probability), matched vs. missing skill chips, printable view, JSON export, and a comparison table for all other careers.
- **Career directory (`/careers`) & guides (`/careers/<slug>`)** — Searchable, category-filterable catalog of 10 technology careers with responsibilities, starter job titles, core skills, and free learning resources.
- **Interactive roadmaps (`/roadmaps`)** — Phased week-by-week learning plans with persistent progress checkboxes saved in `localStorage`.
- **Methodology & API (`/methodology`)** — Exact formulas, live model metadata, honest dataset limitations, and documentation for the public JSON API.
- **JSON API** — `GET /api/health`, `GET /api/careers`, `GET /api/careers/<slug>`, and `POST /api/recommend`.

## Tech stack

- **Backend:** Python 3.10+, Flask 3, `scikit-learn` (`DictVectorizer` + `DecisionTreeClassifier`), `gunicorn`
- **Frontend:** Jinja2 templates, semantic HTML5, responsive vanilla CSS with print styles, lightweight vanilla JavaScript
- **Tests:** Python standard-library `unittest` with the Flask test client

## Run locally

```bash
# 1. Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Start the development server
python app.py
```

Open `http://127.0.0.1:5000` in your browser.

To run with Gunicorn in production mode:

```bash
gunicorn app:app --bind 0.0.0.0:5000
```

## Run tests

```bash
python3 -m unittest discover -s tests -v
```

## Example API call

```bash
curl -X POST http://127.0.0.1:5000/api/recommend \
  -H "Content-Type: application/json" \
  -d '{"interests": ["Data", "Mathematics"], "skills": ["Python", "SQL"], "mode": "hybrid"}'
```

## Project structure

```text
AI-Career-Guidance-System/
├── app.py                   # Flask routes, error handlers, and JSON API
├── recommender.py           # 10-career catalog, roadmaps, and rule-based scorer
├── career_model.py          # scikit-learn Decision Tree classifier & hybrid engine
├── requirements.txt         # Python dependencies
├── LICENSE                  # MIT License
├── static/
│   ├── style.css            # Responsive design system & print stylesheet
│   ├── js/app.js            # Interactive assessment, checklists, and export
│   └── images/hero-guidance.jpg
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── assessment.html
│   ├── results.html
│   ├── careers.html
│   ├── career_detail.html
│   ├── roadmaps.html
│   ├── methodology.html
│   ├── 404.html
│   └── 500.html
└── tests/
    └── test_app.py
```

## License

MIT License — see [LICENSE](LICENSE).
