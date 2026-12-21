from flask import Flask, render_template, request
from recommender import recommend_careers

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/recommend", methods=["POST"])
def recommend():
    name = request.form.get("name", "").strip() or "Student"
    education = request.form.get("education", "")
    interests = request.form.getlist("interests")
    skills = request.form.getlist("skills")

    results = recommend_careers(interests, skills)
    return render_template(
        "results.html",
        name=name,
        education=education,
        results=results
    )

if __name__ == "__main__":
    app.run(debug=True)
