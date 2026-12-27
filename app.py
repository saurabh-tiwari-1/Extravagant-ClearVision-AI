
import os
import uuid

from flask import (
    Flask,
    render_template,
    request,
    jsonify,
    send_from_directory
)

from werkzeug.utils import secure_filename
from dotenv import load_dotenv

from vision import analyze_image
from ai_engine import get_ai_recommendation
from image_enhancement import enhance_road_image


# Load environment variables
load_dotenv()

app = Flask(__name__)

# Configuration
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# Validate uploaded image extension
def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


# Homepage
@app.route("/")
def home():
    return render_template("index.html")


# Image analysis API
@app.route("/analyze", methods=["POST"])
def analyze():

    # Check image upload
    if "image" not in request.files:
        return jsonify({
            "success": False,
            "error": "No image uploaded."
        }), 400

    file = request.files["image"]

    if file.filename == "":
        return jsonify({
            "success": False,
            "error": "Please select an image."
        }), 400

    if not allowed_file(file.filename):
        return jsonify({
            "success": False,
            "error": "Unsupported image format."
        }), 400

    # Generate unique filenames
    original_filename = secure_filename(file.filename)
    extension = original_filename.rsplit(".", 1)[1].lower()

    unique_id = uuid.uuid4().hex

    unique_filename = f"{unique_id}.{extension}"
    enhanced_filename = f"enhanced_{unique_id}.jpg"

    filepath = os.path.join(
        UPLOAD_FOLDER,
        unique_filename
    )

    enhanced_path = os.path.join(
        UPLOAD_FOLDER,
        enhanced_filename
    )

    enhancement_url = None
    enhancement_error = None

    try:
        # Save uploaded image
        file.save(filepath)

        # Step 1: Computer Vision Analysis
        analysis = analyze_image(filepath)

        # Step 2: Optional Adaption AI recommendations.
        # Image analysis and enhancement should still work when the external
        # AI service is unavailable or its API key has not been configured.
        try:
            recommendation = get_ai_recommendation(analysis)
        except Exception:
            app.logger.exception("Adaption recommendation generation failed")
            recommendation = (
                "AI recommendations are temporarily unavailable. "
                "The computer-vision analysis and enhanced image are still "
                "available below."
            )

        # Step 3: Fog Enhancement
        try:
            enhance_road_image(filepath, enhanced_path)

            # Confirm output exists and is not empty
            if (
                os.path.exists(enhanced_path)
                and os.path.getsize(enhanced_path) > 0
            ):
                enhancement_url = f"/uploads/{enhanced_filename}"
            else:
                raise RuntimeError(
                    "Enhancement model did not generate an output image."
                )

        except Exception:
            app.logger.exception("Fog enhancement failed")

            enhancement_error = (
                "Fog enhancement could not be completed. "
                "Original image analysis is still available."
            )

        # Step 4: Return results
        return jsonify({
            "success": True,
            "analysis": analysis,
            "recommendation": recommendation,
            "enhanced_image": enhancement_url,
            "enhancement_error": enhancement_error
        })

    except ValueError as error:
        app.logger.warning("Invalid image: %s", error)

        return jsonify({
            "success": False,
            "error": str(error)
        }), 400

    except Exception:
        app.logger.exception("Image analysis failed")

        return jsonify({
            "success": False,
            "error": "Analysis failed. Please try again."
        }), 500

    finally:
        # Delete original temporary upload
        if os.path.exists(filepath):
            os.remove(filepath)


# Serve generated enhanced images
@app.route("/uploads/<filename>")
def uploaded_file(filename):

    return send_from_directory(
        UPLOAD_FOLDER,
        filename
    )


# File size error handler
@app.errorhandler(413)
def file_too_large(error):

    return jsonify({
        "success": False,
        "error": "Image must be smaller than 10 MB."
    }), 413


# Run Flask application
if __name__ == "__main__":

    debug_mode = os.getenv("FLASK_DEBUG", "0") == "1"

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=debug_mode
    )
