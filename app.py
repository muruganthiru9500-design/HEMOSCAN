
from flask import Flask, render_template_string

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>HemoScan AI</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body {
            font-family: Arial, sans-serif;
            background: #edf4fa;
            margin: 0;
            text-align: center;
        }

        header {
            background: #123e63;
            color: white;
            padding: 22px;
        }

        .container {
            background: white;
            max-width: 650px;
            margin: 45px auto;
            padding: 35px;
            border-radius: 15px;
            box-shadow: 0 5px 20px #ccd6df;
        }

        h1 {
            color: #146da5;
        }

        .button {
            display: inline-block;
            background: #146da5;
            color: white;
            padding: 14px 25px;
            border-radius: 8px;
            text-decoration: none;
            margin-top: 15px;
        }

        footer {
            color: #607080;
            margin: 30px;
            font-size: 13px;
        }
    </style>
</head>

<body>

<header>
    <h2>🩸 HemoScan AI</h2>
    <p>Smart Healthcare Screening Support</p>
</header>

<div class="container">

    <h1>Welcome to HemoScan</h1>

    <h3>AI-Assisted Anemia Risk Screening Support</h3>

    <p>
        HemoScan is a smartphone-based research
        prototype designed to explore image quality
        and future anemia screening research.
    </p>

    <a class="button" href="/about">
        Get Started
    </a>

</div>

<footer>
    HemoScan Experimental Prototype.
    Not a medical diagnostic device.
</footer>

</body>
</html>
"""

ABOUT = """
<!DOCTYPE html>
<html>
<head>
    <title>About HemoScan</title>
</head>
<body style="font-family:Arial;text-align:center;background:#edf4fa;padding:50px">

    <h1 style="color:#146da5">HemoScan Features</h1>

    <h3>1. Image Capture</h3>
    <p>Guided eyelid and fingernail image collection.</p>

    <h3>2. Image Quality Analysis</h3>
    <p>Technical brightness and blur checking.</p>

    <h3>3. Experimental AI</h3>
    <p>Future research model development.</p>

    <h3>4. Dashboard</h3>
    <p>Organize prototype screening records.</p>

    <p>
    <b>Note:</b> This application cannot diagnose
    anemia or measure haemoglobin.
    </p>

    <a href="/" style="color:blue">Back to Home</a>

</body>
</html>
"""


@app.route("/")
def home():
    return render_template_string(HTML)


@app.route("/about")
def about():
    return render_template_string(ABOUT)


if __name__ == "__main__":
    app.run(debug=True)
