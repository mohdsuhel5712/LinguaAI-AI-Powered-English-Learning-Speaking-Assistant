
import json
from pathlib import Path

from flask import Blueprint, render_template, jsonify, abort

# --------------------------------------------------
# LEARNING MODULE BLUEPRINT
# --------------------------------------------------

learning_bp = Blueprint(
    "learning",
    __name__,
    template_folder="templates",
    url_prefix="/learning"
)

# --------------------------------------------------
# DATA DIRECTORY
# --------------------------------------------------

DATA_DIR = Path(__file__).resolve().parent / "data"

# --------------------------------------------------
# JSON DATA LOADER
# --------------------------------------------------

def load_json(filename):

    file_path = DATA_DIR / filename

    if not file_path.exists():
        raise FileNotFoundError(
            f"Learning data file not found: {filename}"
        )

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)

# --------------------------------------------------
# LEARNING DASHBOARD
# --------------------------------------------------

@learning_bp.route("/dashboard")
def dashboard():

    try:
        curriculum = load_json("curriculum.json")

    except (FileNotFoundError, json.JSONDecodeError):
        curriculum = {}

    return render_template(
        "dashboard.html",
        curriculum=curriculum
    )

# --------------------------------------------------
# LESSON PAGE
# --------------------------------------------------

@learning_bp.route("/lesson/<category>/<lesson_id>")
def lesson(category, lesson_id):

    allowed_categories = {
        "fundamentals": "fundamentals.json",
        "sentence_formation": "sentence_formation.json",
        "daily_english": "daily_english.json",
        "grammar": "grammar.json",
        "communication": "communication.json",
        "fluency": "fluency.json"
    }

    filename = allowed_categories.get(category)

    if not filename:
        abort(404)

    try:
        data = load_json(filename)

    except FileNotFoundError:
        abort(404)

    except json.JSONDecodeError:
        abort(500)

    lessons = data.get("lessons", [])

    selected_lesson = next(
        (
            item for item in lessons
            if str(item.get("id")) == str(lesson_id)
        ),
        None
    )

    if selected_lesson is None:
        abort(404)

    return render_template(
        "lesson.html",
        lesson=selected_lesson,
        category=category,
        lessons=lessons
    )

# --------------------------------------------------
# CURRICULUM API
# --------------------------------------------------

@learning_bp.route("/api/curriculum")
def curriculum_api():

    try:
        curriculum = load_json("curriculum.json")

        return jsonify(curriculum)

    except (FileNotFoundError, json.JSONDecodeError):
        return jsonify({
            "error": "Curriculum data unavailable."
        }), 500

# --------------------------------------------------
# LESSON API
# --------------------------------------------------

@learning_bp.route("/api/lessons/<category>")
def lessons_api(category):

    allowed_categories = {
        "fundamentals": "fundamentals.json",
        "sentence_formation": "sentence_formation.json",
        "daily_english": "daily_english.json",
        "grammar": "grammar.json",
        "communication": "communication.json",
        "fluency": "fluency.json"
    }

    filename = allowed_categories.get(category)

    if not filename:
        abort(404)

    try:
        data = load_json(filename)

        return jsonify(data)

    except FileNotFoundError:
        abort(404)

    except json.JSONDecodeError:
        return jsonify({
            "error": "Invalid lesson data."
        }), 500