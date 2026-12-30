import csv
from flask import Response
from flask import Flask, render_template, request
from werkzeug.utils import secure_filename
import os
import sqlite3
import cv2
import numpy as np
from datetime import datetime

app = Flask(__name__)

UPLOAD_FOLDER = "static/uploads"
DATABASE = "hemoscan.db"

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}


def get_db():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def create_database():
    connection = get_db()
    connection.execute("""
        CREATE TABLE IF NOT EXISTS records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            participant_code TEXT,
            category TEXT,
            filename TEXT,
            brightness REAL,
            sharpness REAL,
            created_at TEXT
        )
    """)
    connection.commit()
    connection.close()


def analyze_image(image_path):
    image = cv2.imread(image_path)

    if image is None:
        return None

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    brightness = float(np.mean(gray))
    sharpness = float(
        cv2.Laplacian(gray, cv2.CV_64F).var()
    )

    brightness_status = (
        "Too dark" if brightness < 60
        else "Too bright" if brightness > 200
        else "Acceptable"
    )

    sharpness_status = (
        "Possibly blurry" if sharpness < 50
        else "Acceptable"
    )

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
        participant = request.form.get("participant_code", "").strip()
        category = request.form.get("image_category", "")

        if not participant:
            return "Please enter a participant code."

        if category not in {"eyelid", "fingernail"}:
            return "Invalid image category."

        if not image or not image.filename:
            return "Please select an image."

        if "." not in image.filename:
            return "Invalid filename."

        extension = image.filename.rsplit(".", 1)[-1].lower()

        if extension not in ALLOWED_EXTENSIONS:
            return "Upload JPG, JPEG or PNG only."

        os.makedirs(UPLOAD_FOLDER, exist_ok=True)

        filename = secure_filename(image.filename)

        if not filename:
            return "Invalid filename."

        filename = datetime.now().strftime("%Y%m%d%H%M%S%f") + "_" + filename
        image_path = os.path.join(UPLOAD_FOLDER, filename)

        image.save(image_path)

        result = analyze_image(image_path)

        if result is None:
            os.remove(image_path)
            return "Unable to read this image."

        connection = get_db()

        connection.execute("""
            INSERT INTO records
            (participant_code, category, filename,
             brightness, sharpness, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            participant,
            category,
            filename,
            result["brightness"],
            result["sharpness"],
            datetime.now().strftime("%Y-%m-%d %H:%M")
        ))

        connection.commit()
        connection.close()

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
    connection = get_db()
    records = connection.execute(
        "SELECT * FROM records ORDER BY id DESC"
    ).fetchall()
    connection.close()

    return render_template(
        "dashboard.html",
        records=records
    )

@app.route("/export")
def export_records():

    conn = get_db()

    records = conn.execute(
        "SELECT * FROM records ORDER BY id DESC"
    ).fetchall()

    conn.close()

    output = "ID,Participant,Category,Brightness,Sharpness,Date\n"

    for record in records:
        output += (
            f"{record['id']},"
            f"{record['participant_code']},"
            f"{record['category']},"
            f"{record['brightness']},"
            f"{record['sharpness']},"
            f"{record['created_at']}\n"
        )

    return Response(
        output,
        mimetype="text/csv",
        headers={
            "Content-Disposition":
            "attachment; filename=hemoscan_records.csv"
        }
    )
@app.errorhandler(413)
def file_too_large(error):
    return "Maximum image size is 8 MB.", 413


create_database()


if __name__ == "__main__":
    app.run()
@app.route("/ai-research")
def ai_research():
    return render_template("ai_research.html")
@app.route("/image-preprocessing")
def image_preprocessing():
    return render_template("image_preprocessing.html")
@app.route("/process-image/<filename>")
def process_image(filename):
    import cv2
    import os

    path = os.path.join("static", "uploads", filename)

    image = cv2.imread(path)

    if image is None:
        return "Image not found"

    resized = cv2.resize(image, (500, 500))
    denoised = cv2.GaussianBlur(resized, (5, 5), 0)

    lab = cv2.cvtColor(denoised, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)

    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced = cv2.merge((clahe.apply(l), a, b))
    enhanced = cv2.cvtColor(enhanced, cv2.COLOR_LAB2BGR)

    output = os.path.join("static", "uploads", "processed_" + filename)
    cv2.imwrite(output, enhanced)

    return f'<h2>Image preprocessing completed</h2><img src="/{output}" width="500"><p>Research image processing only. No anemia diagnosis.</p><a href="/image-preprocessing">Back</a>'
@app.route("/ai-screening")
def ai_screening():
    return render_template("ai_screening.html")
