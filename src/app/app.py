"""
app.py

Flask web dashboard for the Technical Debt Analyzer.

Run from the project root with:
    python3 -m src.app.app
Then open http://127.0.0.1:5001

Pages:
    /                              landing page
    /upload                        upload form
    /analyze        (POST)         runs the analysis, redirects to the results
    /results/<id>                  quality gate, ranking, file notes
    /results/<id>/charts           first chart page
    /results/<id>/charts/<chart>   one page per chart
"""

from __future__ import annotations

import secrets
import tempfile
import threading
import zipfile
from collections import OrderedDict
from pathlib import Path

from flask import Flask, Response, abort, redirect, render_template, request, url_for
from plotly.offline import get_plotlyjs
from werkzeug.utils import secure_filename

from ..pipeline import predict_project
from .charts import build_charts

app = Flask(__name__)
# /charts and /charts/distribution both serve the first chart; do not redirect one to the other.
app.url_map.redirect_defaults = False
app.config["MAX_CONTENT_LENGTH"] = 500 * 1024 * 1024  # 500 MB upload limit

ALLOWED_SUFFIXES = {".py", ".zip"}
_PLOTLY_JS = None

# Finished analyses are kept in memory so the results and chart pages can be
# opened (and reopened) after the upload. Only the newest MAX_STORED are kept.
MAX_STORED = 20
_RESULTS: "OrderedDict[str, dict]" = OrderedDict()
_LOCK = threading.Lock()

# URL name -> page title, in the order shown in the chart tabs.
CHART_PAGES = {
    "distribution": "Risk levels",
    "scores": "Risk scores",
    "complexity": "Complexity",
    "smells": "Smells",
    "heatmap": "Score drivers",
}


def _store_result(result: dict) -> str:
    result_id = secrets.token_urlsafe(8)
    with _LOCK:
        _RESULTS[result_id] = result
        while len(_RESULTS) > MAX_STORED:
            _RESULTS.popitem(last=False)
    return result_id


def _get_result(result_id: str):
    with _LOCK:
        return _RESULTS.get(result_id)


def _expired():
    return render_template(
        "upload.html",
        error="That report is no longer available. Upload the project again.",
    ), 404


@app.errorhandler(413)
def too_large(_error):
    return render_template(
        "upload.html",
        error="That upload is too large (limit 500 MB). Re-zip the project "
              "without venv/, .git/ or node_modules/ folders.",
    ), 413


@app.route("/plotly.js")
def plotly_js():
    """Serve plotly.js from the installed package so charts work offline."""
    global _PLOTLY_JS
    if _PLOTLY_JS is None:
        _PLOTLY_JS = get_plotlyjs()
    return Response(
        _PLOTLY_JS,
        mimetype="application/javascript",
        headers={"Cache-Control": "public, max-age=86400"},
    )


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")


@app.route("/upload", methods=["GET"])
def upload():
    return render_template("upload.html")


@app.route("/analyze", methods=["POST"])
def analyze():
    uploaded = request.files.get("project")
    if uploaded is None or uploaded.filename == "":
        return render_template("upload.html", error="Please choose a file to upload."), 400

    filename = secure_filename(uploaded.filename)
    suffix = Path(filename).suffix.lower()
    if suffix not in ALLOWED_SUFFIXES:
        return render_template("upload.html", error="Only .py and .zip files are supported."), 400

    with tempfile.TemporaryDirectory(prefix="tda_upload_") as tmp:
        saved_path = Path(tmp) / filename
        uploaded.save(saved_path)
        try:
            result = predict_project(saved_path)
        except zipfile.BadZipFile:
            return render_template("upload.html", error="That file is not a valid .zip archive."), 400
        except (ValueError, FileNotFoundError) as exc:
            return render_template("upload.html", error=str(exc)), 400

    result_id = _store_result(result)
    # 303 so a refresh of the results page never re-submits the upload.
    return redirect(url_for("results", result_id=result_id), code=303)


@app.route("/results/<result_id>")
def results(result_id):
    result = _get_result(result_id)
    if result is None:
        return _expired()
    return render_template("results.html", result=result, result_id=result_id)


@app.route("/results/<result_id>/charts", defaults={"chart": "distribution"})
@app.route("/results/<result_id>/charts/<chart>")
def charts_page(result_id, chart):
    result = _get_result(result_id)
    if result is None:
        return _expired()
    if chart not in CHART_PAGES:
        abort(404)

    try:
        charts = build_charts(result)
    except Exception:
        # Charts are optional: log the problem, but keep the page usable.
        app.logger.exception("Chart generation failed")
        charts = {}

    return render_template(
        "charts.html",
        result=result,
        result_id=result_id,
        chart_pages=CHART_PAGES,
        current=chart,
        chart_html=charts.get(chart, ""),
        note=charts.get("note", ""),
    )


if __name__ == "__main__":
    # Port 5001, because macOS uses port 5000 for AirPlay Receiver.
    # debug=True is for local development only.
    app.run(host="127.0.0.1", port=5001, debug=True)