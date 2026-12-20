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
PORTFOLIO_DATA_FILE = os.path.join(os.path.dirname(__file__), 'portfolio_data.json')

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

def load_portfolio_data():
    if not os.path.exists(PORTFOLIO_DATA_FILE):
        return {
            "home": {
                "greeting": "Hi, I'm",
                "name": "Rachakorn Kaewkanya",
                "title": "Electrical Engineering Undergraduate",
                "bio": "Electrical Engineering Undergraduate at KMITL (Expected Graduation: 2028). Passionate about Control Systems, Power Energy, Industrial Automation, and Python Development.",
                "gpa": "GPAX: 3.12 | KMITL",
                "image": ""
            },
            "about": {
                "bio": "Dedicated Electrical Engineering undergraduate at KMITL (Expected Graduation: 2028) with an academic focus on Control Systems and Power Energy...",
                "education_title": "Bachelor of Engineering in Electrical Engineering",
                "education_date": "King Mongkut’s Institute of Technology Ladkrabang (KMITL) | Jul 2024 - Apr 2028",
                "education_desc": "Expected Graduation: 2028\nGPAX: 3.12",
                "certifications_title": "Training & Certifications",
                "certifications_date": "Specialized Training",
                "certifications_desc": "• Advanced and Intelligent Robotics and Automation Systems — STEMPlus (BOI)\n• Delta PLC Programming Training — Delta Electronics"
            },
            "skills": {
                "engineering": "MATLAB, AutoCAD, SolidWorks",
                "automation": "Delta PLC, Mitsubishi PLC, Python (VS Code), GitHub",
                "office": "Microsoft Office, Adobe Photoshop, Adobe Illustrator",
                "languages": "Thai (Native), English (Intermediate)"
            }
        }
    with open(PORTFOLIO_DATA_FILE, 'r', encoding='utf-8') as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return {}

def save_portfolio_data(data):
    with open(PORTFOLIO_DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

@app.route('/')
def index():
    pdata = load_portfolio_data()
    return render_template('index.html', home=pdata.get('home', {}))

@app.route('/about')
def about():
    pdata = load_portfolio_data()
    return render_template('about.html', about=pdata.get('about', {}), skills=pdata.get('skills', {}))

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
    pdata = load_portfolio_data()
    return render_template('admin.html', activities=activities, pdata=pdata)

@app.route('/admin/update_home', methods=['POST'])
def admin_update_home():
    if not session.get('is_admin'):
        return redirect(url_for('admin_login'))
    
    pdata = load_portfolio_data()
    home = pdata.get('home', {})
    
    home['greeting'] = request.form.get('greeting')
    home['name'] = request.form.get('name')
    home['title'] = request.form.get('title')
    home['bio'] = request.form.get('bio')
    home['gpa'] = request.form.get('gpa')
    
    file = request.files.get('image')
    if file and file.filename != '' and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        unique_filename = f"{uuid.uuid4().hex}_{filename}"
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], unique_filename))
        home['image'] = f"uploads/{unique_filename}"
        
    pdata['home'] = home
    save_portfolio_data(pdata)
    flash('Home profile updated successfully!', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/update_about', methods=['POST'])
def admin_update_about():
    if not session.get('is_admin'):
        return redirect(url_for('admin_login'))
    
    pdata = load_portfolio_data()
    about = pdata.get('about', {})
    skills = pdata.get('skills', {})
    
    about['bio'] = request.form.get('bio')
    about['education_title'] = request.form.get('education_title')
    about['education_date'] = request.form.get('education_date')
    about['education_desc'] = request.form.get('education_desc')
    about['certifications_title'] = request.form.get('certifications_title')
    about['certifications_date'] = request.form.get('certifications_date')
    about['certifications_desc'] = request.form.get('certifications_desc')
    
    skills['engineering'] = request.form.get('skill_engineering')
    skills['automation'] = request.form.get('skill_automation')
    skills['office'] = request.form.get('skill_office')
    skills['languages'] = request.form.get('skill_languages')
    
    pdata['about'] = about
    pdata['skills'] = skills
    save_portfolio_data(pdata)
    flash('About & Skills updated successfully!', 'success')
    return redirect(url_for('admin_dashboard'))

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
