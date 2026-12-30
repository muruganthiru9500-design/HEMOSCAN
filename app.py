
from flask import Flask, render_template, request
from werkzeug.utils import secure_filename
import os
import cv2
import numpy as np

app = Flask(__name__)

UPLOAD_FOLDER = "static/uploads"
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024


def analyze_image(image_path):
    image = cv2.imread(image_path)

    if image is None:
        return None

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    brightness = float(np.mean(gray))
    sharpness = float(cv2.Laplacian(
        gray, cv2.CV_64F
    ).var())

    if brightness < 60:
        brightness_status = "Too dark"
    elif brightness > 200:
        brightness_status = "Too bright"
    else:
        brightness_status = "Acceptable"

    if sharpness < 50:
        sharpness_status = "Possibly blurry"
    else:
        sharpness_status = "Acceptable"

    return {
        "brightness": round(brightness, 2),
        "sharpness": round(sharpness, 2),
        "brightness_status": brightness_status,
        "sharpness_status": sharpness_status
    }


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/upload", methods=["GET", "POST"])
def upload():

    if request.method == "POST":

        image = request.files.get("image")

        participant = request.form.get("participant_code", "")
        category = request.form.get("image_category", "")

        if not image or image.filename == "":
            return "Please select an image."

        if "." not in image.filename:
            return "Invalid image filename."

        extension = image.filename.rsplit(".", 1)[-1].lower()

        if extension not in ALLOWED_EXTENSIONS:
            return "Upload JPG, JPEG or PNG only."

        os.makedirs(UPLOAD_FOLDER, exist_ok=True)

        filename = secure_filename(image.filename)

        if not filename:
            return "Invalid filename."

        image_path = os.path.join(UPLOAD_FOLDER, filename)

        image.save(image_path)

        result = analyze_image(image_path)

        if result is None:
            os.remove(image_path)
            return "Unable to read this image. Please upload a valid image."

        return render_template(
            "result.html",
            participant_code=participant,
            image_category=category,
            filename=filename,
            result=result
        )

    return render_template("upload.html")


@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


@app.errorhandler(413)
def file_too_large(error):
    return "Image is too large. Maximum size is 8 MB.", 413


if __name__ == "__main__":
    app.run()
