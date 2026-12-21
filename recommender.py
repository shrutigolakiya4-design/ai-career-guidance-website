"""Starter career-matching engine.

This transparent scoring baseline is used for the first working version.
A trained ML model can replace or augment it in the next development stage.
"""

CAREERS = {
    "Software Developer": {
        "interests": ["Technology", "Problem Solving", "Building Apps"],
        "skills": ["Python", "Java", "JavaScript", "Problem Solving"],
        "roadmap": ["Learn programming fundamentals", "Build 2 small applications",
                    "Learn data structures and algorithms", "Create a portfolio project"]
    },
    "Data Analyst": {
        "interests": ["Data", "Mathematics", "Research"],
        "skills": ["Python", "SQL", "Problem Solving"],
        "roadmap": ["Learn Excel or spreadsheets", "Practice SQL",
                    "Learn Python data analysis", "Build a data dashboard"]
    },
    "AI / Machine Learning Engineer": {
        "interests": ["Technology", "Data", "Research", "Problem Solving"],
        "skills": ["Python", "Mathematics", "Problem Solving"],
        "roadmap": ["Strengthen Python and mathematics", "Learn machine learning basics",
                    "Train and evaluate a small model", "Publish an AI project"]
    },
    "Web Developer": {
        "interests": ["Building Apps", "Design", "Technology"],
        "skills": ["HTML", "CSS", "JavaScript", "PHP"],
        "roadmap": ["Learn HTML and CSS", "Practice JavaScript",
                    "Build responsive websites", "Create and deploy a full-stack project"]
    },
    "Cybersecurity Analyst": {
        "interests": ["Technology", "Problem Solving", "Research"],
        "skills": ["Problem Solving", "Networking", "Python"],
        "roadmap": ["Learn networking fundamentals", "Study security principles",
                    "Practice in legal learning labs", "Prepare a security portfolio"]
    }
}

def recommend_careers(interests, skills):
    selected_interests = set(interests)
    selected_skills = set(skills)
    scored = []

    for career, profile in CAREERS.items():
        interest_matches = selected_interests.intersection(profile["interests"])
        skill_matches = selected_skills.intersection(profile["skills"])
        total_possible = len(profile["interests"]) + len(profile["skills"])
        score = round(
            100 * (len(interest_matches) + len(skill_matches)) / total_possible
        ) if total_possible else 0

        missing = sorted(set(profile["skills"]) - selected_skills)
        scored.append({
            "title": career,
            "score": score,
            "matched_skills": sorted(skill_matches),
            "missing_skills": missing,
            "roadmap": profile["roadmap"]
        })

    return sorted(scored, key=lambda item: item["score"], reverse=True)[:3]
