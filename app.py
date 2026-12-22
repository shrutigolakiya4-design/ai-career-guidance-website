"""Flask web application for the AI Career Guidance System."""

from __future__ import annotations

import os

from flask import Flask, jsonify, redirect, render_template, request, url_for

from career_model import MODEL_METADATA, recommend_with_mode
from recommender import (
    ALL_INTERESTS,
    ALL_SKILLS,
    CAREERS,
    CATEGORIES,
    EDUCATION_LEVELS,
    SAMPLE_PROFILES,
    WORK_STYLES,
    get_career_by_slug,
    list_careers,
)

app = Flask(__name__)

MODE_LABELS = {
    "hybrid": "Hybrid (75% overlap + 25% Decision Tree)",
    "baseline": "Rule-based Overlap Baseline",
    "ml": "scikit-learn Decision Tree",
}


@app.route("/")
def home():
    featured_slugs = [
        "software-developer",
        "web-developer",
        "data-analyst",
        "ai-ml-engineer",
        "cybersecurity-analyst",
        "ui-ux-designer",
    ]
    featured_careers = []
    for slug in featured_slugs:
        title, profile = get_career_by_slug(slug)
        if title and profile:
            featured_careers.append({"title": title, **profile})

    return render_template(
        "index.html",
        featured_careers=featured_careers,
        total_careers=len(CAREERS),
        total_skills=len(ALL_SKILLS),
        model_meta=MODEL_METADATA,
    )


@app.route("/assessment")
def assessment():
    preselect_interest = request.args.get("interest", "").strip()
    preselect_skill = request.args.get("skill", "").strip()
    return render_template(
        "assessment.html",
        education_levels=EDUCATION_LEVELS,
        work_styles=WORK_STYLES,
        interests=ALL_INTERESTS,
        skills=ALL_SKILLS,
        sample_profiles=SAMPLE_PROFILES,
        preselect_interest=preselect_interest,
        preselect_skill=preselect_skill,
        mode_labels=MODE_LABELS,
    )


@app.route("/recommend", methods=["GET", "POST"])
def recommend():
    if request.method == "GET":
        return redirect(url_for("assessment"))

    name = request.form.get("name", "").strip() or "Student"
    education = request.form.get("education", "").strip() or "Not specified"
    work_style = request.form.get("work_style", "").strip() or None
    mode = request.form.get("mode", "hybrid").strip()

    interests = [item for item in request.form.getlist("interests") if item in ALL_INTERESTS]
    skills = [item for item in request.form.getlist("skills") if item in ALL_SKILLS]

    if not interests and not skills:
        return (
            render_template(
                "assessment.html",
                education_levels=EDUCATION_LEVELS,
                work_styles=WORK_STYLES,
                interests=ALL_INTERESTS,
                skills=ALL_SKILLS,
                sample_profiles=SAMPLE_PROFILES,
                mode_labels=MODE_LABELS,
                error="Please select at least one interest or skill so we can calculate matches.",
                submitted_name=name if name != "Student" else "",
                submitted_education=education,
                submitted_work_style=work_style,
                submitted_mode=mode,
            ),
            400,
        )

    outcome = recommend_with_mode(interests, skills, work_style=work_style, mode=mode)
    work_style_label = next(
        (ws["label"] for ws in WORK_STYLES if ws["id"] == work_style),
        None,
    )

    return render_template(
        "results.html",
        name=name,
        education=education,
        work_style_label=work_style_label,
        selected_interests=interests,
        selected_skills=skills,
        mode=outcome["mode"],
        mode_label=MODE_LABELS[outcome["mode"]],
        ml_top_career=outcome["ml_top_career"],
        ml_top_probability=outcome["ml_top_probability"],
        results=outcome["top_results"],
        other_results=outcome["all_results"][3:],
    )


@app.route("/careers")
def careers():
    selected_category = request.args.get("category", "All").strip() or "All"
    query = request.args.get("q", "").strip()
    items = list_careers(category=selected_category, query=query)
    return render_template(
        "careers.html",
        careers=items,
        categories=CATEGORIES,
        selected_category=selected_category,
        query=query,
        total_count=len(CAREERS),
    )


@app.route("/careers/<slug>")
def career_detail(slug: str):
    title, profile = get_career_by_slug(slug)
    if not title or not profile:
        return render_template("404.html"), 404

    related = [
        {"title": other_title, **other_profile}
        for other_title, other_profile in CAREERS.items()
        if other_profile["slug"] != slug and other_profile["category"] == profile["category"]
    ][:3]

    return render_template(
        "career_detail.html",
        title=title,
        career=profile,
        related=related,
    )


@app.route("/roadmaps")
def roadmaps():
    selected_slug = request.args.get("career", "software-developer").strip()
    selected_title, selected_career = get_career_by_slug(selected_slug)
    if not selected_title:
        selected_title, selected_career = get_career_by_slug("software-developer")

    all_items = [{"title": t, **p} for t, p in CAREERS.items()]
    return render_template(
        "roadmaps.html",
        careers=all_items,
        selected_title=selected_title,
        selected_career=selected_career,
    )


@app.route("/methodology")
def methodology():
    return render_template(
        "methodology.html",
        model_meta=MODEL_METADATA,
        career_count=len(CAREERS),
        interest_count=len(ALL_INTERESTS),
        skill_count=len(ALL_SKILLS),
        mode_labels=MODE_LABELS,
    )


# ---------------------------------------------------------------------------
# Public JSON API endpoints
# ---------------------------------------------------------------------------


@app.route("/api/health")
def api_health():
    return jsonify({"status": "ok", "careers": len(CAREERS)})


@app.route("/api/careers")
def api_careers():
    category = request.args.get("category")
    query = request.args.get("q")
    return jsonify({"careers": list_careers(category=category, query=query)})


@app.route("/api/careers/<slug>")
def api_career_detail(slug: str):
    title, profile = get_career_by_slug(slug)
    if not title or not profile:
        return jsonify({"error": "Career not found"}), 404
    return jsonify({"title": title, **profile})


@app.route("/api/recommend", methods=["POST"])
def api_recommend():
    payload = request.get_json(silent=True) or {}
    interests = payload.get("interests") or []
    skills = payload.get("skills") or []
    work_style = payload.get("work_style") or None
    mode = payload.get("mode") or "hybrid"

    if not isinstance(interests, list) or not isinstance(skills, list):
        return jsonify({"error": "interests and skills must be arrays"}), 400

    valid_interests = [i for i in interests if i in ALL_INTERESTS]
    valid_skills = [s for s in skills if s in ALL_SKILLS]

    if not valid_interests and not valid_skills:
        return jsonify({"error": "Provide at least one valid interest or skill"}), 400

    outcome = recommend_with_mode(
        valid_interests,
        valid_skills,
        work_style=work_style,
        mode=mode,
    )
    return jsonify(outcome)


@app.errorhandler(404)
def handle_404(_error):
    return render_template("404.html"), 404


@app.errorhandler(500)
def handle_500(_error):
    return render_template("500.html"), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "1") == "1"
    app.run(host="0.0.0.0", port=port, debug=debug)
