"""Starter scikit-learn Decision Tree classifier and hybrid matcher.

This module extends the original starter DecisionTreeClassifier to cover all
careers in the catalog and exposes transparent model metadata alongside a
hybrid scoring helper that pairs ML probabilities with direct skill overlap.

Note: Training examples below are hand-authored illustrative profiles, not
empirical labor-market records or validated predictors of employment outcomes.
"""

from __future__ import annotations

from sklearn.feature_extraction import DictVectorizer
from sklearn.tree import DecisionTreeClassifier

from recommender import CAREERS, rank_all_careers

# Illustrative training profiles (4 per career = 40 examples total)
training_data = [
    # Software Developer
    (["Technology", "Building Apps"], ["Python", "Java"], "Software Developer"),
    (["Technology", "Problem Solving"], ["Python", "JavaScript", "Git"], "Software Developer"),
    (["Building Apps", "Automation"], ["Java", "Git", "Problem Solving"], "Software Developer"),
    (["Technology", "Building Apps", "Problem Solving"], ["Python", "Git"], "Software Developer"),
    # Web Developer
    (["Building Apps", "Design"], ["HTML", "CSS", "JavaScript"], "Web Developer"),
    (["Design", "Technology"], ["HTML", "CSS", "PHP"], "Web Developer"),
    (["User Experience", "Building Apps"], ["HTML", "CSS", "JavaScript", "Git"], "Web Developer"),
    (["Design", "User Experience"], ["HTML", "CSS", "PHP"], "Web Developer"),
    # Data Analyst
    (["Data", "Mathematics"], ["Python", "SQL"], "Data Analyst"),
    (["Data", "Research"], ["Python", "SQL", "Statistics"], "Data Analyst"),
    (["Data", "Problem Solving"], ["SQL", "Statistics", "Mathematics"], "Data Analyst"),
    (["Mathematics", "Research"], ["SQL", "Statistics"], "Data Analyst"),
    # AI / Machine Learning Engineer
    (["Technology", "Research", "Data"], ["Python", "Mathematics"], "AI / Machine Learning Engineer"),
    (["Data", "Problem Solving", "Mathematics"], ["Python", "Statistics"], "AI / Machine Learning Engineer"),
    (["Research", "Mathematics", "Data"], ["Python", "Mathematics", "Statistics"], "AI / Machine Learning Engineer"),
    (["Technology", "Data", "Research"], ["Python", "SQL", "Mathematics"], "AI / Machine Learning Engineer"),
    # Cybersecurity Analyst
    (["Technology", "Problem Solving", "Security"], ["Networking", "Python"], "Cybersecurity Analyst"),
    (["Research", "Security"], ["Networking", "Linux", "Problem Solving"], "Cybersecurity Analyst"),
    (["Security", "Technology"], ["Networking", "Linux"], "Cybersecurity Analyst"),
    (["Security", "Problem Solving"], ["Linux", "Networking", "Python"], "Cybersecurity Analyst"),
    # UI/UX Designer
    (["Design", "User Experience"], ["UI Prototyping", "HTML", "CSS"], "UI/UX Designer"),
    (["Design", "Research"], ["UI Prototyping", "Problem Solving"], "UI/UX Designer"),
    (["User Experience", "Building Apps", "Design"], ["UI Prototyping", "CSS"], "UI/UX Designer"),
    (["User Experience", "Research"], ["UI Prototyping", "HTML"], "UI/UX Designer"),
    # Cloud & DevOps Engineer
    (["Cloud Infrastructure", "Automation"], ["Linux", "Cloud Basics", "Git"], "Cloud & DevOps Engineer"),
    (["Cloud Infrastructure", "Technology"], ["Linux", "Cloud Basics", "Networking"], "Cloud & DevOps Engineer"),
    (["Automation", "Security"], ["Linux", "Python", "Cloud Basics"], "Cloud & DevOps Engineer"),
    (["Cloud Infrastructure", "Automation", "Security"], ["Cloud Basics", "Git", "Networking"], "Cloud & DevOps Engineer"),
    # Mobile App Developer
    (["Mobile", "Building Apps"], ["Java", "Git"], "Mobile App Developer"),
    (["Mobile", "Design", "User Experience"], ["JavaScript", "TypeScript", "UI Prototyping"], "Mobile App Developer"),
    (["Mobile", "Technology"], ["Java", "JavaScript", "Git"], "Mobile App Developer"),
    (["Mobile", "Building Apps", "User Experience"], ["TypeScript", "UI Prototyping"], "Mobile App Developer"),
    # Database Administrator
    (["Data", "Security"], ["SQL", "Linux"], "Database Administrator"),
    (["Data", "Technology", "Security"], ["SQL", "Networking", "Linux"], "Database Administrator"),
    (["Data", "Problem Solving"], ["SQL", "Linux", "Python"], "Database Administrator"),
    (["Security", "Data"], ["SQL", "Networking"], "Database Administrator"),
    # QA & Automation Engineer
    (["Automation", "Problem Solving"], ["Testing", "Python", "Git"], "QA & Automation Engineer"),
    (["Automation", "User Experience"], ["Testing", "JavaScript"], "QA & Automation Engineer"),
    (["Problem Solving", "Technology"], ["Testing", "SQL", "Git"], "QA & Automation Engineer"),
    (["Automation", "User Experience", "Problem Solving"], ["Testing", "Python", "JavaScript"], "QA & Automation Engineer"),
]


