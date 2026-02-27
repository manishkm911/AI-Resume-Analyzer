import os
from functools import wraps
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session
)
from werkzeug.utils import secure_filename
from config import Config
from services.analyzer_service import ResumeAnalyzerService
from services.database_service import DatabaseService
from services.auth_service import AuthService

# -------------------- APP INITIALIZATION --------------------
app = Flask(__name__, template_folder="templates", static_folder="static")
app.config.from_object(Config)

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Initialize Services
analyzer_service = ResumeAnalyzerService()
database_service = DatabaseService()
auth_service = AuthService()

# Allowed file extensions
ALLOWED_EXTENSIONS = {'pdf'}


# -------------------- HELPER FUNCTIONS --------------------
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def login_required(f):
    """Decorator to protect routes that require login"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login to access this page.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


# -------------------- PUBLIC ROUTES --------------------
@app.route('/')
def index():
    return render_template('index.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')

        # Basic validation
        if not name or not email or not password:
            flash('All fields are required!', 'danger')
            return redirect(url_for('register'))

        if password != confirm_password:
            flash('Passwords do not match!', 'danger')
            return redirect(url_for('register'))

        # Check if user exists
        if auth_service.user_exists(email):
            flash('Email already registered. Please login.', 'warning')
            return redirect(url_for('login'))

        # Create user
        auth_service.register_user(name, email, password)
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        user = auth_service.authenticate_user(email, password)

        if user:
            session['user_id'] = user['id']
            session['user_name'] = user['name']
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password.', 'danger')
            return redirect(url_for('login'))

    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    session.clear()
    flash('Logged out successfully.', 'info')
    return redirect(url_for('index'))


# -------------------- PROTECTED ROUTES --------------------
@app.route('/upload', methods=['GET', 'POST'])
@login_required
def upload():
    if request.method == 'POST':
        if 'resume' not in request.files:
            flash('No file part.', 'danger')
            return redirect(request.url)

        file = request.files['resume']

        if file.filename == '':
            flash('No file selected.', 'warning')
            return redirect(request.url)

        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(file_path)

            try:
                # Perform AI Analysis
                analysis_result = analyzer_service.analyze_resume(file_path)

                # Save analysis linked to logged-in user
                database_service.save_resume_analysis(
                    user_id=session['user_id'],
                    filename=filename,
                    extracted_text=analysis_result.get('cleaned_text', ''),
                    skills=analysis_result.get('skills', []),
                    score=analysis_result.get('score', 0),
                    recommended_roles=analysis_result.get('recommended_roles', [])
                )

                return render_template(
    "result.html",
    score=analysis_result["score"],
    extracted_skills=analysis_result["extracted_skills"],
    matched_skills=analysis_result["matched_skills"],
    missing_skills=analysis_result["missing_skills"],
    recommended_roles=analysis_result["recommended_roles"],  
    improvement_suggestions=analysis_result["improvement_suggestions"]  
)

            except Exception as e:
                flash(f'Error processing resume: {str(e)}', 'danger')
                return redirect(request.url)
        else:
            flash('Only PDF files are allowed!', 'danger')
            return redirect(request.url)

    return render_template('upload.html', user_name=session.get('user_name'))


@app.route('/dashboard')
@login_required
def dashboard():
    try:
        user_id = session['user_id']
        records = database_service.get_user_analyses(user_id)

        scores = [record['score'] for record in records]
        filenames = [record['filename'] for record in records]

        return render_template(
            'dashboard.html',
            records=records,
            scores=scores,
            filenames=filenames,
            user_name=session.get('user_name')
        )

    except Exception as e:
        flash(f'Error loading dashboard: {str(e)}', 'danger')
        return redirect(url_for('index'))


@app.route('/delete/<int:record_id>')
@login_required
def delete_record(record_id):
    try:
        database_service.delete_analysis(record_id, session['user_id'])
        flash('Record deleted successfully!', 'success')
    except Exception as e:
        flash(f'Error deleting record: {str(e)}', 'danger')

    return redirect(url_for('dashboard'))


# -------------------- ERROR HANDLERS --------------------
@app.errorhandler(404)
def not_found(error):
    return render_template('base.html', error="404 - Page Not Found"), 404


@app.errorhandler(500)
def server_error(error):
    return render_template('base.html', error="500 - Internal Server Error"), 500


# -------------------- MAIN ENTRY POINT --------------------
if __name__ == '__main__':
    app.run(debug=True)