import os
import json
import uuid
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "rachakorn-portfolio-secret-key-12345")

UPLOAD_FOLDER = os.path.join('static', 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

DATA_FILE = os.path.join(os.path.dirname(__file__), 'activities.json')

def load_activities():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []

def save_activities(activities):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(activities, f, ensure_ascii=False, indent=4)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/projects')
def projects():
    activities = load_activities()
    return render_template('projects.html', activities=activities)

@app.route('/contact')
def contact():
    return render_template('contact.html')

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        password = request.form.get('password')
        admin_password = os.environ.get('ADMIN_PASSWORD', 'admin123')
        if password == admin_password:
            session['is_admin'] = True
            flash('Logged in successfully!', 'success')
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid password. Try again.', 'error')
    return render_template('admin_login.html')

@app.route('/admin/logout')
def admin_logout():
    session.pop('is_admin', None)
    flash('Logged out successfully.', 'success')
    return redirect(url_for('admin_login'))

@app.route('/admin')
def admin_dashboard():
    if not session.get('is_admin'):
        return redirect(url_for('admin_login'))
    activities = load_activities()
    return render_template('admin.html', activities=activities)

@app.route('/admin/add', methods=['POST'])
def admin_add_activity():
    if not session.get('is_admin'):
        return redirect(url_for('admin_login'))
    
    title = request.form.get('title')
    date = request.form.get('date')
    description = request.form.get('description')
    
    image_filename = ''
    file = request.files.get('image')
    if file and file.filename != '' and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        unique_filename = f"{uuid.uuid4().hex}_{filename}"
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], unique_filename))
        image_filename = f"uploads/{unique_filename}"
        
    activities = load_activities()
    new_activity = {
        "id": uuid.uuid4().hex[:8],
        "title": title,
        "date": date,
        "description": description,
        "image": image_filename
    }
    activities.insert(0, new_activity)
    save_activities(activities)
    flash('Activity added successfully!', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/edit/<activity_id>', methods=['GET', 'POST'])
def admin_edit_activity(activity_id):
    if not session.get('is_admin'):
        return redirect(url_for('admin_login'))
    
    activities = load_activities()
    activity = next((a for a in activities if a['id'] == activity_id), None)
    if not activity:
        flash('Activity not found.', 'error')
        return redirect(url_for('admin_dashboard'))
    
    if request.method == 'POST':
        activity['title'] = request.form.get('title')
        activity['date'] = request.form.get('date')
        activity['description'] = request.form.get('description')
        
        file = request.files.get('image')
        if file and file.filename != '' and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            unique_filename = f"{uuid.uuid4().hex}_{filename}"
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], unique_filename))
            activity['image'] = f"uploads/{unique_filename}"
            
        save_activities(activities)
        flash('Activity updated successfully!', 'success')
        return redirect(url_for('admin_dashboard'))
        
    return render_template('admin_edit.html', activity=activity)

@app.route('/admin/delete/<activity_id>', methods=['POST'])
def admin_delete_activity(activity_id):
    if not session.get('is_admin'):
        return redirect(url_for('admin_login'))
    
    activities = load_activities()
    activities = [a for a in activities if a['id'] != activity_id]
    save_activities(activities)
    flash('Activity deleted successfully!', 'success')
    return redirect(url_for('admin_dashboard'))

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
