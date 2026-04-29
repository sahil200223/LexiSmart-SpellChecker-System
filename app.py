import os
import subprocess
import re
import sqlite3
import json
import csv
import io
from datetime import datetime
from flask import Flask, render_template, request, jsonify, redirect, url_for, make_response

app = Flask(__name__)
app.config["SECRET_KEY"] = "lexismart-secret-key"

# ---------------------------------------------------------
# Paths
# ---------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DSA_ENGINE_DIR = os.path.join(BASE_DIR, "dsa_engine")
SPELLCHECKER_EXE = os.path.join(DSA_ENGINE_DIR, "spellchecker.exe")
DATABASE_PATH = os.path.join(BASE_DIR, "lexismart.db")


# ---------------------------------------------------------
# Database Setup
# ---------------------------------------------------------
def get_db_connection():
    """
    Creates a connection with SQLite database.
    Row factory allows accessing columns by name.
    """
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """
    Creates history table if it does not already exist.
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            input_type TEXT NOT NULL,
            input_text TEXT NOT NULL,
            status TEXT NOT NULL,
            message TEXT,
            suggestions TEXT,
            total_words INTEGER DEFAULT 0,
            correct_count INTEGER DEFAULT 0,
            incorrect_count INTEGER DEFAULT 0,
            created_at TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


def save_history(
    input_type,
    input_text,
    status,
    message="",
    suggestions=None,
    total_words=0,
    correct_count=0,
    incorrect_count=0
):
    """
    Saves each user action into SQLite history.
    suggestions are saved as JSON string.
    """
    if suggestions is None:
        suggestions = []

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO history (
            input_type,
            input_text,
            status,
            message,
            suggestions,
            total_words,
            correct_count,
            incorrect_count,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        input_type,
        input_text,
        status,
        message,
        json.dumps(suggestions),
        total_words,
        correct_count,
        incorrect_count,
        datetime.now().strftime("%d-%m-%Y %I:%M %p")
    ))

    conn.commit()
    conn.close()


def get_history_records(limit=100):
    """
    Fetches recent history records.
    """
    conn = get_db_connection()
    records = conn.execute("""
        SELECT * FROM history
        ORDER BY id DESC
        LIMIT ?
    """, (limit,)).fetchall()
    conn.close()

    return records


def get_history_stats():
    """
    Calculates simple stats for history page.
    """
    conn = get_db_connection()

    total_checks = conn.execute("SELECT COUNT(*) FROM history").fetchone()[0]

    correct_records = conn.execute("""
        SELECT COUNT(*) FROM history
        WHERE status = 'correct'
    """).fetchone()[0]

    incorrect_records = conn.execute("""
        SELECT COUNT(*) FROM history
        WHERE status = 'incorrect'
    """).fetchone()[0]

    sentence_records = conn.execute("""
        SELECT COUNT(*) FROM history
        WHERE input_type = 'sentence'
    """).fetchone()[0]

    conn.close()

    return {
        "total_checks": total_checks,
        "correct_records": correct_records,
        "incorrect_records": incorrect_records,
        "sentence_records": sentence_records
    }

def get_dictionary_word_count():
    """
    Gets total dictionary words from the C Trie engine.
    """
    engine_result = run_c_engine("stats")

    if not engine_result["success"]:
        return 0

    output = engine_result["output"]

    if output.startswith("DICTIONARY_WORDS="):
        try:
            return int(output.replace("DICTIONARY_WORDS=", "").strip())
        except ValueError:
            return 0

    return 0


def get_dashboard_data():
    """
    Collects dashboard analytics from SQLite history and C dictionary engine.
    """
    conn = get_db_connection()

    total_activities = conn.execute("""
        SELECT COUNT(*) FROM history
    """).fetchone()[0]

    word_checks = conn.execute("""
        SELECT COUNT(*) FROM history
        WHERE input_type = 'word'
    """).fetchone()[0]

    sentence_checks = conn.execute("""
        SELECT COUNT(*) FROM history
        WHERE input_type = 'sentence'
    """).fetchone()[0]

    autocomplete_searches = conn.execute("""
        SELECT COUNT(*) FROM history
        WHERE input_type = 'autocomplete'
    """).fetchone()[0]

    dictionary_updates = conn.execute("""
        SELECT COUNT(*) FROM history
        WHERE input_type = 'dictionary'
    """).fetchone()[0]

    correct_count = conn.execute("""
        SELECT COUNT(*) FROM history
        WHERE status = 'correct'
    """).fetchone()[0]

    incorrect_count = conn.execute("""
        SELECT COUNT(*) FROM history
        WHERE status = 'incorrect'
    """).fetchone()[0]

    recent_records = conn.execute("""
        SELECT * FROM history
        ORDER BY id DESC
        LIMIT 6
    """).fetchall()

    conn.close()

    dictionary_words = get_dictionary_word_count()

    return {
        "total_activities": total_activities,
        "word_checks": word_checks,
        "sentence_checks": sentence_checks,
        "autocomplete_searches": autocomplete_searches,
        "dictionary_updates": dictionary_updates,
        "correct_count": correct_count,
        "incorrect_count": incorrect_count,
        "dictionary_words": dictionary_words,
        "recent_records": recent_records,
        "status_chart": {
            "labels": ["Correct", "Incorrect"],
            "values": [correct_count, incorrect_count]
        },
        "activity_chart": {
            "labels": ["Word Checks", "Sentences", "Autocomplete", "Dictionary"],
            "values": [word_checks, sentence_checks, autocomplete_searches, dictionary_updates]
        }
    }


# ---------------------------------------------------------
# Helper Function: Run C Trie Engine
# ---------------------------------------------------------
def run_c_engine(mode, value=None):
    """
    Runs the C-based Trie engine using subprocess.
    """

    if not os.path.exists(SPELLCHECKER_EXE):
        return {
            "success": False,
            "output": "",
            "error": "spellchecker.exe not found. Please compile spellchecker.c first."
        }

    try:
        command = [SPELLCHECKER_EXE, mode]

        if value is not None:
            command.append(value)

        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            cwd=DSA_ENGINE_DIR
        )

        output = result.stdout.strip()
        error = result.stderr.strip()

        if result.returncode != 0 and output == "":
            return {
                "success": False,
                "output": output,
                "error": error if error else "C engine execution failed."
            }

        return {
            "success": True,
            "output": output,
            "error": error
        }

    except Exception as e:
        return {
            "success": False,
            "output": "",
            "error": str(e)
        }


# ---------------------------------------------------------
# Page Routes
# ---------------------------------------------------------
@app.route("/")
def home():
    return render_template("index.html")


@app.route("/checker")
def checker():
    return render_template("checker.html")


@app.route("/sentence")
def sentence():
    return render_template("sentence.html")


@app.route("/autocomplete")
def autocomplete():
    return render_template("autocomplete.html")


@app.route("/add-word")
def add_word():
    return render_template("add_word.html")


@app.route("/history")
def history():
    records = get_history_records()
    stats = get_history_stats()
    return render_template("history.html", records=records, stats=stats)


@app.route("/clear-history", methods=["POST"])
def clear_history():
    conn = get_db_connection()
    conn.execute("DELETE FROM history")
    conn.commit()
    conn.close()

    return redirect(url_for("history"))

@app.route("/export-history")
def export_history():
    """
    Exports all SQLite history records as a CSV report.
    This file can be opened in Excel, Google Sheets, or LibreOffice.
    """

    conn = get_db_connection()

    records = conn.execute("""
        SELECT * FROM history
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    output = io.StringIO()
    writer = csv.writer(output)

    # CSV Header
    writer.writerow([
        "ID",
        "Input Type",
        "Input Text",
        "Status",
        "Message",
        "Suggestions",
        "Total Words",
        "Correct Count",
        "Incorrect Count",
        "Date and Time"
    ])

    # CSV Rows
    for record in records:
        writer.writerow([
            record["id"],
            record["input_type"],
            record["input_text"],
            record["status"],
            record["message"],
            record["suggestions"],
            record["total_words"],
            record["correct_count"],
            record["incorrect_count"],
            record["created_at"]
        ])

    csv_data = output.getvalue()
    output.close()

    # UTF-8 BOM helps Excel read the file properly
    response = make_response("\ufeff" + csv_data)

    response.headers["Content-Disposition"] = "attachment; filename=lexismart_history_report.csv"
    response.headers["Content-Type"] = "text/csv; charset=utf-8"

    return response


