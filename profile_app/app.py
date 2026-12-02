from flask import Flask, render_template_string, request, flash, redirect, url_for
import sqlite3
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "your-secret-key-here"  # Required for flash messages

UPLOAD_FOLDER = os.path.join("static", "uploads")
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# === Database Setup ===
def init_db():
    conn = sqlite3.connect("profiles.db")
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS profiles (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    display_name TEXT NOT NULL,
                    image_filename TEXT
                )""")
    conn.commit()
    conn.close()

def get_profile(profile_id=1):
    conn = sqlite3.connect("profiles.db")
    c = conn.cursor()
    c.execute("SELECT id, display_name, image_filename FROM profiles WHERE id = ?", (profile_id,))
    profile = c.fetchone()
    conn.close()
    return profile

def save_profile(name, filename=None, profile_id=1):
    conn = sqlite3.connect("profiles.db")
    c = conn.cursor()
    existing = get_profile(profile_id)
    
    if existing:
        if filename:
            c.execute("UPDATE profiles SET display_name = ?, image_filename = ? WHERE id = ?",
                      (name, filename, profile_id))
        else:
            c.execute("UPDATE profiles SET display_name = ? WHERE id = ?",
                      (name, profile_id))
    else:
        c.execute("INSERT INTO profiles (id, display_name, image_filename) VALUES (?, ?, ?)",
                  (profile_id, name, filename))
    conn.commit()
    conn.close()

# === Helper ===
def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

# === Routes ===
@app.route("/", methods=["GET", "POST"])
def index():
    profile = get_profile(1)
    
    if request.method == "POST":
        display_name = request.form.get("display_name", "").strip()
        file = request.files.get("profile_image")
        
        filename = None
        if file and file.filename:
            if allowed_file(file.filename):
                filename = secure_filename(file.filename)
                file.save(os.path.join(UPLOAD_FOLDER, filename))
            else:
                flash("❌ Only .jpg, .jpeg, and .png files are allowed!")
                return redirect(url_for("index"))
        
        if display_name:
            save_profile(display_name, filename)
            flash("✅ Profile updated successfully!")
        else:
            flash("⚠️ Display name cannot be empty!")
        
        return redirect(url_for("index"))
    
    return render_template_string("""
<!DOCTYPE html>
<html>
<head>
    <title>Profile Management</title>
    <style>
        body { font-family: Arial; max-width: 500px; margin: 30px auto; padding: 20px; }
        .avatar { width: 150px; height: 150px; border-radius: 50%; object-fit: cover; background: #eee; }
        .flash { padding: 10px; margin: 10px 0; border-radius: 4px; }
        .success { background: #d4edda; color: #155724; }
        .error { background: #f8d7da; color: #721c24; }
        label { display: block; margin: 15px 0 5px; font-weight: bold; }
        input[type="text"], input[type="file"] { width: 100%; padding: 8px; border: 1px solid #ccc; border-radius: 4px; }
        button { margin-top: 20px; padding: 10px 20px; background: #007bff; color: white; border: none; border-radius: 4px; cursor: pointer; font-size: 16px; }
    </style>
</head> 
<body>
    <h1>Your Profile</h1>
    
    {% with messages = get_flashed_messages() %}
      {% if messages %}
        {% for msg in messages %}
          <div class="flash {{ 'success' if '✅' in msg else 'error' }}">{{ msg }}</div>
        {% endfor %}
      {% endif %}
    {% endwith %}
    
    {% if profile and profile[2] %}
        <img src="{{ url_for('static', filename='uploads/' + profile[2]) }}" class="avatar">
    {% else %}
        <div class="avatar" style="display:flex;align-items:center;justify-content:center;font-size:48px;color:#999;">👤</div>
    {% endif %}
    
    <form method="POST" enctype="multipart/form-data">
        <label>Display Name:</label>
        <input type="text" name="display_name" value="{{ profile[1] if profile else '' }}" required>
        
        <label>Profile Image (.jpg, .png only):</label>
        <input type="file" name="profile_image" accept=".jpg,.jpeg,.png">
        
        <button type="submit">Update Profile</button>
    </form>
</body>
</html>
    """, profile=profile)

@app.route("/all")
def all_profiles():
    conn = sqlite3.connect("profiles.db")
    c = conn.cursor()
    c.execute("SELECT id, display_name, image_filename FROM profiles")
    all_profiles = c.fetchall()
    conn.close()
    
    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <body style="font-family:Arial;max-width:600px;margin:30px auto;padding:20px;">
        <h1>All Profiles</h1>
        {% for p in all_profiles %}
        <div style="margin:20px 0;padding:15px;border:1px solid #ddd;border-radius:8px;">
            <h3>{{ p[1] }}</h3>
            {% if p[2] %}
                <img src="{{ url_for('static', filename='uploads/' + p[2]) }}" style="width:100px;height:100px;border-radius:50%;object-fit:cover;">
            {% else %}
                <div style="font-size:40px;">👤</div>
            {% endif %}
        </div>
        {% endfor %}
        <p><a href="/">← Go Back</a></p>
    </body>
    </html>
    """, all_profiles=all_profiles)

if __name__ == "__main__":
    init_db()
    app.run(debug=True)