from flask import Flask, render_template, send_from_directory
from routes.report_routes import report_bp
from routes.auth_routes import auth_bp

app = Flask(__name__)

# Register Blueprints
app.register_blueprint(report_bp)
app.register_blueprint(auth_bp)


# Serve uploaded files
@app.route('/uploads/<path:filename>')
def download_file(filename):
    return send_from_directory('uploads', filename)


# Dashboard page
@app.route("/")
def dashboard():
    return render_template("dashboard.html")


# Upload page
@app.route("/upload")
def upload_page():
    return render_template("upload.html")


# Search page
@app.route("/search-page")
def search_page():
    return render_template("search.html")


if __name__ == "__main__":
    app.run(debug=True)