@app.route("/dashboard")
def dashboard():
    dashboard_data = get_dashboard_data()
    return render_template("dashboard.html", dashboard=dashboard_data)


@app.route("/about")
def about():
    return render_template("about.html")


# ---------------------------------------------------------
# API Route: Check Word
# ---------------------------------------------------------
@app.route("/api/check", methods=["POST"])
def api_check_word():
    data = request.get_json()
    word = data.get("word", "").strip()

    if not word:
        return jsonify({
            "success": False,
            "message": "Please enter a word."
        }), 400

    engine_result = run_c_engine("check", word)

    if not engine_result["success"]:
        return jsonify({
            "success": False,
            "message": engine_result["error"]
        }), 500

    output = engine_result["output"]

    if output == "CORRECT":
        save_history(
            input_type="word",
            input_text=word,
            status="correct",
            message="Correct spelling.",
            suggestions=[]
        )

        return jsonify({
            "success": True,
            "word": word,
            "status": "correct",
            "message": "Correct spelling.",
            "suggestions": []
        })

    suggestions_result = run_c_engine("suggest", word)

    suggestions = []

    if suggestions_result["success"]:
        suggestion_output = suggestions_result["output"]

        if suggestion_output and suggestion_output != "NO_SUGGESTIONS":
            suggestions = [
                item.strip()
                for item in suggestion_output.split(",")
                if item.strip()
            ]

    save_history(
        input_type="word",
        input_text=word,
        status="incorrect",
        message="Incorrect spelling detected.",
        suggestions=suggestions
    )

    return jsonify({
        "success": True,
        "word": word,
        "status": "incorrect",
        "message": "Incorrect spelling detected.",
        "suggestions": suggestions
    })


