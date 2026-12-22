from pathlib import Path
import sqlite3
import secrets
from datetime import date
from flask import Flask, render_template, request, redirect, url_for, flash
from werkzeug.security import generate_password_hash
from werkzeug.utils import secure_filename

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "staff.db"
UPLOAD_DIR = BASE_DIR / "static" / "uploads"
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}

app = Flask(__name__)
app.secret_key = secrets.token_hex(32)  # Change to a long random secret before deployment.
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS staff (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                staff_id TEXT UNIQUE NOT NULL,
                staff_name TEXT NOT NULL,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                gender TEXT NOT NULL,
                education TEXT NOT NULL,
                department TEXT NOT NULL,
                branch_class TEXT NOT NULL,
                contact_no TEXT NOT NULL,
                email TEXT NOT NULL,
                birth_date TEXT NOT NULL,
                blood_group TEXT,
                photo_filename TEXT,
                subject TEXT NOT NULL,
                address TEXT NOT NULL,
                pincode TEXT NOT NULL,
                joining_date TEXT NOT NULL,
                employment_type TEXT NOT NULL,
                staff_status TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        fields = [
            "staff_name", "username", "password", "gender", "education",
            "department", "branch_class", "contact_no", "email", "birth_date",
            "blood_group", "subject", "address", "pincode", "joining_date",
            "employment_type", "staff_status"
        ]
        data = {key: request.form.get(key, "").strip() for key in fields}

        required = [
            "staff_name", "username", "password", "gender", "education",
            "department", "branch_class", "contact_no", "email", "birth_date",
            "subject", "address", "pincode", "joining_date",
            "employment_type", "staff_status"
        ]
        missing = [key for key in required if not data[key]]
        if missing:
            flash("Please complete all required fields.", "error")
            return render_template("register.html", data=data)

        if len(data["password"]) < 8:
            flash("Password must contain at least 8 characters.", "error")
            return render_template("register.html", data=data)

        if not data["contact_no"].isdigit() or len(data["contact_no"]) != 10:
            flash("Enter a valid 10-digit contact number.", "error")
            return render_template("register.html", data=data)

        if not data["pincode"].isdigit() or len(data["pincode"]) != 6:
            flash("Enter a valid 6-digit pincode.", "error")
            return render_template("register.html", data=data)

        photo = request.files.get("photo")
        photo_filename = None
        if photo and photo.filename:
            if not allowed_file(photo.filename):
                flash("Upload a JPG, PNG or WEBP photo only.", "error")
                return render_template("register.html", data=data)
            safe_name = secure_filename(photo.filename)
            photo_filename = f"{secrets.token_hex(8)}_{safe_name}"
            photo.save(UPLOAD_DIR / photo_filename)

        try:
            with get_db() as conn:
                next_no = conn.execute("SELECT COALESCE(MAX(id), 0) + 1 FROM staff").fetchone()[0]
                staff_id = f"SVSS-{next_no:04d}"
                conn.execute("""
                    INSERT INTO staff (
                        staff_id, staff_name, username, password_hash, gender,
                        education, department, branch_class, contact_no, email,
                        birth_date, blood_group, photo_filename, subject, address,
                        pincode, joining_date, employment_type, staff_status
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    staff_id, data["staff_name"], data["username"],
                    generate_password_hash(data["password"]), data["gender"],
                    data["education"], data["department"], data["branch_class"],
                    data["contact_no"], data["email"], data["birth_date"],
                    data["blood_group"], photo_filename, data["subject"],
                    data["address"], data["pincode"], data["joining_date"],
                    data["employment_type"], data["staff_status"]
                ))
            return render_template("success.html", staff_id=staff_id, staff_name=data["staff_name"])
        except sqlite3.IntegrityError:
            flash("This username is already registered. Please choose another username.", "error")
            return render_template("register.html", data=data)

    return render_template("register.html", data={})

@app.errorhandler(413)
def too_large(_error):
    flash("Photo is too large. Maximum upload size is 5 MB.", "error")
    return redirect(url_for("register"))

init_db()

if __name__ == "__main__":
    app.run(debug=True)
