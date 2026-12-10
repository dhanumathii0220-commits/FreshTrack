from flask import Flask, render_template_string

app = Flask(__name__)

@app.route("/")
def home():
    return render_template_string("""
    <html>
    <head>
        <title>FreshTrack</title>
        <style>
            body {
                font-family: Arial;
                background: #f1f8f4;
                text-align: center;
                padding: 40px;
            }
            h1 { color: #16834a; }
            .card {
                background: white;
                padding: 25px;
                margin: 15px auto;
                max-width: 450px;
                border-radius: 