# ---------------------------------------------------------
# API Route: Sentence Checker
# ---------------------------------------------------------
@app.route("/api/check-sentence", methods=["POST"])
def api_check_sentence():
    data = request.get_json()
    sentence_text = data.get("sentence", "").strip()

    if not sentence_text:
        return jsonify({
            "success": False,
            "message": "Please enter a sentence."
        }), 400

    words = re.findall(r"[A-Za-z]+", sentence_text)

    if not words:
        return jsonify({
            "success": False,
            "message": "No valid words found in the sentence."
        }), 400

    checked_words = []
    correct_count = 0
    incorrect_count = 0
    all_suggestions = []

    for word in words:
        check_result = run_c_engine("check", word)

        if not check_result["success"]:
            return jsonify({
                "success": False,
                "message": check_result["error"]
            }), 500

        output = check_result["output"]

        if output == "CORRECT":
            correct_count += 1

            checked_words.append({
                "word": word,
                "status": "correct",
                "suggestions": []
            })

        else:
            incorrect_count += 1

            suggestions_result = run_c_engine("suggest", word)
            suggestions = []

            if suggestions_result["success"]:
                suggestion_output = suggestions_result["output"]

                if suggestion_output and suggestion_output != "NO_SUGGESTIONS":
                    suggestions = [
                        item.strip()
                        for item in suggestion_output.split(",")
                        if item.strip()
                    ]

            checked_words.append({
                "word": word,
                "status": "incorrect",
                "suggestions": suggestions
            })

            all_suggestions.append({
                "word": word,
                "suggestions": suggestions
            })

    final_status = "correct" if incorrect_count == 0 else "incorrect"

    save_history(
        input_type="sentence",
        input_text=sentence_text,
        status=final_status,
        message="Sentence analyzed successfully.",
        suggestions=all_suggestions,
        total_words=len(words),
        correct_count=correct_count,
        incorrect_count=incorrect_count
    )

    return jsonify({
        "success": True,
        "sentence": sentence_text,
        "total_words": len(words),
        "correct_count": correct_count,
        "incorrect_count": incorrect_count,
        "checked_words": checked_words
    })


