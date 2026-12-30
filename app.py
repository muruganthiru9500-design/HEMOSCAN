from flask import Flask, render_template, request
from werkzeug.utils import secure_filename
import os

app = Flask(__name__)

UPLOAD_FOLDER = "static/uploads"
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/upload", methods=["GET", "POST"])
def upload():

    if request.method == "POST":

        image = request.files.get("image")

        participant = request.form.get("participant_code")
        category = request.form.get("image_category")

        if not image or image.filename == "":
            return "Please select an image."

        extension = image.filename.rsplit(".", 1)[-1].lower()

        if extension not in ALLOWED_EXTENSIONS:
            return "Upload JPG, JPEG or PNG only."

        os.makedirs(UPLOAD_FOLDER, exist_ok=True)

        filename = secure_filename(image.filename)

        image.save(
            os.path.join(UPLOAD_FOLDER, filename)
        )

        return render_template(
            "result.html",
            participant_code=participant,
            image_category=category
        )

    return render_template("upload.html")


@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


if __name__ == "__main__":
    app.run(debug=True)
