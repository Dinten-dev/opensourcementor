from flask import Flask, render_template, request, jsonify
from services.doc_ingest import extract_and_embed
from services.qdrant_client import search_similar
from services.llm_api import query_llm, generate_roadmap_from_text

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/upload", methods=["POST"])
def upload():
    """Upload und automatische Roadmap-Erstellung"""
    try:
        file = request.files["file"]
        result = extract_and_embed(file)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/chat", methods=["POST"])
def chat():
    """Chat mit Kontextsuche in Qdrant"""
    try:
        prompt = request.json.get("prompt", "")
        context = search_similar(prompt)
        answer = query_llm(prompt, context)
        return jsonify({"response": answer})
    except Exception as e:
        return jsonify({"error": str(e), "response": "Fehler bei der Anfrage."}), 500


@app.route("/roadmap", methods=["POST"])
def roadmap():
    """Roadmap neu generieren aus Text oder Dateiname"""
    try:
        data = request.get_json(force=True) or {}
        text = data.get("text")

        if not text and "filename" in data:
            text = f"Lernziele aus Datei: {data['filename']}"
        if not text:
            text = "Allgemeine Lernziele"

        steps = generate_roadmap_from_text(text)
        return jsonify({"steps": steps})
    except Exception as e:
        return jsonify({"error": str(e), "steps": []}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)