# ---------------------------------------------------------
# API Route: Get Suggestions Directly
# ---------------------------------------------------------
@app.route("/api/suggest", methods=["POST"])
def api_suggest_word():
    data = request.get_json()
    word = data.get("word", "").strip()

    if not word:
        return jsonify({
            "success": False,
            "message": "Please enter a word."
        }), 400

    engine_result = run_c_engine("suggest", word)

    if not engine_result["success"]:
        return jsonify({
            "success": False,
            "message": engine_result["error"]
        }), 500

    output = engine_result["output"]

    suggestions = []

    if output and output != "NO_SUGGESTIONS":
        suggestions = [
            item.strip()
            for item in output.split(",")
            if item.strip()
        ]

    return jsonify({
        "success": True,
        "word": word,
        "suggestions": suggestions
    })


# ---------------------------------------------------------
# API Route: Autocomplete
# ---------------------------------------------------------
@app.route("/api/autocomplete", methods=["POST"])
def api_autocomplete():
    data = request.get_json()
    prefix = data.get("prefix", "").strip()

    if not prefix:
        return jsonify({
            "success": False,
            "message": "Please enter a prefix."
        }), 400

    engine_result = run_c_engine("autocomplete", prefix)

    if not engine_result["success"]:
        return jsonify({
            "success": False,
            "message": engine_result["error"]
        }), 500

    output = engine_result["output"]

    words = []

    if output and output != "NO_MATCHES":
        words = [
            item.strip()
            for item in output.split(",")
            if item.strip()
        ]

    save_history(
        input_type="autocomplete",
        input_text=prefix,
        status="searched",
        message="Autocomplete prefix searched.",
        suggestions=words
    )

    return jsonify({
        "success": True,
        "prefix": prefix,
        "words": words
    })


# ---------------------------------------------------------
# API Route: Add Word to Dictionary
# ---------------------------------------------------------
@app.route("/api/add-word", methods=["POST"])
def api_add_word():
    data = request.get_json()
    word = data.get("word", "").strip()

    if not word:
        return jsonify({
            "success": False,
            "message": "Please enter a word."
        }), 400

    if not re.match(r"^[A-Za-z]+$", word):
        return jsonify({
            "success": False,
            "message": "Only alphabetic words are allowed."
        }), 400

    engine_result = run_c_engine("add", word)

    if not engine_result["success"]:
        return jsonify({
            "success": False,
            "message": engine_result["error"]
        }), 500

    output = engine_result["output"]

    if output == "ADDED":
        save_history(
            input_type="dictionary",
            input_text=word,
            status="added",
            message="Word added to dictionary.",
            suggestions=[]
        )

        return jsonify({
            "success": True,
            "status": "added",
            "message": f"'{word}' added successfully to dictionary."
        })

    if output == "EXISTS":
        save_history(
            input_type="dictionary",
            input_text=word,
            status="exists",
            message="Word already exists in dictionary.",
            suggestions=[]
        )

        return jsonify({
            "success": True,
            "status": "exists",
            "message": f"'{word}' already exists in dictionary."
        })

    if output == "INVALID":
        return jsonify({
            "success": False,
            "status": "invalid",
            "message": "Invalid word."
        }), 400

    return jsonify({
        "success": False,
        "message": output
    }), 500


# ---------------------------------------------------------
# API Route: Dictionary Stats
# ---------------------------------------------------------
@app.route("/api/stats")
def api_stats():
    engine_result = run_c_engine("stats")

    if not engine_result["success"]:
        return jsonify({
            "success": False,
            "message": engine_result["error"]
        }), 500

    output = engine_result["output"]

    dictionary_words = 0

    if output.startswith("DICTIONARY_WORDS="):
        dictionary_words = int(output.replace("DICTIONARY_WORDS=", "").strip())

    return jsonify({
        "success": True,
        "dictionary_words": dictionary_words
    })


# ---------------------------------------------------------
# Run Flask App
# ---------------------------------------------------------
if __name__ == "__main__":
    init_db()
    app.run(debug=True)