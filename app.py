import json
from pathlib import Path
from flask import Flask, render_template, jsonify, request

app = Flask(__name__)
DATA_DIR = Path(__file__).parent / "data"


def load_json(filename):
    filepath = DATA_DIR / filename
    if filepath.exists():
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)
    return None


@app.route("/")
def index():
    topics_data = load_json("topics.json")
    deps_data = load_json("dependencies.json")
    clusters_data = load_json("clusters.json")

    subjects = {}
    if topics_data:
        for t in topics_data.get("topics", []):
            subj = t.get("subject", "Uncategorized")
            if subj not in subjects:
                subjects[subj] = {"count": 0, "domains": set()}
            subjects[subj]["count"] += 1
            if t.get("domain"):
                subjects[subj]["domains"].add(t["domain"])

    for s in subjects:
        subjects[s]["domains"] = sorted(subjects[s]["domains"])

    return render_template(
        "index.html",
        subjects=subjects,
        topic_count=topics_data.get("topicCount", 0) if topics_data else 0,
        dep_count=deps_data.get("edgeCount", 0) if deps_data else 0,
        cluster_count=clusters_data.get("clusterCount", 0) if clusters_data else 0,
    )


@app.route("/subject/<subject_name>")
def subject_page(subject_name):
    topics_data = load_json("topics.json")
    deps_data = load_json("dependencies.json")

    topics = []
    if topics_data:
        topics = [t for t in topics_data["topics"] if t["subject"] == subject_name]

    deps = []
    topic_ids = {t["id"] for t in topics}
    if deps_data:
        deps = [
            d for d in deps_data["dependencies"]
            if d["topicId"] in topic_ids or d["prerequisiteId"] in topic_ids
        ]

    domains = {}
    for t in topics:
        dom = t.get("domain", "Uncategorized")
        if dom not in domains:
            domains[dom] = []
        domains[dom].append(t)

    return render_template(
        "subject.html",
        subject=subject_name,
        domains=domains,
        topics=topics,
        dependencies=deps,
        topic_count=len(topics),
    )


@app.route("/topic/<topic_id>")
def topic_detail(topic_id):
    topics_data = load_json("topics.json")
    deps_data = load_json("dependencies.json")

    if not topics_data:
        return "Data not found", 404

    topic = None
    for t in topics_data["topics"]:
        if t["id"] == topic_id:
            topic = t
            break

    if not topic:
        return "Topic not found", 404

    by_id = {t["id"]: t for t in topics_data["topics"]}
    prerequisites = []
    dependents = []

    if deps_data:
        for d in deps_data["dependencies"]:
            if d["topicId"] == topic_id and d["prerequisiteId"] in by_id:
                prerequisites.append({
                    "topic": by_id[d["prerequisiteId"]],
                    "strength": d.get("strength", "soft"),
                    "reason": d.get("reason", ""),
                })
            if d["prerequisiteId"] == topic_id and d["topicId"] in by_id:
                dependents.append({
                    "topic": by_id[d["topicId"]],
                    "strength": d.get("strength", "soft"),
                    "reason": d.get("reason", ""),
                })

    return render_template(
        "topic.html",
        topic=topic,
        prerequisites=prerequisites,
        dependents=dependents,
    )


@app.route("/graph")
def graph_view():
    topics_data = load_json("topics.json")
    deps_data = load_json("dependencies.json")
    return render_template(
        "graph.html",
        topics=topics_data.get("topics", []) if topics_data else [],
        dependencies=deps_data.get("dependencies", []) if deps_data else [],
    )


@app.route("/api/topics")
def api_topics():
    data = load_json("topics.json")
    if data:
        return jsonify(data)
    return jsonify({"topics": []})


@app.route("/api/dependencies")
def api_dependencies():
    data = load_json("dependencies.json")
    if data:
        return jsonify(data)
    return jsonify({"dependencies": []})


@app.route("/api/stats")
def api_stats():
    topics_data = load_json("topics.json")
    deps_data = load_json("dependencies.json")
    manifest = load_json("manifest.json")

    if not topics_data:
        return jsonify({})

    subjects = {}
    for t in topics_data.get("topics", []):
        subj = t.get("subject", "Uncategorized")
        subjects[subj] = subjects.get(subj, 0) + 1

    return jsonify({
        "topics": topics_data.get("topicCount", 0),
        "dependencies": deps_data.get("edgeCount", 0) if deps_data else 0,
        "subjects": subjects,
        "version": manifest.get("taxonomyVersion", "unknown") if manifest else "unknown",
    })


@app.route("/logo-preview")
def logo_preview():
    return render_template("logo-preview.html")


@app.route("/api/set-logo-font", methods=["POST"])
def set_logo_font():
    font_name = request.json.get("font")
    font_map = {
        "Space Grotesk": "'Space Grotesk', sans-serif",
        "Playfair Display": "'Playfair Display', serif",
        "Montserrat": "'Montserrat', sans-serif",
        "Orbitron": "'Orbitron', sans-serif",
        "Inter": "'Inter', sans-serif",
    }
    return jsonify({"font": font_map.get(font_name, "'Inter', sans-serif")})


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=1200)
