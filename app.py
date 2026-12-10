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
                border-radius: 12px;
            }
        </style>
    </head>
    <body>
        <h1>FreshTrack</h1>
        <p>Smart Perishable Inventory Management</p>
        <div class="card">
            <h2>Welcome!</h2>
            <p>Online Shopping | In-Store Sales | Home Delivery</p>
            <p>Smart Expiry Tracking and Inventory Management</p>
        </div>
    </body>
    </html>
    """)

if __name__ == "__main__":
    app.run(debug=True)