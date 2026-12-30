from flask import Flask, render_template, request
from werkzeug.utils import secure_filename
import os

app = Flask(__name__)

UPLOAD_FOLDER = "static/uploads"
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


@app.route("/")
def home():
    return """
    <h1>🩸 Welcome to HemoScan AI</h1>
    <p>AI-Assisted Anemia Screening Support Prototype</p>
    <a href="/upload">Upload Image</a>
    <p>Experimental prototype. Not a medical diagnostic tool.</p>
    """


@app.route("/upload", methods=["GET", "POST"])
def upload():
    if request.method == "POST":

        if "image" not in request.files:
            return "No image selected"

        image = request.files["image"]

        if image.filename == "":
            return "Please select an image"

        extension = image.filename.rsplit(".", 1)[-1].lower()

        if extension not in ALLOWED_EXTENSIONS:
            return "Please upload JPG, JPEG or PNG images only."

        os.makedirs(UPLOAD_FOLDER, exist_ok=True)

        filename = secure_filename(image.filename)
        image.save(os.path.join(UPLOAD_FOLDER, filename))

        return f"""
        <h1>Image uploaded successfully!</h1>
        <p>Your image: {filename}</p>
        <p>This prototype has not performed medical analysis.</p>
        <a href="/">Back to Home</a>
        """

    return render_template("upload.html")


if __name__ == "__main__":
    app.run()
