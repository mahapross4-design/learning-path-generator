# AI Learning Path Generator - DAS-AI-013
# Q-Learning based personalized learning path generator
from flask import Flask, request, render_template_string
import random

app = Flask(__name__)

# 13 Topics Database
TOPICS = [
    {"name": "Python Basics", "goal": "ML", "style": "Video", "skill": 1, "hours": 10, "pre": []},
    {"name": "Python OOP", "goal": "ML", "style": "Video", "skill": 2, "hours": 12, "pre": ["Python Basics"]},
    {"name": "Statistics", "goal": "ML", "style": "Reading", "skill": 2, "hours": 15, "pre": []},
    {"name": "Linear Algebra", "goal": "ML", "style": "Reading", "skill": 2, "hours": 14, "pre": []},
    {"name": "NumPy & Pandas", "goal": "ML", "style": "Video", "skill": 2, "hours": 12, "pre": ["Python Basics"]},
    {"name": "Data Visualization", "goal": "ML", "style": "Video", "skill": 2, "hours": 10, "pre": ["NumPy & Pandas"]},
    {"name": "ML Basics", "goal": "ML", "style": "Video", "skill": 3, "hours": 18, "pre": ["Statistics", "NumPy & Pandas"]},
    {"name": "Supervised Learning", "goal": "ML", "style": "Practice", "skill": 3, "hours": 20, "pre": ["ML Basics"]},
    {"name": "Unsupervised Learning", "goal": "ML", "style": "Practice", "skill": 3, "hours": 16, "pre": ["ML Basics"]},
    {"name": "Deep Learning", "goal": "ML", "style": "Video", "skill": 4, "hours": 25, "pre": ["Supervised Learning"]},
    {"name": "NLP", "goal": "ML", "style": "Practice", "skill": 4, "hours": 20, "pre": ["Deep Learning"]},
    {"name": "Computer Vision", "goal": "ML", "style": "Practice", "skill": 4, "hours": 20, "pre": ["Deep Learning"]},
    {"name": "Capstone Project", "goal": "ML", "style": "Practice", "skill": 4, "hours": 30, "pre": ["Supervised Learning", "Unsupervised Learning"]},
]

# Q-Learning
Q = {}
def get_reward(topic, goal, style, skill, known):
    r = 0
    if topic["goal"] == goal: r += 10
    if topic["style"] == style: r += 5
    for p in topic["pre"]:
        if p not in known: r -= 8
    if abs(topic["skill"] - skill) > 1: r -= 3
    return r

def train_q(goal, style, skill, known):
    global Q
    Q = {}
    alpha, gamma, episodes = 0.1, 0.9, 500
    for _ in range(episodes):
        for t in TOPICS:
            s = t["name"]
            if s not in Q: Q[s] = 0
            r = get_reward(t, goal, style, skill, known)
            # max Q of next state (simplified)
            max_next = max([Q.get(x["name"], 0) for x in TOPICS])
            Q[s] += alpha * (r + gamma * max_next - Q[s])
    return Q

HTML_FORM = """
<h1>AI Learning Path Generator</h1>
<p>Enter your profile to get personalized path</p>
<form method="post">
Name: <input name="name" required><br><br>
Goal: <select name="goal"><option>ML</option><option>Data Science</option></select><br><br>
Skill (1-5): <input name="skill" type="number" min="1" max="5" value="2"><br><br>
Pace: <select name="pace"><option>Slow</option><option>Medium</option><option>Fast</option></select><br><br>
Style: <select name="style"><option>Video</option><option>Reading</option><option>Practice</option></select><br><br>
Hours per day: <input name="hours" type="number" value="5"><br><br>
Known Topics (comma separated): <input name="known" placeholder="Python Basics"><br><br>
<button>Generate Path</button>
</form>
"""

HTML_RESULT = """
<h1>Your Personalized Path - {{name}}</h1>
<p>Goal: {{goal}} | Skill: {{skill}} | Style: {{style}}</p>
<table border="1" cellpadding="8"><tr><th>Step</th><th>Topic</th><th>Q-Value</th><th>Hours</th></tr>
{% for t in path %}<tr><td>{{loop.index}}</td><td>{{t.name}}</td><td>{{t.q}}</td><td>{{t.hours}}</td></tr>{% endfor %}
</table>
<p><b>Total Hours:</b> {{total}} | <b>Estimated Days:</b> {{days}}</p>
<a href="/">Generate Again</a>
"""

@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        name = request.form.get("name", "Student")
        goal = request.form.get("goal", "ML")
        skill = int(request.form.get("skill", 2))
        style = request.form.get("style", "Video")
        hours = int(request.form.get("hours", 5))
        known_str = request.form.get("known", "")
        known = [x.strip() for x in known_str.split(",") if x.strip()]
        q = train_q(goal, style, skill, known)
        # Generate path: sort unknown topics by Q-value
        path = []
        for t in TOPICS:
            if t["name"] not in known:
                path.append({"name": t["name"], "q": round(q.get(t["name"], 0), 2), "hours": t["hours"]})
        path = sorted(path, key=lambda x: x["q"], reverse=True)
        total = sum([p["hours"] for p in path])
        days = round(total / max(hours, 1), 1)
        return render_template_string(HTML_RESULT, name=name, goal=goal, skill=skill, style=style, path=path, total=total, days=days)
    return HTML_FORM

if __name__ == "__main__":
    app.run(debug=True)