def prepare_features(interests: list[str], skills: list[str]) -> dict[str, int]:
    """Encode selected interests and skills as binary indicator features."""
    return {
        **{"interest_" + x: 1 for x in interests},
        **{"skill_" + x: 1 for x in skills},
    }


X = [prepare_features(i, s) for i, s, _ in training_data]
y = [c for _, _, c in training_data]

vectorizer = DictVectorizer(sparse=False)
X_vectorized = vectorizer.fit_transform(X)

model = DecisionTreeClassifier(
    random_state=42,
    max_depth=10,
    min_samples_leaf=1,
)
model.fit(X_vectorized, y)

# Build a profile summary for every career in the training set
career_profiles: dict[str, dict[str, set[str]]] = {}
for interests, skills, career in training_data:
    if career not in career_profiles:
        career_profiles[career] = {"interests": set(), "skills": set()}
    career_profiles[career]["interests"].update(interests)
    career_profiles[career]["skills"].update(skills)

MODEL_METADATA = {
    "algorithm": "DecisionTreeClassifier (scikit-learn)",
    "vectorizer": "DictVectorizer (binary one-hot features)",
    "training_samples": len(training_data),
    "feature_count": len(vectorizer.feature_names_),
    "career_classes": len(model.classes_),
    "classes": list(model.classes_),
    "tree_depth": int(model.get_depth()),
    "note": (
        "Trained on 40 hand-authored illustrative student profiles (4 per career). "
        "It demonstrates an end-to-end scikit-learn pipeline and should not be "
        "treated as a validated predictor of real-world hiring outcomes."
    ),
}


def get_ml_probabilities(interests: list[str], skills: list[str]) -> tuple[str, dict[str, float]]:
    """Return top predicted class and per-career probabilities (0–100)."""
    student_features = prepare_features(interests, skills)
    student_vector = vectorizer.transform([student_features])
    probs = model.predict_proba(student_vector)[0]
    prob_map = {
        cls: round(float(prob) * 100, 1)
        for cls, prob in zip(model.classes_, probs)
    }
    predicted_career = str(model.predict(student_vector)[0])
    return predicted_career, prob_map


def predict_careers(interests: list[str], skills: list[str], top_k: int = 3) -> list[dict]:
    """Predict and score top careers using the Decision Tree classifier."""
    has_input = bool(interests or skills)
    predicted_career, prob_map = get_ml_probabilities(interests, skills)
    ranked = rank_all_careers(interests, skills)

    results = []
    for item in ranked:
        ml_prob = prob_map.get(item["title"], 0.0) if has_input else 0.0
        results.append(
            {
                **item,
                "career": item["title"],
                "ml_prediction": has_input and item["title"] == predicted_career,
                "ml_probability": ml_prob,
                "score": round(0.55 * item["baseline_score"] + 0.45 * ml_prob) if has_input else 0,
            }
        )

    return sorted(
        results,
        key=lambda x: (x["ml_prediction"], x["ml_probability"], x["baseline_score"]),
        reverse=True,
    )[:top_k]


def recommend_with_mode(
    interests: list[str],
    skills: list[str],
    work_style: str | None = None,
    mode: str = "hybrid",
) -> dict:
    """Return full ranked recommendations using hybrid, baseline, or ml mode."""
    normalized_mode = mode if mode in {"hybrid", "baseline", "ml"} else "hybrid"
    has_input = bool(interests or skills)

    baseline_ranked = rank_all_careers(interests, skills, work_style=work_style)
    predicted_career, prob_map = get_ml_probabilities(interests, skills)

    enriched = []
    for item in baseline_ranked:
        ml_prob = prob_map.get(item["title"], 0.0) if has_input else 0.0
        is_ml_top = has_input and item["title"] == predicted_career

        if normalized_mode == "baseline":
            final_score = item["baseline_score"]
        elif normalized_mode == "ml":
            final_score = round(0.55 * item["baseline_score"] + 0.45 * ml_prob) if has_input else 0
        else:
            final_score = (
                min(100, round(0.75 * item["baseline_score"] + 0.25 * ml_prob))
                if has_input
                else 0
            )

        enriched.append(
            {
                **item,
                "score": final_score,
                "ml_probability": ml_prob,
                "ml_prediction": is_ml_top,
            }
        )

    if normalized_mode == "ml":
        enriched.sort(
            key=lambda x: (x["ml_prediction"], x["ml_probability"], x["baseline_score"]),
            reverse=True,
        )
    else:
        enriched.sort(
            key=lambda x: (x["score"], x["ml_prediction"], x["skill_score"], x["interest_score"]),
            reverse=True,
        )

    return {
        "mode": normalized_mode,
        "ml_top_career": predicted_career if has_input else None,
        "ml_top_probability": prob_map.get(predicted_career, 0.0) if has_input else 0.0,
        "top_results": enriched[:3],
        "all_results": enriched,
        "total_careers": len(CAREERS),
    }
