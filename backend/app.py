from pathlib import Path
import sys

from flask import Flask, jsonify, request
from flask_cors import CORS


# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Make existing src modules accessible
sys.path.insert(0, str(BASE_DIR))

from src.predict import analyze_url, analyze_message
from src.gauge import gauge_html

app = Flask(__name__)
CORS(app)

# Limit incoming requests
app.config["MAX_CONTENT_LENGTH"] = 32 * 1024


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "status": "success",
        "message": "CyberShield backend is running!",
        "url_detection": True,
        "message_detection": True
    }), 200


@app.route("/api/scan-url", methods=["POST"])
def scan_url():
    try:
        data = request.get_json(silent=True) or {}
        url = data.get("url", "")

        if not isinstance(url, str) or not url.strip():
            return jsonify({
                "status": "error",
                "message": "Please provide a valid URL."
            }), 400

        result = analyze_url(url)

        return jsonify({
            "status": "success",
            "result": result
        }), 200

    except ValueError as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 400

    except Exception:
        app.logger.exception("URL scanning failed")
        return jsonify({
            "status": "error",
            "message": "URL scanning failed. Please try again."
        }), 500


@app.route("/api/scan-message", methods=["POST"])
def scan_message():
    try:
        data = request.get_json(silent=True) or {}
        message = data.get("message", "")

        if not isinstance(message, str) or not message.strip():
            return jsonify({
                "status": "error",
                "message": "Please provide a message to scan."
            }), 400

        result = analyze_message(message)

        return jsonify({
            "status": "success",
            "result": result
        }), 200

    except ValueError as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 400

    except Exception:
        app.logger.exception("Message scanning failed")
        return jsonify({
            "status": "error",
            "message": "Message scanning failed. Please try again."
        }), 500


if __name__ == "__main__":
    print("Starting CyberShield Flask Backend...")
    print("API URL: http://127.0.0.1:5000")

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )