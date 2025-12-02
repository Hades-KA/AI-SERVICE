import os, time
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from services.analyzer import parse_cv, score_match

load_dotenv()
API_KEY = os.getenv("AI_API_KEY", "dev-key")
MODEL_VERSION = os.getenv("MODEL_VERSION", "it_scoring_v1")
PORT = int(os.getenv("PORT", "8001"))

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})


def _auth_or_403():
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        return False
    token = auth.split(" ", 1)[1].strip()
    return token == API_KEY


@app.get("/health")
def health():
    return jsonify({"status": "ok", "model_version": MODEL_VERSION})


@app.post("/v1/parse-cv")
def api_parse_cv():
    if not _auth_or_403():
        return jsonify({"error": "Forbidden"}), 403
    body = request.get_json(silent=True) or {}
    resume_url = body.get("resume_url")
    t0 = time.time()
    try:
        data = parse_cv(resume_url=resume_url)
        return jsonify(
            {
                "request_id": f"req_{int(t0)}",
                "candidate": data,
                "model_version": MODEL_VERSION,
                "duration_ms": int((time.time() - t0) * 1000),
            }
        )
    except Exception as e:
        return jsonify({"error": {"code": "PARSE_ERROR", "message": str(e)}}), 422


@app.post("/v1/score-match")
def api_score_match():
    if not _auth_or_403():
        return jsonify({"error": "Forbidden"}), 403
    body = request.get_json(silent=True) or {}
    jd_text = (body.get("jd_text") or "").strip()
    must = body.get("must_have_skills") or []
    nice = body.get("nice_to_have_skills") or []
    resume_url = body.get("resume_url")
    app_id = body.get("application_id")

    if not jd_text:
        return (
            jsonify(
                {"error": {"code": "MISSING_JD", "message": "jd_text is required"}}
            ),
            422,
        )
    if not resume_url:
        return (
            jsonify(
                {
                    "error": {
                        "code": "MISSING_RESUME",
                        "message": "resume_url is required",
                    }
                }
            ),
            422,
        )

    t0 = time.time()
    try:
        out = score_match(jd_text, must, nice, resume_url=resume_url)
        out.update(
            {
                "request_id": f"req_{int(t0)}",
                "application_id": app_id,
                "model_version": MODEL_VERSION,
                "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "duration_ms": int((time.time() - t0) * 1000),
            }
        )
        return jsonify(out)
    except Exception as e:
        return jsonify({"error": {"code": "SCORE_ERROR", "message": str(e)}}), 422


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=PORT, debug=True)
