import os
os.environ['OAUTHLIB_INSECURE_TRANSPORT'] = '1'

from flask import Flask, render_template, request, redirect, url_for, session, jsonify, g, current_app
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
import pymysql
import os
import re
import smtplib
import ssl
import random
from datetime import datetime, timedelta
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from flask_dance.contrib.google import make_google_blueprint, google

app = Flask(__name__)

blueprint = make_google_blueprint(
    client_id="YOUR_CLIENT_ID",
    client_secret="YOUR_CLIENT_SECRET",
    scope=[
        "openid",
        "https://www.googleapis.com/auth/userinfo.email",
        "https://www.googleapis.com/auth/userinfo.profile"
    ],
    redirect_to="google_login"
)

app.register_blueprint(blueprint, url_prefix="/login")

app.secret_key = 'Administrator'

app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'root123'
app.config['MYSQL_DB'] = 'ngo_db'

# Lightweight replacement for flask_mysqldb using PyMySQL (Flask 3 compatible)
def _get_db_connection():
    if 'db_conn' not in g:
        g.db_conn = pymysql.connect(
            host=current_app.config.get('MYSQL_HOST', 'localhost'),
            user=current_app.config.get('MYSQL_USER', ''),
            password=current_app.config.get('MYSQL_PASSWORD', ''),
            database=current_app.config.get('MYSQL_DB', ''),
            charset='utf8mb4',
            cursorclass=pymysql.cursors.Cursor,
            autocommit=False,
        )
    return g.db_conn

class SimpleMySQL:
    def __init__(self, app: Flask):
        self.app = app

    @property
    def connection(self):
        return _get_db_connection()

mysql = SimpleMySQL(app)

@app.teardown_appcontext
def _close_db_conn(exception):
    conn = g.pop('db_conn', None)
    if conn is not None:
        try:
            conn.close()
        except Exception:
            pass

# File uploads
app.config['UPLOAD_FOLDER'] = os.path.join('static', 'uploads')
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# SMTP configuration (set via environment variables for security)
app.config['SMTP_HOST'] = os.getenv('SMTP_HOST', 'smtp.gmail.com')
app.config['SMTP_PORT'] = int(os.getenv('SMTP_PORT', '587'))
app.config['SMTP_USERNAME'] = os.getenv('SMTP_USERNAME', 'jaykumarjoshi37@gmail.com')
app.config['SMTP_PASSWORD'] = os.getenv('SMTP_PASSWORD', 'lsqc pzag hwra noqx')
app.config['SMTP_USE_TLS'] = os.getenv('SMTP_USE_TLS', 'true').lower() in ('1','true','yes')

def _clean_smtp_value(val: str) -> str:
    if not isinstance(val, str):
        return ''
    return val.replace('\u00a0', ' ').replace('\xa0', ' ').strip()

# Normalize SMTP values to avoid non-breaking spaces and trailing spaces
app.config['SMTP_HOST'] = _clean_smtp_value(app.config.get('SMTP_HOST') or '')
app.config['SMTP_USERNAME'] = _clean_smtp_value(app.config.get('SMTP_USERNAME') or '')
app.config['SMTP_PASSWORD'] = _clean_smtp_value(app.config.get('SMTP_PASSWORD') or '')

def send_email_otp(to_email: str, subject: str, body: str):
    if not to_email or not app.config.get('SMTP_HOST') or not app.config.get('SMTP_USERNAME'):
        return False, 'smtp settings missing'
    try:
        from email.header import Header
        msg = MIMEMultipart()
        msg['From'] = app.config['SMTP_USERNAME']
        msg['To'] = to_email
        msg['Subject'] = str(Header(subject or '', 'utf-8'))
        msg.attach(MIMEText(body or '', 'plain', 'utf-8'))

        host = app.config['SMTP_HOST']
        port = int(app.config.get('SMTP_PORT') or 587)
        username = _clean_smtp_value(app.config.get('SMTP_USERNAME') or '')
        password = _clean_smtp_value(app.config.get('SMTP_PASSWORD') or '')
        use_tls = app.config.get('SMTP_USE_TLS', True)

        if port == 465 and use_tls:
            # Implicit SSL
            context = ssl.create_default_context()
            with smtplib.SMTP_SSL(host, port, context=context) as server:
                server.login(username, password)
                server.send_message(msg)
        else:
            # Plain or STARTTLS
            with smtplib.SMTP(host, port) as server:
                server.ehlo()
                if use_tls:
                    context = ssl.create_default_context()
                    server.starttls(context=context)
                    server.ehlo()
                server.login(username, password)
                server.send_message(msg)
        return True, ''
    except Exception as e:
        return False, str(e)

def generate_otp_code(length: int = 6) -> str:
    return ''.join(random.choice('0123456789') for _ in range(length))

def init_db():
    try:
        cur = mysql.connection.cursor()
        # Users table (for safety, create if missing)
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS userregistration (
              id INT AUTO_INCREMENT PRIMARY KEY,
              username VARCHAR(150) NOT NULL,
              email_id VARCHAR(255) NOT NULL UNIQUE,
              mobile_number VARCHAR(30),
              user_add VARCHAR(255),
              user_password VARCHAR(255) NOT NULL,
              created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """
        )

        try:
            cur.execute(
                """
                SELECT COUNT(*) FROM information_schema.COLUMNS
                WHERE TABLE_SCHEMA = DATABASE()
                  AND TABLE_NAME = 'userregistration'
                  AND COLUMN_NAME = 'avatar'
                """
            )
            has_avatar = cur.fetchone()[0] > 0
            if not has_avatar:
                cur.execute("ALTER TABLE userregistration ADD COLUMN avatar VARCHAR(255) NULL")
        except Exception:
            pass
        # NGO registration table (required by multiple logins and FKs)
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS ngoregistration (
              id INT AUTO_INCREMENT PRIMARY KEY,
              ngo_name VARCHAR(200) NOT NULL,
              contact_person VARCHAR(150),
              contact_email VARCHAR(255) NOT NULL UNIQUE,
              contact_phone VARCHAR(50),
              registration_number VARCHAR(100),
              date_of_registration DATE NULL,
              address VARCHAR(255),
              ngo_website VARCHAR(255),
              ngo_certificate VARCHAR(255),
              ngo_logo VARCHAR(255),
              password VARCHAR(255) NOT NULL,
              created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """
        )

        # Categories table
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS categories (
              id INT AUTO_INCREMENT PRIMARY KEY,
              ngo_id INT NOT NULL,
              name VARCHAR(100) NOT NULL,
              description TEXT,
              image VARCHAR(255) NULL,
              active TINYINT(1) DEFAULT 1,
              created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
              FOREIGN KEY (ngo_id) REFERENCES ngoregistration(id) ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """
        )
        # Ensure image/created_at columns exist (backfill for older deployments)
        try:
            cur.execute(
                """
                SELECT COUNT(*) FROM information_schema.COLUMNS
                WHERE TABLE_SCHEMA = DATABASE()
                  AND TABLE_NAME = 'categories'
                  AND COLUMN_NAME = 'image'
                """
            )
            has_image = cur.fetchone()[0] > 0
            if not has_image:
                cur.execute("ALTER TABLE categories ADD COLUMN image VARCHAR(255) NULL")
        except Exception:
            pass
        try:
            cur.execute(
                """
                SELECT COUNT(*) FROM information_schema.COLUMNS
                WHERE TABLE_SCHEMA = DATABASE()
                  AND TABLE_NAME = 'categories'
                  AND COLUMN_NAME = 'created_at'
                """
            )
            has_created = cur.fetchone()[0] > 0
            if not has_created:
                cur.execute("ALTER TABLE categories ADD COLUMN created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP")
        except Exception:
            pass
        # Campaign table
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS campaign (
              id INT AUTO_INCREMENT PRIMARY KEY,
              ngo_id INT NOT NULL,
              category_id INT NULL,
              name VARCHAR(150) NOT NULL,
              description TEXT,
              status VARCHAR(50) DEFAULT 'Pending',
              donors INT DEFAULT 0,
              raised DECIMAL(12,2) DEFAULT 0,
              start_date DATE NULL,
              end_date DATE NULL,
              created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
              FOREIGN KEY (ngo_id) REFERENCES ngoregistration(id) ON DELETE CASCADE,
              FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE SET NULL
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS notifications (
              id INT AUTO_INCREMENT PRIMARY KEY,
              user_id INT NOT NULL,
              ngo_id INT NOT NULL,
              campaign_id INT NOT NULL,
              message VARCHAR(255) NOT NULL,
              is_read TINYINT(1) DEFAULT 0,
              created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
              UNIQUE KEY uniq_user_campaign (user_id, campaign_id),
              FOREIGN KEY (user_id) REFERENCES userregistration(id) ON DELETE CASCADE,
              FOREIGN KEY (ngo_id) REFERENCES ngoregistration(id) ON DELETE CASCADE,
              FOREIGN KEY (campaign_id) REFERENCES campaign(id) ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """
        )
        # Volunteers table
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS volunteers (
              id INT AUTO_INCREMENT PRIMARY KEY,
              ngo_id INT NOT NULL,
              name VARCHAR(120) NOT NULL,
              email VARCHAR(150) NOT NULL,
              phone VARCHAR(30),
              status VARCHAR(30) DEFAULT 'Active',
              joined_on TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
              FOREIGN KEY (ngo_id) REFERENCES ngoregistration(id) ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """
        )
        # Volunteer registration/auth table
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS volunteerregistration (
              id INT AUTO_INCREMENT PRIMARY KEY,
              full_name VARCHAR(150) NOT NULL,
              gender VARCHAR(20),
              age INT,
              address VARCHAR(255),
              city VARCHAR(100),
              state VARCHAR(100),
              email VARCHAR(150) NOT NULL UNIQUE,
              phone VARCHAR(30),
              skills TEXT,
              password VARCHAR(255) NOT NULL,
              created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """
        )
        # Ensure password column exists for existing deployments
        try:
            cur.execute(
                """
                SELECT COUNT(*) FROM information_schema.COLUMNS
                WHERE TABLE_SCHEMA = DATABASE()
                  AND TABLE_NAME = 'volunteerregistration'
                  AND COLUMN_NAME = 'password'
                """
            )
            has_v_pwd = cur.fetchone()[0] > 0
            if not has_v_pwd:
                cur.execute("ALTER TABLE volunteerregistration ADD COLUMN password VARCHAR(255) NULL")
        except Exception:
            pass
        # Ensure avatar column exists for existing deployments
        try:
            cur.execute(
                """
                SELECT COUNT(*) FROM information_schema.COLUMNS
                WHERE TABLE_SCHEMA = DATABASE()
                  AND TABLE_NAME = 'volunteerregistration'
                  AND COLUMN_NAME = 'avatar'
                """
            )
            has_v_avatar = cur.fetchone()[0] > 0
            if not has_v_avatar:
                cur.execute("ALTER TABLE volunteerregistration ADD COLUMN avatar VARCHAR(255) NULL")
        except Exception:
            pass
        # Ensure categories.donation_type exists and try to backfill
        try:
            cur = mysql.connection.cursor()
            cur.execute(
                """
                SELECT COUNT(*) FROM information_schema.COLUMNS
                WHERE TABLE_SCHEMA = DATABASE()
                  AND TABLE_NAME = 'categories'
                  AND COLUMN_NAME = 'donation_type'
                """
            )
            has_cat_dtype = cur.fetchone()[0] > 0
            if not has_cat_dtype:
                cur.execute("ALTER TABLE categories ADD COLUMN donation_type VARCHAR(50) NULL")
                # naive backfill by name keywords
                cur.execute("UPDATE categories SET donation_type='money' WHERE LOWER(name) LIKE '%money%'")
                cur.execute("UPDATE categories SET donation_type='food' WHERE LOWER(name) LIKE '%food%'")
                cur.execute("UPDATE categories SET donation_type='goods' WHERE LOWER(name) LIKE '%good%' OR LOWER(name) LIKE '%item%' OR LOWER(name) LIKE '%material%'")
        except Exception:
            pass
        # Volunteer assignments table (for non-money donations pickup)
        try:
            cur = mysql.connection.cursor()
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS volunteer_assignments (
                  id INT AUTO_INCREMENT PRIMARY KEY,
                  ngo_id INT NOT NULL,
                  donation_id INT NOT NULL,
                  volunteer_id INT NULL,
                  status VARCHAR(30) DEFAULT 'Pending',
                  assigned_at TIMESTAMP NULL,
                  UNIQUE KEY uniq_donation (donation_id),
                  FOREIGN KEY (ngo_id) REFERENCES ngoregistration(id) ON DELETE CASCADE
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
                """
            )
        except Exception:
            pass
        # OTP table for pickup/delivery confirmations
        try:
            cur = mysql.connection.cursor()
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS assignment_otps (
                  id INT AUTO_INCREMENT PRIMARY KEY,
                  assignment_id INT NOT NULL,
                  purpose VARCHAR(20) NOT NULL, -- 'pickup' or 'delivery'
                  recipient_email VARCHAR(255) NOT NULL,
                  otp_code VARCHAR(10) NOT NULL,
                  expires_at DATETIME NOT NULL,
                  verified TINYINT(1) DEFAULT 0,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  INDEX idx_assignment_purpose (assignment_id, purpose),
                  FOREIGN KEY (assignment_id) REFERENCES volunteer_assignments(id) ON DELETE CASCADE
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
                """
            )
        except Exception:
            pass
        mysql.connection.commit()
        cur.close()
    except Exception:
        try:
            cur.close()
        except Exception:
            pass

# Initialize DB once at startup using app context (Flask 3 compatible)
with app.app_context():
    init_db()


# Home route (main page)
@app.route('/')
def home():
    return render_template('index.html')

# User Login Route
@app.route('/userlogin', methods=['GET', 'POST'])
def userlogin():
    if request.method == 'POST':
        email_id = request.form.get('email_id')
        user_password = request.form.get('user_password')

        cur = mysql.connection.cursor()
        cur.execute("""
            SELECT id, username, email_id, user_password, COALESCE(avatar, '')
            FROM userregistration
            WHERE email_id = %s
        """, (email_id,))
        user = cur.fetchone()
        cur.close()

        if user and check_password_hash(user[3], user_password):
            session['user_id'] = user[0]
            session['username'] = user[1]
            session['email_id'] = user[2]
            session['user_avatar'] = user[4] or None
            return redirect(url_for('user_dashboard'))
        else:
            return render_template('userlogin.html', error='Invalid email or password')

    return render_template('userlogin.html')

@app.route("/google_login")
def google_login():
    if not google.authorized:
        return redirect(url_for("google.login"))

    resp = google.get("/oauth2/v2/userinfo")
    if not resp.ok:
        return "Failed to fetch user info"

    info = resp.json()

    email = info.get("email")
    name = info.get("name")
    avatar = info.get("picture")

    cur = mysql.connection.cursor()

    # Check user exists
    cur.execute("SELECT id, username FROM userregistration WHERE email_id=%s", (email,))
    user = cur.fetchone()

    if not user:
        cur.execute(
            "INSERT INTO userregistration (username, email_id, user_password, avatar) VALUES (%s, %s, %s, %s)",
            (name, email, "google_login", avatar)
        )
        mysql.connection.commit()

        cur.execute("SELECT id, username FROM userregistration WHERE email_id=%s", (email,))
        user = cur.fetchone()

    cur.close()

    session['user_id'] = user[0]
    session['username'] = user[1]
    session['email_id'] = email
    session['user_avatar'] = avatar

    return redirect(url_for("user_dashboard"))

# Admin Login Route
@app.route('/adminlogin', methods=['GET', 'POST'])
def adminlogin():
    if request.method == 'POST':
        adminlogin = request.form['username']
        password = request.form['password']
        if adminlogin == 'admin' and password == 'super':
            session['is_admin'] = True
            session['admin_name'] = 'Admin'
            return redirect(url_for('admin_overview'))
        else:
            return render_template('adminlogin.html', error='Invalid username or password')
    return render_template('adminlogin.html')

# Admin Dashboard Route (added to fix missing endpoint used by adminlogin)
@app.route('/admin/dashboard')
def admin_dashboard():
    return redirect(url_for('admin_overview'))

@app.route('/admin/logout')
def admin_logout():
    session.pop('is_admin', None)
    session.pop('admin_name', None)
    return redirect(url_for('adminlogin'))

def _require_admin():
    if not session.get('is_admin'):
        return redirect(url_for('adminlogin'))
    return None

@app.route('/admin/overview')
def admin_overview():
    guard = _require_admin()
    if guard: return guard
    return render_template('admin/overview.html', active_page='overview')

@app.route('/admin/metrics')
def admin_metrics():
    guard = _require_admin()
    if guard:
        return guard

    cur = mysql.connection.cursor()
    try:
        def _count(sql: str, args=None) -> int:
            try:
                cur.execute(sql, args or ())
                return int(cur.fetchone()[0] or 0)
            except Exception:
                return 0

        def _scalar(sql: str, args=None) -> float:
            try:
                cur.execute(sql, args or ())
                return float(cur.fetchone()[0] or 0)
            except Exception:
                return 0.0

        def _has_column(table: str, column: str) -> bool:
            try:
                cur.execute(
                    """
                    SELECT COUNT(*)
                    FROM information_schema.COLUMNS
                    WHERE TABLE_SCHEMA = DATABASE()
                      AND TABLE_NAME = %s
                      AND COLUMN_NAME = %s
                    """,
                    (table, column),
                )
                return int(cur.fetchone()[0] or 0) > 0
            except Exception:
                return False

        total_ngos = _count("SELECT COUNT(*) FROM ngoregistration")
        total_categories = _count("SELECT COUNT(*) FROM categories")
        total_campaigns = _count("SELECT COUNT(*) FROM campaign")
        active_campaigns = _count("SELECT COUNT(*) FROM campaign WHERE status = 'Active'")
        total_volunteers = _count("SELECT COUNT(*) FROM volunteers")
        total_users = _count("SELECT COUNT(*) FROM userregistration")
        total_raised = _scalar("SELECT COALESCE(SUM(COALESCE(raised,0)),0) FROM campaign")

        days = 14
        start_dt = (datetime.utcnow() - timedelta(days=days - 1)).date()
        labels = [(start_dt + timedelta(days=i)).isoformat() for i in range(days)]

        def _series(table: str, dt_col: str):
            if not dt_col:
                return [0 for _ in labels]
            try:
                cur.execute(
                    f"""
                    SELECT DATE({dt_col}) AS d, COUNT(*)
                    FROM {table}
                    WHERE {dt_col} >= %s
                    GROUP BY DATE({dt_col})
                    ORDER BY d ASC
                    """,
                    (start_dt.isoformat(),),
                )
                rows = cur.fetchall()
                m = {str(r[0]): int(r[1] or 0) for r in rows}
                return [m.get(day, 0) for day in labels]
            except Exception:
                return [0 for _ in labels]

        user_dt = 'created_at' if _has_column('userregistration', 'created_at') else ''
        ngo_dt = 'created_at' if _has_column('ngoregistration', 'created_at') else ('date_of_registration' if _has_column('ngoregistration', 'date_of_registration') else '')
        camp_dt = 'created_at' if _has_column('campaign', 'created_at') else ''

        new_users = _series('userregistration', user_dt)
        new_ngos = _series('ngoregistration', ngo_dt)
        new_campaigns = _series('campaign', camp_dt)

        payload = {
            'kpis': {
                'total_ngos': total_ngos,
                'total_categories': total_categories,
                'total_campaigns': total_campaigns,
                'active_campaigns': active_campaigns,
                'total_volunteers': total_volunteers,
                'total_users': total_users,
                'total_raised': total_raised,
            },
            'series': {
                'labels': labels,
                'new_users': new_users,
                'new_ngos': new_ngos,
                'new_campaigns': new_campaigns,
            },
            'server_time': datetime.utcnow().isoformat() + 'Z',
        }
        return jsonify(payload)
    except Exception:
        return jsonify({'kpis': {'total_ngos': 0, 'total_categories': 0, 'total_campaigns': 0, 'active_campaigns': 0, 'total_volunteers': 0, 'total_users': 0, 'total_raised': 0.0}, 'series': {'labels': [], 'new_users': [], 'new_ngos': [], 'new_campaigns': []}, 'server_time': datetime.utcnow().isoformat() + 'Z'})
    finally:
        try:
            cur.close()
        except Exception:
            pass

@app.route('/admin/ngos')
def admin_ngos():
    guard = _require_admin()
    if guard: return guard
    cur = mysql.connection.cursor()
    try:
        cur.execute(
            """
            SELECT id, ngo_name, contact_email, COALESCE(contact_phone,''),
                   COALESCE(date_of_registration,''), COALESCE(ngo_logo,'')
            FROM ngoregistration
            ORDER BY date_of_registration DESC, id DESC
            """
        )
        ngos = cur.fetchall()
        cur.execute("SELECT COUNT(*) FROM ngoregistration")
        total_ngos = cur.fetchone()[0]
    except Exception:
        ngos = []
        total_ngos = 0
    finally:
        cur.close()
    return render_template('admin/ngos.html', active_page='ngos', ngos=ngos, total_ngos=total_ngos)

@app.route('/admin/categories')
def admin_categories():
    guard = _require_admin()
    if guard: return guard
    cur = mysql.connection.cursor()
    try:
        cur.execute(
            """
            SELECT c.id, c.name, COALESCE(c.description,''), COALESCE(c.image,''), c.active, c.created_at,
                   n.ngo_name, COALESCE(c.donation_type,'')
            FROM categories c
            JOIN ngoregistration n ON n.id = c.ngo_id
            ORDER BY c.created_at DESC
            """
        )
        categories = cur.fetchall()
        cur.execute("SELECT COUNT(*) FROM categories")
        total_categories = cur.fetchone()[0]
    except Exception:
        categories = []
        total_categories = 0
    finally:
        cur.close()
    return render_template('admin/categories.html', active_page='categories', categories=categories, total_categories=total_categories)

@app.route('/admin/campaigns')
def admin_campaigns():
    guard = _require_admin()
    if guard: return guard
    cur = mysql.connection.cursor()
    try:
        cur.execute(
            """
            SELECT c.id, c.name, COALESCE(c.description,''), COALESCE(c.status,'Pending'),
                   COALESCE(c.raised,0), COALESCE(c.donors,0), c.created_at,
                   n.ngo_name, COALESCE(n.ngo_logo,'')
            FROM campaign c
            JOIN ngoregistration n ON n.id = c.ngo_id
            ORDER BY c.created_at DESC
            """
        )
        campaigns = cur.fetchall()
        cur.execute("SELECT COUNT(*) FROM campaign")
        total_campaigns = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM campaign WHERE status = 'Active'")
        active_campaigns = cur.fetchone()[0]
    except Exception:
        campaigns = []
        total_campaigns = 0
        active_campaigns = 0
    finally:
        cur.close()
    return render_template('admin/campaigns.html', active_page='campaigns', campaigns=campaigns, total_campaigns=total_campaigns, active_campaigns=active_campaigns)

@app.route('/admin/volunteers')
def admin_volunteers():
    guard = _require_admin()
    if guard: return guard
    cur = mysql.connection.cursor()
    try:
        cur.execute(
            """
            SELECT v.id, v.name, v.email, COALESCE(v.status,'Active'), v.joined_on,
                   n.ngo_name, COALESCE(n.ngo_logo,'')
            FROM volunteers v
            JOIN ngoregistration n ON n.id = v.ngo_id
            ORDER BY v.joined_on DESC
            """
        )
        volunteers = cur.fetchall()
        cur.execute("SELECT COUNT(*) FROM volunteers")
        total_volunteers = cur.fetchone()[0]
    except Exception:
        volunteers = []
        total_volunteers = 0
    finally:
        cur.close()
    return render_template('admin/volunteers.html', active_page='volunteers', volunteers=volunteers, total_volunteers=total_volunteers)

@app.route('/admin/users')
def admin_users():
    guard = _require_admin()
    if guard: return guard
    cur = mysql.connection.cursor()
    try:
        cur.execute(
            """
            SELECT id, username, email_id, created_at, COALESCE(avatar,'')
            FROM userregistration
            ORDER BY created_at DESC
            """
        )
        users = cur.fetchall()
        cur.execute("SELECT COUNT(*) FROM userregistration")
        total_users = cur.fetchone()[0]
    except Exception:
        users = []
        total_users = 0
    finally:
        cur.close()
    return render_template('admin/users.html', active_page='users', users=users, total_users=total_users)

@app.route('/admin/settings', methods=['GET', 'POST'])
def admin_settings():
    guard = _require_admin()
    if guard: return guard
    if request.method == 'POST':
        display_name = request.form.get('display_name')
        avatar_file = request.files.get('avatar')
        if display_name:
            session['admin_name'] = display_name
        if avatar_file and getattr(avatar_file, 'filename', ''):
            try:
                safe_avatar = secure_filename(avatar_file.filename)
                avatar_path = os.path.join(app.config['UPLOAD_FOLDER'], safe_avatar)
                avatar_file.save(avatar_path)
                session['admin_avatar'] = safe_avatar
            except Exception:
                pass
    return render_template('admin/settings.html', active_page='settings')

# Volunteer Login Route
@app.route('/volunteerlogin', methods=['GET', 'POST'])
def volunteerlogin():
    if request.method == 'POST':
        email = request.form.get('contact_email')
        password = request.form.get('password')

        cur = mysql.connection.cursor()
        cur.execute(
            """
            SELECT id, full_name, email, password, COALESCE(avatar, '')
            FROM volunteerregistration
            WHERE email = %s
            """,
            (email,)
        )
        row = cur.fetchone()
        cur.close()

        if row and check_password_hash(row[3], password):
            session['volunteer_id'] = row[0]
            session['volunteer_name'] = row[1]
            session['volunteer_email'] = row[2]
            session['volunteer_avatar'] = row[4] or None
            return redirect(url_for('volunteer_dashboard'))
        else:
            return render_template('volunteerlogin.html', error='Invalid email or password')

    return render_template('volunteerlogin.html')

"""NGO Login Route: verifies against ngoregistration using check_password_hash"""

@app.route("/ngologin", methods=["GET", "POST"])
def ngologin():
    if request.method == "POST":
        email = request.form.get("contact_email")
        password = request.form.get("password")

        cur = mysql.connection.cursor()
        cur.execute(
            """
            SELECT id, ngo_name, contact_email, password, ngo_logo, contact_phone
            FROM ngoregistration
            WHERE contact_email = %s
            """,
            (email,),
        )
        row = cur.fetchone()
        cur.close()

        if row and check_password_hash(row[3], password):
            session["ngo_id"] = row[0]
            session["ngo_name"] = row[1]
            session["ngo_email"] = row[2]
            session["ngo_logo"] = row[4]
            session["ngo_phone"] = row[5]
            return redirect(url_for("ngo_dashboard"))
        else:
            return render_template("ngologin.html", error="Invalid email or password")

    return render_template("ngologin.html")
    
@app.route("/ngo/dashboard")
def ngo_dashboard():
    # Check if NGO is logged in
    if "ngo_id" not in session:
        return redirect(url_for("ngologin"))

    ngo_id = session["ngo_id"]

    # Fetch only this NGO’s data from the database
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM ngoregistration WHERE id = %s", (ngo_id,))
    ngo = cur.fetchone()
    # Fetch volunteers for dashboard table
    cur2 = mysql.connection.cursor()
    cur2.execute("SELECT id, name, email, joined_on, status FROM volunteers WHERE ngo_id = %s ORDER BY joined_on DESC", (ngo_id,))
    volunteers = cur2.fetchall()
    cur.close()
    cur2.close()

    if not ngo:
        return "NGO not found", 404

    return render_template(
        "ngo/overview.html",
        ngo_name=session.get("ngo_name"),
        ngo_email=session.get("ngo_email"),
        ngo_phone=session.get("ngo_phone"),
        ngo_logo=session.get("ngo_logo"),
        volunteers=volunteers,
        active_page="overview",
    )


@app.route('/ngo/metrics')
def ngo_metrics():
    if 'ngo_id' not in session:
        return jsonify({'ok': False, 'error': 'unauthorized'}), 401

    ngo_id = session.get('ngo_id')
    cur = mysql.connection.cursor()
    try:
        def _count(sql: str, args=None) -> int:
            try:
                cur.execute(sql, args or ())
                return int(cur.fetchone()[0] or 0)
            except Exception:
                return 0

        def _scalar(sql: str, args=None) -> float:
            try:
                cur.execute(sql, args or ())
                return float(cur.fetchone()[0] or 0)
            except Exception:
                return 0.0

        def _has_table(table: str) -> bool:
            try:
                cur.execute(
                    """
                    SELECT COUNT(*)
                    FROM information_schema.TABLES
                    WHERE TABLE_SCHEMA = DATABASE()
                      AND TABLE_NAME = %s
                    """,
                    (table,),
                )
                return int(cur.fetchone()[0] or 0) > 0
            except Exception:
                return False

        has_don = _has_table('user_donations')

        volunteers_total = _count("SELECT COUNT(*) FROM volunteers WHERE ngo_id=%s", (ngo_id,))
        campaigns_total = _count("SELECT COUNT(*) FROM campaign WHERE ngo_id=%s", (ngo_id,))
        campaigns_active = _count("SELECT COUNT(*) FROM campaign WHERE ngo_id=%s AND status='Active'", (ngo_id,))
        total_raised = _scalar("SELECT COALESCE(SUM(COALESCE(raised,0)),0) FROM campaign WHERE ngo_id=%s", (ngo_id,))

        donations_total = _count("SELECT COUNT(*) FROM user_donations WHERE ngo_id=%s", (ngo_id,)) if has_don else 0
        donations_completed = _count("SELECT COUNT(*) FROM user_donations WHERE ngo_id=%s AND status='Completed'", (ngo_id,)) if has_don else 0

        days = 14
        start_dt = (datetime.utcnow() - timedelta(days=days - 1)).date()
        labels = [(start_dt + timedelta(days=i)).isoformat() for i in range(days)]

        def _series(sql: str, args=None):
            try:
                cur.execute(sql, args or ())
                rows = cur.fetchall()
                m = {str(r[0]): float(r[1] or 0) for r in rows}
                return [m.get(day, 0) for day in labels]
            except Exception:
                return [0 for _ in labels]

        donations_per_day = (
            _series(
                """
                SELECT DATE(created_at) AS d, COUNT(*)
                FROM user_donations
                WHERE ngo_id=%s AND created_at >= %s
                GROUP BY DATE(created_at)
                ORDER BY d ASC
                """,
                (ngo_id, start_dt.isoformat()),
            ) if has_don else [0 for _ in labels]
        )

        amount_per_day = (
            _series(
                """
                SELECT DATE(created_at) AS d, COALESCE(SUM(COALESCE(amount,0)),0)
                FROM user_donations
                WHERE ngo_id=%s AND created_at >= %s
                GROUP BY DATE(created_at)
                ORDER BY d ASC
                """,
                (ngo_id, start_dt.isoformat()),
            ) if has_don else [0 for _ in labels]
        )

        payload = {
            'ok': True,
            'kpis': {
                'volunteers_total': volunteers_total,
                'campaigns_total': campaigns_total,
                'campaigns_active': campaigns_active,
                'donations_total': donations_total,
                'donations_completed': donations_completed,
                'total_raised': total_raised,
            },
            'series': {
                'labels': labels,
                'donations_per_day': donations_per_day,
                'amount_per_day': amount_per_day,
            },
            'server_time': datetime.utcnow().isoformat() + 'Z',
        }
        return jsonify(payload)
    finally:
        try:
            cur.close()
        except Exception:
            pass


# User Registration Route
@app.route('/userregistration', methods=['GET', 'POST'])
def userregistration():
    if request.method == 'POST':
        username = request.form.get('username')
        email_id = request.form.get('email_id')
        mobile_number = request.form.get('mobile_number')
        user_add = request.form.get('user_add')
        user_password = request.form.get('user_password')
        confirm_password = request.form.get('confirm_password')

        # Check that passwords match
        if user_password != confirm_password:
            return "Passwords do not match. Please try again."

        # Generate hashed password
        hashed_password = generate_password_hash(user_password)

        # Insert into database (store only hashed password)
        try:
            cur = mysql.connection.cursor()
            cur.execute("""
                INSERT INTO userregistration
                (username, email_id, mobile_number, user_add, user_password)
                VALUES (%s, %s, %s, %s, %s)
            """, (username, email_id, mobile_number, user_add, hashed_password))
            mysql.connection.commit()
            cur.close()
        except Exception as e:
            try:
                cur.close()
            except Exception:
                pass
            return f"Registration failed: {str(e)}"

        return redirect(url_for('userlogin'))

    return render_template('userregistration.html')


@app.route("/ngoregistration", methods=["GET", "POST"])
def ngoregistration():
    if request.method == "POST":
        ngo_name = request.form.get('ngo_name')
        contact_person = request.form.get('contact_person')
        contact_email = request.form.get('contact_email')
        contact_phone = request.form.get('contact_phone')
        registration_number = request.form.get('registration_number')
        date_of_registration = request.form.get('date_of_registration')
        address = request.form.get('address')
        ngo_website = request.form.get('ngo_website')
        ngo_certificate = request.files.get('ngo_certificate')
        ngo_logo = request.files.get('ngo_logo')
        password_plain = request.form.get('password')

        hashed_password = generate_password_hash(password_plain)

        cert_filename = ngo_certificate.filename if (ngo_certificate and getattr(ngo_certificate, 'filename', '')) else None
        logo_filename = ngo_logo.filename if (ngo_logo and getattr(ngo_logo, 'filename', '')) else None

        # Save uploaded files (if any)
        if ngo_certificate and cert_filename:
            safe_cert = secure_filename(cert_filename)
            cert_path = os.path.join(app.config['UPLOAD_FOLDER'], safe_cert)
            ngo_certificate.save(cert_path)
            cert_filename = safe_cert
        if ngo_logo and logo_filename:
            safe_logo = secure_filename(logo_filename)
            logo_path = os.path.join(app.config['UPLOAD_FOLDER'], safe_logo)
            ngo_logo.save(logo_path)
            logo_filename = safe_logo

        try:
            cur = mysql.connection.cursor()
            cur.execute(
                """
                INSERT INTO ngoregistration
                (ngo_name, contact_person, contact_email, contact_phone, registration_number, date_of_registration, address, ngo_website, ngo_certificate, ngo_logo, password)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                """,
                (
                    ngo_name,
                    contact_person,
                    contact_email,
                    contact_phone,
                    registration_number,
                    date_of_registration,
                    address,
                    ngo_website,
                    cert_filename,
                    logo_filename,
                    hashed_password,
                ),
            )
            mysql.connection.commit()
            cur.close()
        except Exception as e:
            try:
                cur.close()
            except Exception:
                pass
            return f"NGO registration failed: {str(e)}"

        return redirect(url_for('ngologin'))

    return render_template('ngoregistration.html')

@app.route('/volunteerregistration', methods = ['GET', 'POST'])
def volunteerregistration():
    if request.method == 'POST':
        full_name = request.form.get('full_name')
        gender = request.form.get('gender')
        age = request.form.get('age')
        address = request.form.get('address')
        city = request.form.get('city')
        state = request.form.get('state')
        email = request.form.get('email')
        phone = request.form.get('phone')
        skills = request.form.get('skills')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')

        if not password or password != confirm_password:
            return render_template('volunteerregistration.html', error='Passwords do not match')

        hashed_password = generate_password_hash(password)

        try:
            cur = mysql.connection.cursor()
            cur.execute(
                """
                INSERT INTO volunteerregistration
                (full_name, gender, age, address, city, state, email, phone, skills, password)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                """,
                (
                    full_name,
                    gender,
                    age,
                    address,
                    city,
                    state,
                    email,
                    phone,
                    skills,
                    hashed_password,
                ),
            )
            mysql.connection.commit()
            cur.close()
        except Exception as e:
            try:
                cur.close()
            except Exception:
                pass
            return f"Volunteer registration failed: {str(e)}"

        return redirect(url_for('volunteerlogin'))

@app.route('/api/active_campaigns')
def api_active_campaigns():
    cur = mysql.connection.cursor()
    try:
        cur.execute(
            """
            SELECT c.id, c.name, c.description, c.donors, c.raised, c.start_date, c.end_date, c.ngo_id,
                   n.ngo_name, n.ngo_logo
            FROM campaign c
            JOIN ngoregistration n ON n.id = c.ngo_id
            WHERE c.status = 'Active'
            ORDER BY c.created_at DESC
            """
        )
        rows = cur.fetchall()
    except Exception:
        rows = []
    finally:
        cur.close()

    data = [
        {
            'id': r[0],
            'name': r[1],
            'description': r[2],
            'donors': int(r[3] or 0),
            'raised': float(r[4] or 0),
            'start_date': str(r[5] or ''),
            'end_date': str(r[6] or ''),
            'ngo_id': r[7],
            'ngo_name': r[8],
            'ngo_logo': r[9] or ''
        } for r in rows
    ]
    return jsonify({'campaigns': data})

@app.route('/api/my_donations')
def api_my_donations():
    if 'user_id' not in session:
        return jsonify({'donations': []})
    cur = mysql.connection.cursor()
    try:
        cur.execute(
            """
            SELECT d.id, d.donation_type, d.amount, d.items, d.status, d.created_at,
                   COALESCE(d.donation_image,''),
                   c.name AS category_name, COALESCE(c.image,''),
                   n.ngo_name, COALESCE(n.ngo_logo,'')
            FROM user_donations d
            JOIN categories c ON c.id = d.category_id
            JOIN ngoregistration n ON n.id = d.ngo_id
            WHERE d.user_id = %s
            ORDER BY d.created_at DESC
            """,
            (session.get('user_id'),)
        )
        rows = cur.fetchall()
    except Exception:
        rows = []
    finally:
        cur.close()

    data = [
        {
            'id': r[0],
            'donation_type': r[1],
            'amount': float(r[2] or 0),
            'items': r[3] or '',
            'status': r[4] or 'Pending',
            'created_at': str(r[5] or ''),
            'donation_image': r[6] or '',
            'category_name': r[7] or '',
            'category_image': r[8] or '',
            'ngo_name': r[9] or '',
            'ngo_logo': r[10] or ''
        } for r in rows
    ]
    return jsonify({'donations': data})

@app.route('/api/active_categories')
def api_active_categories():
    cur = mysql.connection.cursor()
    try:
        cur.execute(
            """
            SELECT c.id, c.name, c.description, c.image, c.ngo_id, n.ngo_name, n.ngo_logo, COALESCE(c.donation_type,'')
            FROM categories c
            JOIN ngoregistration n ON n.id = c.ngo_id
            WHERE c.active = 1
            ORDER BY c.created_at DESC
            """
        )
        rows = cur.fetchall()
    except Exception:
        rows = []
    finally:
        cur.close()

    data = [
        {
            'id': r[0],
            'name': r[1],
            'description': r[2] or '',
            'image': r[3] or '',
            'ngo_id': r[4],
            'ngo_name': r[5],
            'ngo_logo': r[6] or '',
            'donation_type': r[7] or ''
        } for r in rows
    ]
    return jsonify({'categories': data})

@app.route('/user/dashboard')
def user_dashboard():
    if 'user_id' not in session:
        return redirect(url_for('userlogin'))
    # Fetch active campaigns to show to users
    cur = mysql.connection.cursor()
    try:
        cur.execute(
            """
            SELECT c.id, c.name, c.description, c.donors, c.raised, c.start_date, c.end_date, c.ngo_id,
                   n.ngo_name, n.ngo_logo
            FROM campaign c
            JOIN ngoregistration n ON n.id = c.ngo_id
            WHERE c.status = 'Active'
            ORDER BY c.created_at DESC
            """
        )
        active_campaigns = cur.fetchall()
    except Exception:
        active_campaigns = []
    finally:
        cur.close()

    notif_cur = mysql.connection.cursor()
    try:
        notif_cur.execute(
            """
            SELECT nf.id, nf.message, nf.created_at, nf.ngo_id, nr.ngo_name
            FROM notifications nf
            JOIN ngoregistration nr ON nr.id = nf.ngo_id
            WHERE nf.user_id = %s AND nf.is_read = 0
            ORDER BY nf.created_at DESC
            LIMIT 5
            """,
            (session.get('user_id'),)
        )
        unread_notifications = notif_cur.fetchall()
    except Exception:
        unread_notifications = []
    finally:
        notif_cur.close()

    return render_template('user/user_dashboard.html', user={
        'username': session.get('username'),
        'email': session.get('email_id'),
        'avatar': session.get('user_avatar')
    }, active_page='overview', campaigns=active_campaigns, unread_notifications=unread_notifications)


@app.route('/user/notifications/<int:notification_id>/dismiss', methods=['POST'])
def dismiss_notification(notification_id):
    if 'user_id' not in session:
        return jsonify({'ok': False, 'error': 'unauthorized'}), 401
    user_id = session.get('user_id')

    cur = mysql.connection.cursor()
    try:
        cur.execute(
            """
            UPDATE notifications
            SET is_read = 1
            WHERE id = %s AND user_id = %s
            """,
            (notification_id, user_id)
        )
        mysql.connection.commit()
    except Exception:
        try:
            mysql.connection.rollback()
        except Exception:
            pass
        return jsonify({'ok': False}), 500
    finally:
        cur.close()

    return jsonify({'ok': True})

@app.route('/user/metrics')
def user_metrics():
    if 'user_id' not in session:
        return jsonify({'ok': False, 'error': 'unauthorized'}), 401

    user_id = session.get('user_id')
    cur = mysql.connection.cursor()
    try:
        def _count(sql: str, args=None) -> int:
            try:
                cur.execute(sql, args or ())
                return int(cur.fetchone()[0] or 0)
            except Exception:
                return 0

        def _scalar(sql: str, args=None) -> float:
            try:
                cur.execute(sql, args or ())
                return float(cur.fetchone()[0] or 0)
            except Exception:
                return 0.0

        def _has_table(table: str) -> bool:
            try:
                cur.execute(
                    """
                    SELECT COUNT(*)
                    FROM information_schema.TABLES
                    WHERE TABLE_SCHEMA = DATABASE()
                      AND TABLE_NAME = %s
                    """,
                    (table,),
                )
                return int(cur.fetchone()[0] or 0) > 0
            except Exception:
                return False

        has_don = _has_table('user_donations')

        total_donations = _count("SELECT COUNT(*) FROM user_donations WHERE user_id=%s", (user_id,)) if has_don else 0
        completed_donations = _count("SELECT COUNT(*) FROM user_donations WHERE user_id=%s AND status='Completed'", (user_id,)) if has_don else 0
        pending_donations = _count("SELECT COUNT(*) FROM user_donations WHERE user_id=%s AND status<>'Completed'", (user_id,)) if has_don else 0
        total_amount = _scalar("SELECT COALESCE(SUM(COALESCE(amount,0)),0) FROM user_donations WHERE user_id=%s", (user_id,)) if has_don else 0.0

        days = 14
        start_dt = (datetime.utcnow() - timedelta(days=days - 1)).date()
        labels = [(start_dt + timedelta(days=i)).isoformat() for i in range(days)]

        def _series(sql: str, args=None):
            try:
                cur.execute(sql, args or ())
                rows = cur.fetchall()
                m = {str(r[0]): float(r[1] or 0) for r in rows}
                return [m.get(day, 0) for day in labels]
            except Exception:
                return [0 for _ in labels]

        donations_per_day = (
            _series(
                """
                SELECT DATE(created_at) AS d, COUNT(*)
                FROM user_donations
                WHERE user_id=%s AND created_at >= %s
                GROUP BY DATE(created_at)
                ORDER BY d ASC
                """,
                (user_id, start_dt.isoformat()),
            ) if has_don else [0 for _ in labels]
        )

        amount_per_day = (
            _series(
                """
                SELECT DATE(created_at) AS d, COALESCE(SUM(COALESCE(amount,0)),0)
                FROM user_donations
                WHERE user_id=%s AND created_at >= %s
                GROUP BY DATE(created_at)
                ORDER BY d ASC
                """,
                (user_id, start_dt.isoformat()),
            ) if has_don else [0 for _ in labels]
        )

        payload = {
            'ok': True,
            'kpis': {
                'total_donations': total_donations,
                'completed_donations': completed_donations,
                'pending_donations': pending_donations,
                'total_amount': total_amount,
            },
            'series': {
                'labels': labels,
                'donations_per_day': donations_per_day,
                'amount_per_day': amount_per_day,
            },
            'server_time': datetime.utcnow().isoformat() + 'Z',
        }
        return jsonify(payload)
    finally:
        try:
            cur.close()
        except Exception:
            pass

@app.route('/volunteer/dashboard')
def volunteer_dashboard():
    if 'volunteer_id' not in session:
        return redirect(url_for('volunteerlogin'))
    # Render volunteer overview page (separate page, extends base)
    return render_template(
        'volunteer/overview.html',
        volunteer={
            'full_name': session.get('volunteer_name'),
            'email': session.get('volunteer_email'),
            'avatar': session.get('volunteer_avatar')
        },
        active_page='overview'
    )

@app.route('/volunteer/tasks')
def volunteer_tasks():
    if 'volunteer_id' not in session:
        return redirect(url_for('volunteerlogin'))
    return render_template(
        'volunteer/tasks.html',
        volunteer={
            'full_name': session.get('volunteer_name'),
            'email': session.get('volunteer_email'),
            'avatar': session.get('volunteer_avatar')
        },
        active_page='tasks'
    )

@app.route('/api/volunteer_assignments')
def api_volunteer_assignments():
    if 'volunteer_id' not in session:
        return jsonify({'assignments': []})
    vol_email = session.get('volunteer_email')
    cur = mysql.connection.cursor()
    try:
        cur.execute(
            """
            SELECT va.id as assignment_id,
                   d.id as donation_id,
                   COALESCE(u.username,'') as donor,
                   COALESCE(c.name,'') as category,
                   COALESCE(d.items,'') as items,
                   COALESCE(d.donation_type,'') as donation_type,
                   COALESCE(n.ngo_name,'') as ngo_name,
                   va.status,
                   COALESCE(d.created_at, NOW()) as created_at,
                   u.email_id,         -- Added from userregistration
                   u.mobile_number,    -- Added from userregistration
                   u.user_add,         -- Added from userregistration
                   u.created_at        -- Added from userregistration (user since)
            FROM volunteer_assignments va
            JOIN user_donations d ON d.id = va.donation_id
            LEFT JOIN categories c ON c.id = d.category_id
            LEFT JOIN userregistration u ON u.id = d.user_id
            LEFT JOIN ngoregistration n ON n.id = d.ngo_id
            JOIN volunteers v ON v.id = va.volunteer_id
            WHERE v.email = %s
            ORDER BY d.created_at DESC
            """,
            (vol_email,)
        )
        rows = cur.fetchall()
    except Exception as e:
        print(f"Error: {e}")
        rows = []
    finally:
        cur.close()

    data = [
        {
            'assignment_id': r[0],
            'donation_id': r[1],
            'donor': r[2],
            'category': r[3],
            'items': r[4],
            'donation_type': r[5],
            'ngo_name': r[6],
            'status': r[7],
            'created_at': str(r[8] or ''),
            'email_id': r[9],        # Map new fields here
            'mobile_number': r[10],
            'user_add': r[11],
            'user_since': str(r[12] or '')
        } for r in rows
    ]
    return jsonify({'assignments': data})

@app.route('/volunteer/assignment_status', methods=['POST'])
def volunteer_assignment_status():
    if 'volunteer_id' not in session:
        return jsonify({'ok': False, 'error': 'unauthorized'}), 401
    vol_email = session.get('volunteer_email')
    payload = request.get_json(silent=True) or {}
    assignment_id = payload.get('assignment_id')
    new_status = payload.get('status')  # 'In-Progress' or 'Completed'
    if not assignment_id or new_status not in ('In-Progress', 'Completed'):
        return jsonify({'ok': False, 'error': 'invalid input'}), 400
    try:
        cur = mysql.connection.cursor()
        # Ensure the assignment belongs to this volunteer
        cur.execute(
            """
            SELECT va.donation_id
            FROM volunteer_assignments va
            JOIN volunteers v ON v.id = va.volunteer_id
            WHERE va.id=%s AND v.email=%s
            """,
            (assignment_id, vol_email)
        )
        row = cur.fetchone()
        if not row:
            cur.close()
            return jsonify({'ok': False, 'error': 'not found'}), 404
        donation_id = row[0]
        cur.execute("UPDATE volunteer_assignments SET status=%s WHERE id=%s", (new_status, assignment_id))
        if new_status == 'Completed':
            try:
                cur.execute("UPDATE user_donations SET status='Completed' WHERE id=%s", (donation_id,))
            except Exception:
                pass
        mysql.connection.commit()
        cur.close()
        return jsonify({'ok': True})
    except Exception as e:
        try: cur.close()
        except Exception: pass
        return jsonify({'ok': False, 'error': str(e)}), 500

# Send OTP to donor email to confirm pickup start
@app.route('/volunteer/start_pickup_otp', methods=['POST'])
def volunteer_start_pickup_otp():
    if 'volunteer_id' not in session:
        return jsonify({'ok': False, 'error': 'unauthorized'}), 401
    payload = request.get_json(silent=True) or {}
    assignment_id = payload.get('assignment_id')
    if not assignment_id:
        return jsonify({'ok': False, 'error': 'invalid input'}), 400
    cur = mysql.connection.cursor()
    try:
        # ensure assignment belongs to the logged-in volunteer and get NGO name for context
        vol_email = session.get('volunteer_email')
        cur.execute(
            """
            SELECT COALESCE(n.ngo_name,'')
            FROM volunteer_assignments va
            JOIN user_donations d ON d.id = va.donation_id
            JOIN ngoregistration n ON n.id = d.ngo_id
            JOIN volunteers v ON v.id = va.volunteer_id
            WHERE va.id=%s AND v.email=%s
            """,
            (assignment_id, vol_email)
        )
        row = cur.fetchone()
        if not row:
            cur.close()
            return jsonify({'ok': False, 'error': 'assignment not found'}), 404
        ngo_name = row[0] or 'NGO'
        otp = generate_otp_code()
        expires = datetime.utcnow() + timedelta(minutes=10)
        # upsert: invalidate previous pending pickup otps
        try:
            cur.execute("UPDATE assignment_otps SET verified=0 WHERE assignment_id=%s AND purpose='pickup' AND verified=0", (assignment_id,))
        except Exception:
            pass
        cur.execute(
            """
            INSERT INTO assignment_otps(assignment_id, purpose, recipient_email, otp_code, expires_at)
            VALUES (%s,'pickup',%s,%s,%s)
            """,
            (assignment_id, vol_email, otp, expires)
        )
        mysql.connection.commit()
        cur.close()
        if not app.config.get('SMTP_HOST') or not app.config.get('SMTP_USERNAME'):
            return jsonify({'ok': False, 'error': 'email not configured'}), 500
        sent, err = send_email_otp(
            vol_email,
            f'[{ngo_name}] Pickup Confirmation OTP',
            f'Hello,\n\nYour OTP to confirm pickup for {ngo_name} is: {otp}.\nThis OTP expires in 10 minutes.\n\nThank you.'
        )
        if not sent:
            return jsonify({'ok': False, 'error': f'failed to send email: {err}'}), 502
        return jsonify({'ok': True, 'sent': True})
    except Exception as e:
        try: cur.close()
        except Exception: pass
        return jsonify({'ok': False, 'error': str(e)}), 500

# Verify OTP and mark assignment In-Progress
@app.route('/volunteer/verify_pickup_otp', methods=['POST'])
def volunteer_verify_pickup_otp():
    if 'volunteer_id' not in session:
        return jsonify({'ok': False, 'error': 'unauthorized'}), 401
    payload = request.get_json(silent=True) or {}
    assignment_id = payload.get('assignment_id')
    otp_code = payload.get('otp')
    if not assignment_id or not otp_code:
        return jsonify({'ok': False, 'error': 'invalid input'}), 400
    cur = mysql.connection.cursor()
    try:
        cur.execute(
            """
            SELECT id, expires_at, verified FROM assignment_otps
            WHERE assignment_id=%s AND purpose='pickup' AND otp_code=%s
            ORDER BY created_at DESC LIMIT 1
            """,
            (assignment_id, otp_code)
        )
        row = cur.fetchone()
        if not row:
            cur.close()
            return jsonify({'ok': False, 'error': 'invalid otp'}), 400
        otp_id, expires_at, verified = row[0], row[1], row[2]
        if verified:
            cur.close()
            return jsonify({'ok': False, 'error': 'otp already used'}), 400
        if datetime.utcnow() > (expires_at or datetime.utcnow()):
            cur.close()
            return jsonify({'ok': False, 'error': 'otp expired'}), 400
        # mark verified and update assignment status
        cur.execute("UPDATE assignment_otps SET verified=1 WHERE id=%s", (otp_id,))
        cur.execute("UPDATE volunteer_assignments SET status='In-Progress' WHERE id=%s", (assignment_id,))
        mysql.connection.commit()
        cur.close()
        return jsonify({'ok': True})
    except Exception as e:
        try: cur.close()
        except Exception: pass
        return jsonify({'ok': False, 'error': str(e)}), 500

# Send OTP to NGO email to confirm delivery completion
@app.route('/volunteer/start_delivery_otp', methods=['POST'])
def volunteer_start_delivery_otp():
    if 'volunteer_id' not in session:
        return jsonify({'ok': False, 'error': 'unauthorized'}), 401
    payload = request.get_json(silent=True) or {}
    assignment_id = payload.get('assignment_id')
    if not assignment_id:
        return jsonify({'ok': False, 'error': 'invalid input'}), 400
    cur = mysql.connection.cursor()
    try:
        # ensure assignment belongs to the logged-in volunteer and get NGO name
        vol_email = session.get('volunteer_email')
        cur.execute(
            """
            SELECT va.donation_id, COALESCE(n.ngo_name,'')
            FROM volunteer_assignments va
            JOIN user_donations d ON d.id = va.donation_id
            JOIN ngoregistration n ON n.id = d.ngo_id
            JOIN volunteers v ON v.id = va.volunteer_id
            WHERE va.id=%s AND v.email=%s
            """,
            (assignment_id, vol_email)
        )
        row = cur.fetchone()
        if not row:
            cur.close()
            return jsonify({'ok': False, 'error': 'assignment not found'}), 404
        ngo_name = row[1] or 'NGO'
        otp = generate_otp_code()
        expires = datetime.utcnow() + timedelta(minutes=10)
        try:
            cur.execute("UPDATE assignment_otps SET verified=0 WHERE assignment_id=%s AND purpose='delivery' AND verified=0", (assignment_id,))  

        except Exception:
            pass
        cur.execute(
            """
            INSERT INTO assignment_otps(assignment_id, purpose, recipient_email, otp_code, expires_at)
            VALUES (%s,'delivery',%s,%s,%s)
            """,
            (assignment_id, vol_email, otp, expires)
        )
        mysql.connection.commit()
        cur.close()
        if not app.config.get('SMTP_HOST') or not app.config.get('SMTP_USERNAME'):
            return jsonify({'ok': False, 'error': 'email not configured'}), 500
        sent, err = send_email_otp(
            vol_email,
            f'[{ngo_name}] Delivery Confirmation OTP',
            f'Hello {ngo_name} Team,\n\nYour OTP to confirm delivery completion is: {otp}.\nThis OTP expires in 10 minutes.\n\nThank you.'
        )
        if not sent:
            return jsonify({'ok': False, 'error': f'failed to send email: {err}'}), 502
        return jsonify({'ok': True, 'sent': True})
    except Exception as e:
        try: cur.close()
        except Exception: pass
        return jsonify({'ok': False, 'error': str(e)}), 500

# Verify OTP and mark assignment Completed + donation Completed
@app.route('/volunteer/verify_delivery_otp', methods=['POST'])
def volunteer_verify_delivery_otp():
    if 'volunteer_id' not in session:
        return jsonify({'ok': False, 'error': 'unauthorized'}), 401
    payload = request.get_json(silent=True) or {}
    assignment_id = payload.get('assignment_id')
    otp_code = payload.get('otp')
    if not assignment_id or not otp_code:
        return jsonify({'ok': False, 'error': 'invalid input'}), 400
    cur = mysql.connection.cursor()
    try:
        cur.execute(
            """
            SELECT id, expires_at, verified FROM assignment_otps
            WHERE assignment_id=%s AND purpose='delivery' AND otp_code=%s
            ORDER BY created_at DESC LIMIT 1
            """,
            (assignment_id, otp_code)
        )
        row = cur.fetchone()
        if not row:
            cur.close()
            return jsonify({'ok': False, 'error': 'invalid otp'}), 400
        otp_id, expires_at, verified = row[0], row[1], row[2]
        if verified:
            cur.close()
            return jsonify({'ok': False, 'error': 'otp already used'}), 400
        if datetime.utcnow() > (expires_at or datetime.utcnow()):
            cur.close()
            return jsonify({'ok': False, 'error': 'otp expired'}), 400
        # fetch donation id for completion
        cur.execute("SELECT donation_id FROM volunteer_assignments WHERE id=%s", (assignment_id,))
        drow = cur.fetchone()
        donation_id = drow[0] if drow else None
        cur.execute("UPDATE assignment_otps SET verified=1 WHERE id=%s", (otp_id,))
        cur.execute("UPDATE volunteer_assignments SET status='Completed' WHERE id=%s", (assignment_id,))
        if donation_id:
            try:
                cur.execute("UPDATE user_donations SET status='Completed' WHERE id=%s", (donation_id,))
            except Exception:
                pass
        mysql.connection.commit()
        cur.close()
        return jsonify({'ok': True})
    except Exception as e:
        try: cur.close()
        except Exception: pass
        return jsonify({'ok': False, 'error': str(e)}), 500

@app.route('/volunteer/logout')
def volunteerlogout():
    session.pop('volunteer_id', None)
    session.pop('volunteer_name', None)
    session.pop('volunteer_email', None)
    session.pop('volunteer_avatar', None)
    return redirect(url_for('volunteerlogin'))

@app.route('/volunteer/profile', methods=['GET', 'POST'])
def volunteer_profile():
    if 'volunteer_id' not in session:
        return redirect(url_for('volunteerlogin'))

    volunteer_id = session.get('volunteer_id')

    if request.method == 'POST':
        full_name = request.form.get('full_name')
        email = request.form.get('email')
        phone = request.form.get('phone')
        address = request.form.get('address')
        city = request.form.get('city')
        state = request.form.get('state')
        skills = request.form.get('skills')
        avatar_file = request.files.get('avatar')
        avatar_filename = None

        if avatar_file and getattr(avatar_file, 'filename', ''):
            safe_avatar = secure_filename(avatar_file.filename)
            avatar_path = os.path.join(app.config['UPLOAD_FOLDER'], safe_avatar)
            avatar_file.save(avatar_path)
            avatar_filename = safe_avatar

        try:
            cur = mysql.connection.cursor()
            if avatar_filename:
                cur.execute(
                    """
                    UPDATE volunteerregistration
                    SET full_name=%s, email=%s, phone=%s, address=%s, city=%s, state=%s, skills=%s, avatar=%s
                    WHERE id=%s
                    """,
                    (full_name, email, phone, address, city, state, skills, avatar_filename, volunteer_id)
                )
                session['volunteer_avatar'] = avatar_filename
            else:
                cur.execute(
                    """
                    UPDATE volunteerregistration
                    SET full_name=%s, email=%s, phone=%s, address=%s, city=%s, state=%s, skills=%s
                    WHERE id=%s
                    """,
                    (full_name, email, phone, address, city, state, skills, volunteer_id)
                )
            mysql.connection.commit()
            cur.close()
            session['volunteer_name'] = full_name
            session['volunteer_email'] = email
        except Exception:
            try: cur.close()
            except Exception: pass

    # Load latest volunteer data
    cur = mysql.connection.cursor()
    cur.execute(
        """
        SELECT full_name, email, phone, address, city, state, skills, COALESCE(avatar, '')
        FROM volunteerregistration
        WHERE id=%s
        """,
        (volunteer_id,)
    )
    row = cur.fetchone()
    cur.close()

    volunteer_ctx = {
        'full_name': row[0] if row else session.get('volunteer_name'),
        'email': row[1] if row else session.get('volunteer_email'),
        'phone': row[2] if row else '',
        'address': row[3] if row else '',
        'city': row[4] if row else '',
        'state': row[5] if row else '',
        'skills': row[6] if row else '',
        'avatar': row[7] if row else session.get('volunteer_avatar')
    }

    return render_template('volunteer/profile.html', volunteer=volunteer_ctx, active_page='profile')

@app.route('/user/recent')
def user_recent():
    if 'user_id' not in session:
        return redirect(url_for('userlogin'))
    # Fetch recent donations for this user
    cur = mysql.connection.cursor()
    try:
        cur.execute(
            """
            SELECT d.id, d.donation_type, d.amount, d.items, d.status, d.created_at,
                   COALESCE(d.donation_image,''),
                   c.name AS category_name, COALESCE(c.image,''),
                   n.ngo_name, COALESCE(n.ngo_logo,'')
            FROM user_donations d
            JOIN categories c ON c.id = d.category_id
            JOIN ngoregistration n ON n.id = d.ngo_id
            WHERE d.user_id = %s
            ORDER BY d.created_at DESC
            """,
            (session.get('user_id'),)
        )
        donations = cur.fetchall()
    except Exception:
        donations = []
    finally:
        cur.close()

    return render_template('user/recent.html', user={
        'username': session.get('username'),
        'email': session.get('email_id'),
        'avatar': session.get('user_avatar')
    }, active_page='recent', donations=donations)

@app.route('/user/donations')
def user_donations():
    if 'user_id' not in session:
        return redirect(url_for('userlogin'))
    # Preload active categories (server-side render) and let client poll for real-time
    cur = mysql.connection.cursor()
    try:
        cur.execute(
            """
            SELECT c.id, c.name, c.description, c.image, c.ngo_id, n.ngo_name, n.ngo_logo, COALESCE(c.donation_type,'')
            FROM categories c
            JOIN ngoregistration n ON n.id = c.ngo_id
            WHERE c.active = 1
            ORDER BY c.created_at DESC
            """
        )
        categories = cur.fetchall()
    except Exception:
        categories = []
    finally:
        cur.close()

    return render_template('user/donations.html', user={
        'username': session.get('username'),
        'email': session.get('email_id'),
        'avatar': session.get('user_avatar')
    }, active_page='donations', categories=categories)

@app.route('/user/donations/<int:category_id>')
def user_donations_category(category_id):
    if 'user_id' not in session:
        return redirect(url_for('userlogin'))

    cur = mysql.connection.cursor()
    # Load category details
    cur.execute(
        """
        SELECT c.id, c.name, c.description, c.image, n.ngo_name, n.ngo_logo
        FROM categories c
        JOIN ngoregistration n ON n.id = c.ngo_id
        WHERE c.id = %s
        """,
        (category_id,)
    )
    category = cur.fetchone()
    # Load active campaigns in this category
    try:
        cur.execute(
            """
            SELECT c.id, c.name, c.description, c.donors, c.raised, c.start_date, c.end_date, c.ngo_id,
                   n.ngo_name, n.ngo_logo
            FROM campaign c
            JOIN ngoregistration n ON n.id = c.ngo_id
            WHERE c.status = 'Active' AND c.category_id = %s
            ORDER BY c.created_at DESC
            """,
            (category_id,)
        )
        active_campaigns = cur.fetchall()
    except Exception:
        active_campaigns = []
    finally:
        cur.close()

    return render_template(
        'user/donations_category.html',
        user={
            'username': session.get('username'),
            'email': session.get('email_id'),
            'avatar': session.get('user_avatar')
        },
        active_page='donations',
        category=category,
        campaigns=active_campaigns
    )

# --- User Donations (new flow: donate form per category) ---
@app.route('/user/donate/<int:category_id>', methods=['GET', 'POST'])
def user_donate(category_id):
    if 'user_id' not in session:
        return redirect(url_for('userlogin'))

    # Ensure donations table exists (idempotent)
    try:
        cur = mysql.connection.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS user_donations (
              id INT AUTO_INCREMENT PRIMARY KEY,
              user_id INT NOT NULL,
              ngo_id INT NOT NULL,
              category_id INT NOT NULL,
              donation_type VARCHAR(50) NOT NULL,
              amount DECIMAL(12,2) NULL,
              items TEXT NULL,
              notes TEXT NULL,
              preferred_date DATE NULL,
              donation_image VARCHAR(255) NULL,
              status VARCHAR(30) DEFAULT 'Pending',
              created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
              FOREIGN KEY (user_id) REFERENCES userregistration(id) ON DELETE CASCADE,
              FOREIGN KEY (ngo_id) REFERENCES ngoregistration(id) ON DELETE CASCADE,
              FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """
        )
        # Ensure donation_image column exists for older deployments
        try:
            cur.execute(
                """
                SELECT COUNT(*) FROM information_schema.COLUMNS
                WHERE TABLE_SCHEMA = DATABASE()
                  AND TABLE_NAME = 'user_donations'
                  AND COLUMN_NAME = 'donation_image'
                """
            )
            has_img = cur.fetchone()[0] > 0
            if not has_img:
                cur.execute("ALTER TABLE user_donations ADD COLUMN donation_image VARCHAR(255) NULL")
        except Exception:
            pass
        mysql.connection.commit()
        cur.close()
    except Exception:
        try: cur.close()
        except Exception: pass

    # Load category and NGO
    cur = mysql.connection.cursor()
    cur.execute(
        """
        SELECT c.id, c.name, c.description, COALESCE(c.image,''), c.ngo_id, n.ngo_name, COALESCE(n.ngo_logo,''), COALESCE(c.donation_type,'')
        FROM categories c
        JOIN ngoregistration n ON n.id = c.ngo_id
        WHERE c.id = %s
        """,
        (category_id,)
    )
    cat = cur.fetchone()

    if request.method == 'POST':
        donation_type = request.form.get('donation_type')  # money | food | goods | other
        # Enforce category-specific type if defined; otherwise infer from category name
        if cat and cat[7]:
            donation_type = cat[7]
        elif cat and cat[1]:
            _name = str(cat[1]).lower()
            if 'food' in _name:
                donation_type = 'food'
            elif 'good' in _name or 'item' in _name or 'material' in _name:
                donation_type = 'goods'
            else:
                donation_type = donation_type or 'money'
        raw_amount = request.form.get('amount') or ''
        # Normalize amount (strip currency symbols/commas/spaces)
        amt_clean = re.sub(r"[^0-9\.]+", "", raw_amount)
        amount = amt_clean if amt_clean else None
        amount_val = None
        try:
            amount_val = float(amount) if amount not in (None, "") else None
        except Exception:
            amount_val = None
        # Support multiple item fields depending on visible section
        items = (
            request.form.get('items')
            or request.form.get('items_goods')
            or request.form.get('items_food')
        ) or None
        notes = request.form.get('notes') or None
        preferred_date = request.form.get('preferred_date') or None
        donation_image = None

        # Optional image upload for food/goods
        img_file = request.files.get('donation_image')
        if img_file and getattr(img_file, 'filename', ''):
            safe_img = secure_filename(img_file.filename)
            img_path = os.path.join(app.config['UPLOAD_FOLDER'], safe_img)
            try:
                img_file.save(img_path)
                donation_image = safe_img
            except Exception:
                donation_image = None

        # Basic validation depending on type
        if donation_type == 'money' and (amount_val is None or amount_val <= 0):
            return render_template(
                'user/donate_form.html',
                user={
                    'username': session.get('username'),
                    'email': session.get('email_id'),
                    'avatar': session.get('user_avatar')
                },
                active_page='donations',
                category=cat,
                error='Please enter an amount for money donation.'
            )
        if donation_type in ('food','goods') and not items:
            return render_template(
                'user/donate_form.html',
                user={
                    'username': session.get('username'),
                    'email': session.get('email_id'),
                    'avatar': session.get('user_avatar')
                },
                active_page='donations',
                category=cat,
                error='Please describe the items/food you wish to donate.'
            )

        if donation_type == 'money':
            session['pending_donation'] = {
                'ngo_id': cat[4] if cat else None,
                'category_id': category_id,
                'amount': amount_val,
                'items': items,
                'notes': notes,
                'preferred_date': preferred_date,
                'donation_image': donation_image,
                'donation_type': donation_type,
            }
            return redirect(url_for('user_donate_payment', category_id=category_id))

        try:
            cur2 = mysql.connection.cursor()
            cur2.execute(
                """
                INSERT INTO user_donations (user_id, ngo_id, category_id, donation_type, amount, items, notes, preferred_date, donation_image)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
                """,
                (
                    session.get('user_id'),
                    cat[4] if cat else None,
                    category_id,
                    donation_type,
                    amount_val,
                    items,
                    notes,
                    preferred_date,
                    donation_image,
                )
            )
            mysql.connection.commit()
            cur2.close()
        except Exception:
            try: cur2.close()
            except Exception: pass

        return redirect(url_for('user_donate', category_id=category_id, success=1))

    cur.close()

    return render_template(
        'user/donate_form.html',
        user={
            'username': session.get('username'),
            'email': session.get('email_id'),
            'avatar': session.get('user_avatar')
        },
        active_page='donations',
        category=cat,
        success=True if request.args.get('success') else False
    )

@app.route('/user/donate/<int:category_id>/payment', methods=['GET', 'POST'])
def user_donate_payment(category_id):
    if 'user_id' not in session:
        return redirect(url_for('userlogin'))

    pending = session.get('pending_donation') or {}
    if not pending or pending.get('category_id') != category_id:
        return redirect(url_for('user_donate', category_id=category_id))

    if request.method == 'POST':
        try:
            cur = mysql.connection.cursor()
            cur.execute(
                """
                INSERT INTO user_donations (user_id, ngo_id, category_id, donation_type, amount, items, notes, preferred_date, donation_image, status)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                """,
                (
                    session.get('user_id'),
                    pending.get('ngo_id'),
                    pending.get('category_id'),
                    'money',
                    pending.get('amount'),
                    pending.get('items'),
                    pending.get('notes'),
                    pending.get('preferred_date'),
                    pending.get('donation_image'),
                    'Paid',
                )
            )
            mysql.connection.commit()
            cur.close()
        except Exception:
            try: cur.close()
            except Exception: pass
        session.pop('pending_donation', None)
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({
                'success': True,
                'redirect': url_for('user_donate', category_id=category_id, success=1)
            })
        return redirect(url_for('user_donate', category_id=category_id, success=1))

    # Load category for display
    cur = mysql.connection.cursor()
    cur.execute(
        """
        SELECT c.id, c.name, c.description, COALESCE(c.image,''), c.ngo_id, n.ngo_name, COALESCE(n.ngo_logo,'')
        FROM categories c
        JOIN ngoregistration n ON n.id = c.ngo_id
        WHERE c.id = %s
        """,
        (category_id,)
    )
    cat = cur.fetchone()
    cur.close()

    return render_template(
        'user/payment_dummy.html',
        user={
            'username': session.get('username'),
            'email': session.get('email_id'),
            'avatar': session.get('user_avatar')
        },
        active_page='donations',
        category=cat,
        amount=pending.get('amount')
    )

@app.route('/user/saved')
def user_saved():
    if 'user_id' not in session:
        return redirect(url_for('userlogin'))
    # Show all active campaigns (same as dashboard)
    cur = mysql.connection.cursor()
    try:
        cur.execute(
            """
            SELECT c.id, c.name, c.description, c.donors, c.raised, c.start_date, c.end_date, c.ngo_id,
                   n.ngo_name, n.ngo_logo
            FROM campaign c
            JOIN ngoregistration n ON n.id = c.ngo_id
            WHERE c.status = 'Active'
            ORDER BY c.created_at DESC
            """
        )
        active_campaigns = cur.fetchall()
    except Exception:
        active_campaigns = []
    finally:
        cur.close()

    return render_template('user/saved.html', user={
        'username': session.get('username'),
        'email': session.get('email_id'),
        'avatar': session.get('user_avatar')
    }, active_page='saved', campaigns=active_campaigns)

@app.route('/user/profile', methods=['GET', 'POST'])
def user_profile():
    if 'user_id' not in session:
        return redirect(url_for('userlogin'))

    user_id = session.get('user_id')

    if request.method == 'POST':
        username = request.form.get('username')
        email_id = request.form.get('email_id')
        mobile_number = request.form.get('mobile_number')
        user_add = request.form.get('user_add')
        avatar_file = request.files.get('avatar')
        avatar_filename = None
        if avatar_file and getattr(avatar_file, 'filename', ''):
            safe_avatar = secure_filename(avatar_file.filename)
            avatar_path = os.path.join(app.config['UPLOAD_FOLDER'], safe_avatar)
            avatar_file.save(avatar_path)
            avatar_filename = safe_avatar
        try:
            cur = mysql.connection.cursor()
            if avatar_filename:
                try:
                    cur.execute(
                        """
                        UPDATE userregistration
                        SET username=%s, email_id=%s, mobile_number=%s, user_add=%s, avatar=%s
                        WHERE id=%s
                        """,
                        (username, email_id, mobile_number, user_add, avatar_filename, user_id)
                    )
                except Exception:
                    cur.execute(
                        """
                        UPDATE userregistration
                        SET username=%s, email_id=%s, mobile_number=%s, user_add=%s
                        WHERE id=%s
                        """,
                        (username, email_id, mobile_number, user_add, user_id)
                    )
            else:
                cur.execute(
                    """
                    UPDATE userregistration
                    SET username=%s, email_id=%s, mobile_number=%s, user_add=%s
                    WHERE id=%s
                    """,
                    (username, email_id, mobile_number, user_add, user_id)
                )
            mysql.connection.commit()
            cur.close()
            session['username'] = username
            session['email_id'] = email_id
            if avatar_filename:
                session['user_avatar'] = avatar_filename
        except Exception:
            try: cur.close()
            except Exception: pass

    # Load latest user data
    cur = mysql.connection.cursor()
    cur.execute(
        """
        SELECT username, email_id, mobile_number, user_add, COALESCE(avatar, '')
        FROM userregistration
        WHERE id=%s
        """,
        (user_id,)
    )
    row = cur.fetchone()
    cur.close()

    user_ctx = {
        'username': row[0] if row else session.get('username'),
        'email': row[1] if row else session.get('email_id'),
        'mobile_number': row[2] if row else '',
        'user_add': row[3] if row else '',
        'avatar': row[4] if row else session.get('user_avatar')
    }
    return render_template('user/profile.html', user=user_ctx, active_page='profile')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('userlogin'))

@app.route('/ngo/campaign')
def campaign():
    # Check if NGO is logged in
    if "ngo_id" not in session:
        return redirect(url_for("ngologin"))
    ngo_id = session["ngo_id"]

    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM campaign WHERE ngo_id = %s", (ngo_id,))
    campaign = cur.fetchall()
    cur.close()

    return render_template(
        'ngo/campaign.html',
        campaign=campaign,
        ngo_name=session.get("ngo_name"),
        ngo_logo=session.get("ngo_logo"),
        active_page='campaigns'
    )

@app.route('/ngo/campaign', methods=['POST'])
def create_campaign():
    # Require NGO session
    if "ngo_id" not in session:
        return redirect(url_for("ngologin"))
    ngo_id = session["ngo_id"]

    name = request.form.get('name')
    description = request.form.get('description')
    status = request.form.get('status') or 'Pending'
    donors = request.form.get('donors') or 0
    raised = request.form.get('raised') or 0
    category_id = request.form.get('category_id') or None
    start_date = request.form.get('start_date') or None
    end_date = request.form.get('end_date') or None

    try:
        cur = mysql.connection.cursor()
        cur.execute(
            """
            INSERT INTO campaign (ngo_id, category_id, name, description, status, donors, raised, start_date, end_date)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """,
            (ngo_id, category_id, name, description, status, donors, raised, start_date, end_date)
        )
        campaign_id = cur.lastrowid

        cur.execute("SELECT ngo_name FROM ngoregistration WHERE id = %s", (ngo_id,))
        ngo_row = cur.fetchone()
        ngo_name = ngo_row[0] if ngo_row and len(ngo_row) > 0 else 'This NGO'

        cur.execute("SELECT id FROM userregistration")
        user_rows = cur.fetchall() or []
        message = f"{ngo_name} has raised a new campaign: {name}" if name else f"{ngo_name} has raised a new campaign"
        for u in user_rows:
            try:
                cur.execute(
                    """
                    INSERT IGNORE INTO notifications (user_id, ngo_id, campaign_id, message)
                    VALUES (%s, %s, %s, %s)
                    """,
                    (u[0], ngo_id, campaign_id, message)
                )
            except Exception:
                pass
        mysql.connection.commit()
        cur.close()
    except Exception:
        try:
            cur.close()
        except Exception:
            pass
        # For simplicity redirect back; template can show flash in future
        return redirect(url_for('campaign'))

    return redirect(url_for('campaign'))

@app.route('/ngo/categories')
def categories():
    # Check if NGO is logged in
    if "ngo_id" not in session:
        return redirect(url_for("ngologin"))
    ngo_id = session["ngo_id"]

    cur = mysql.connection.cursor()
    try:
        # New schema with image & created_at
        cur.execute(
            "SELECT id, name, description, active, image FROM categories WHERE ngo_id = %s ORDER BY created_at DESC",
            (ngo_id,)
        )
        categories = cur.fetchall()
    except Exception:
        # Fallback for older schema (no image/created_at)
        try:
            cur.execute(
                "SELECT id, name, description, active FROM categories WHERE ngo_id = %s ORDER BY id DESC",
                (ngo_id,)
            )
            legacy = cur.fetchall()
            # Normalize to (id, name, description, active, image)
            categories = [(r[0], r[1], r[2], r[3], None) for r in legacy]
        except Exception:
            categories = []
    finally:
        cur.close()

    return render_template(
        'ngo/categories.html',
        categories=categories,
        ngo_name=session.get("ngo_name"),
        ngo_logo=session.get("ngo_logo"),
        active_page='categories'
    )

@app.route('/ngo/categories', methods=['POST'])
def create_category():
    if "ngo_id" not in session:
        return redirect(url_for("ngologin"))
    ngo_id = session["ngo_id"]

    name = request.form.get('name')
    description = request.form.get('description')
    active = 1 if request.form.get('active') == 'on' else 0
    image_file = request.files.get('image')
    image_filename = None
    if image_file and getattr(image_file, 'filename', ''):
        safe_img = secure_filename(image_file.filename)
        img_path = os.path.join(app.config['UPLOAD_FOLDER'], safe_img)
        image_file.save(img_path)
        image_filename = safe_img

    try:
        cur = mysql.connection.cursor()
        if image_filename:
            try:
                cur.execute(
                    """
                    INSERT INTO categories (ngo_id, name, description, image, active)
                    VALUES (%s,%s,%s,%s,%s)
                    """,
                    (ngo_id, name, description, image_filename, active)
                )
            except Exception:
                # Fallback when image column doesn't exist
                cur.execute(
                    """
                    INSERT INTO categories (ngo_id, name, description, active)
                    VALUES (%s,%s,%s,%s)
                    """,
                    (ngo_id, name, description, active)
                )
        else:
            cur.execute(
                """
                INSERT INTO categories (ngo_id, name, description, active)
                VALUES (%s,%s,%s,%s)
                """,
                (ngo_id, name, description, active)
            )
        mysql.connection.commit()
        cur.close()
    except Exception:
        try:
            cur.close()
        except Exception:
            pass
        return redirect(url_for('categories'))

    return redirect(url_for('categories'))

@app.route('/ngo/volunteers', methods=['GET'])
def list_volunteers():
    if "ngo_id" not in session:
        return redirect(url_for("ngologin"))
    ngo_id = session["ngo_id"]

    cur = mysql.connection.cursor()
    cur.execute("SELECT id, name, email, phone, joined_on, status FROM volunteers WHERE ngo_id = %s ORDER BY joined_on DESC", (ngo_id,))
    volunteers = cur.fetchall()
    cur.close()

    return render_template(
        'ngo/volunteers.html',
        volunteers=volunteers,
        ngo_name=session.get("ngo_name"),
        ngo_logo=session.get("ngo_logo"),
        active_page='volunteers'
    )

@app.route('/api/ngo_pickups')
def api_ngo_pickups():
    if 'ngo_id' not in session:
        return jsonify({'pickups': []})
    ngo_id = session['ngo_id']
    cur = mysql.connection.cursor()
    try:
        cur.execute(
            """
            SELECT d.id,
                   COALESCE(u.username,''),
                   COALESCE(d.items,''),
                   COALESCE(c.name,''),
                   d.created_at,
                   COALESCE(va.status,'Pending') AS astatus,
                   COALESCE(v.name,'') AS volunteer_name,
                   COALESCE(v.id, 0) AS volunteer_id
            FROM user_donations d
            JOIN userregistration u ON u.id = d.user_id
            LEFT JOIN categories c ON c.id = d.category_id
            LEFT JOIN volunteer_assignments va ON va.donation_id = d.id
            LEFT JOIN volunteers v ON v.id = va.volunteer_id
            WHERE d.ngo_id = %s AND COALESCE(d.donation_type,'') <> 'money'
            ORDER BY d.created_at DESC
            """,
            (ngo_id,)
        )
        rows = cur.fetchall()
    except Exception:
        rows = []
    finally:
        cur.close()
    data = [
        {
            'donation_id': r[0],
            'donor': r[1],
            'items': r[2],
            'category': r[3],
            'created_at': str(r[4] or ''),
            'status': r[5],
            'volunteer_name': r[6],
            'volunteer_id': r[7],
        } for r in rows
    ]
    return jsonify({'pickups': data})

@app.route('/ngo/assign_pickup', methods=['POST'])
def assign_pickup():
    if 'ngo_id' not in session:
        return jsonify({'ok': False, 'error': 'unauthorized'}), 401
    ngo_id = session['ngo_id']
    payload = request.get_json(silent=True) or {}
    donation_id = payload.get('donation_id')
    volunteer_id = payload.get('volunteer_id')
    if not donation_id or not volunteer_id:
        return jsonify({'ok': False, 'error': 'missing fields'}), 400
    try:
        cur = mysql.connection.cursor()
        # Upsert assignment
        cur.execute(
            """
            INSERT INTO volunteer_assignments (ngo_id, donation_id, volunteer_id, status, assigned_at)
            VALUES (%s, %s, %s, 'Assigned', NOW())
            ON DUPLICATE KEY UPDATE volunteer_id=VALUES(volunteer_id), status='Assigned', assigned_at=NOW()
            """,
            (ngo_id, donation_id, volunteer_id)
        )
        mysql.connection.commit()
        cur.close()
        return jsonify({'ok': True})
    except Exception as e:
        try: cur.close()
        except Exception: pass
        return jsonify({'ok': False, 'error': str(e)}), 500

@app.route('/api/ngo_volunteers')
def api_ngo_volunteers():
    if 'ngo_id' not in session:
        return jsonify({'volunteers': []})
    ngo_id = session['ngo_id']
    cur = mysql.connection.cursor()
    try:
        cur.execute(
            """
            SELECT id, name
            FROM volunteers
            WHERE ngo_id = %s AND (status = 'Active' OR status IS NULL)
            ORDER BY name ASC
            """,
            (ngo_id,)
        )
        rows = cur.fetchall()
    except Exception:
        rows = []
    finally:
        cur.close()
    return jsonify({'volunteers': [{'id': r[0], 'name': r[1]} for r in rows]})

@app.route('/ngo/auto_assign_pickups', methods=['POST'])
def auto_assign_pickups():
    if 'ngo_id' not in session:
        return jsonify({'ok': False, 'error': 'unauthorized'}), 401
    ngo_id = session['ngo_id']
    try:
        cur = mysql.connection.cursor()
        # Get active volunteers and their current assignment counts
        cur.execute(
            """
            SELECT v.id,
                   COALESCE( (
                     SELECT COUNT(*) FROM volunteer_assignments va
                     WHERE va.volunteer_id = v.id AND va.status = 'Assigned'
                   ), 0) AS load
            FROM volunteers v
            WHERE v.ngo_id = %s AND (v.status = 'Active' OR v.status IS NULL)
            ORDER BY load ASC, v.id ASC
            """,
            (ngo_id,)
        )
        volunteers = cur.fetchall()
        if not volunteers:
            cur.close()
            return jsonify({'ok': True, 'assigned': 0})

        # Get pending donations (non-money) without assigned volunteer
        cur.execute(
            """
            SELECT d.id
            FROM user_donations d
            LEFT JOIN volunteer_assignments va ON va.donation_id = d.id
            WHERE d.ngo_id = %s AND COALESCE(d.donation_type,'') <> 'money'
              AND (va.id IS NULL OR va.status = 'Pending' OR va.volunteer_id IS NULL)
            ORDER BY d.created_at ASC
            """,
            (ngo_id,)
        )
        pending = [row[0] for row in cur.fetchall()]

        assigned_count = 0
        idx = 0
        for donation_id in pending:
            if not volunteers:
                break
            volunteer_id = volunteers[idx % len(volunteers)][0]
            cur.execute(
                """
                INSERT INTO volunteer_assignments (ngo_id, donation_id, volunteer_id, status, assigned_at)
                VALUES (%s, %s, %s, 'Assigned', NOW())
                ON DUPLICATE KEY UPDATE volunteer_id=VALUES(volunteer_id), status='Assigned', assigned_at=NOW()
                """,
                (ngo_id, donation_id, volunteer_id)
            )
            assigned_count += 1
            idx += 1

        mysql.connection.commit()
        cur.close()
        return jsonify({'ok': True, 'assigned': assigned_count})
    except Exception as e:
        try: cur.close()
        except Exception: pass
        return jsonify({'ok': False, 'error': str(e)}), 500

@app.route('/ngo/donations')
def donations():
    if "ngo_id" not in session:
        return redirect(url_for("ngologin"))
    ngo_id = session["ngo_id"]
    cur = mysql.connection.cursor()
    try:
        cur.execute(
            """
            SELECT d.id,
                   COALESCE(u.username,''),
                   COALESCE(d.donation_type,''),
                   COALESCE(d.amount,0),
                   COALESCE(d.items,''),
                   COALESCE(d.status,'Pending'),
                   d.created_at,
                   COALESCE(c.name,''),
                   COALESCE(d.donation_image,'')
            FROM user_donations d
            JOIN userregistration u ON u.id = d.user_id
            LEFT JOIN categories c ON c.id = d.category_id
            WHERE d.ngo_id = %s
            ORDER BY d.created_at DESC
            """,
            (ngo_id,)
        )
        donations = cur.fetchall()
    except Exception:
        donations = []
    finally:
        cur.close()
    return render_template(
        'ngo/donations.html',
        donations=donations,
        ngo_name=session.get("ngo_name"),
        ngo_logo=session.get("ngo_logo"),
        active_page='donations'
    )

@app.route('/api/ngo_donations')
def api_ngo_donations():
    if 'ngo_id' not in session:
        return jsonify({'donations': []})
    ngo_id = session['ngo_id']
    cur = mysql.connection.cursor()
    try:
        cur.execute(
            """
            SELECT d.id,
                   COALESCE(u.username,''),
                   COALESCE(d.donation_type,''),
                   COALESCE(d.amount,0),
                   COALESCE(d.items,''),
                   COALESCE(d.status,'Pending'),
                   d.created_at,
                   COALESCE(c.name,''),
                   COALESCE(d.donation_image,'')
            FROM user_donations d
            JOIN userregistration u ON u.id = d.user_id
            LEFT JOIN categories c ON c.id = d.category_id
            WHERE d.ngo_id = %s
            ORDER BY d.created_at DESC
            """,
            (ngo_id,)
        )
        rows = cur.fetchall()
    except Exception:
        rows = []
    finally:
        cur.close()
    data = [
        {
            'id': r[0],
            'donor': r[1],
            'donation_type': r[2],
            'amount': float(r[3] or 0),
            'items': r[4],
            'status': r[5],
            'created_at': str(r[6] or ''),
            'category_name': r[7],
            'donation_image': r[8]
        } for r in rows
    ]
    return jsonify({'donations': data})

@app.route('/ngo/profile', methods=['GET', 'POST'])
def profile():
    if "ngo_id" not in session:
        return redirect(url_for("ngologin"))

    ngo_id = session["ngo_id"]

    if request.method == 'POST':
        # Handle updates: phone and optional logo upload
        phone = request.form.get('contact_phone')
        new_logo = request.files.get('ngo_logo')
        logo_filename = None

        if new_logo and getattr(new_logo, 'filename', ''):
            safe_logo = secure_filename(new_logo.filename)
            logo_path = os.path.join(app.config['UPLOAD_FOLDER'], safe_logo)
            new_logo.save(logo_path)
            logo_filename = safe_logo

        try:
            cur = mysql.connection.cursor()
            if logo_filename:
                cur.execute(
                    """
                    UPDATE ngoregistration
                    SET contact_phone=%s, ngo_logo=%s
                    WHERE id=%s
                    """,
                    (phone, logo_filename, ngo_id)
                )
                session['ngo_logo'] = logo_filename
            else:
                cur.execute(
                    """
                    UPDATE ngoregistration
                    SET contact_phone=%s
                    WHERE id=%s
                    """,
                    (phone, ngo_id)
                )
            mysql.connection.commit()
            cur.close()
        except Exception:
            try:
                cur.close()
            except Exception:
                pass
            return redirect(url_for('profile'))

        session['ngo_phone'] = phone
        return redirect(url_for('profile'))

    # GET: Render profile page with current session values
    return render_template(
        'ngo/profile.html',
        ngo_name=session.get("ngo_name"),
        ngo_email=session.get("ngo_email"),
        ngo_phone=session.get("ngo_phone"),
        ngo_logo=session.get("ngo_logo"),
        active_page='profile'
    )

@app.route('/ngo/volunteers', methods=['POST'])
def create_volunteer():
    if "ngo_id" not in session:
        return redirect(url_for("ngologin"))
    ngo_id = session["ngo_id"]

    name = request.form.get('name')
    email = request.form.get('email')
    phone = request.form.get('phone')
    status = request.form.get('status') or 'Active'
    password = request.form.get('password')

    # Basic validation: require name, email, password
    if not name or not email or not password:
        return redirect(url_for('list_volunteers'))

    try:
        cur = mysql.connection.cursor()
        # Ensure volunteerregistration account exists (or update name/phone)
        cur.execute("SELECT id FROM volunteerregistration WHERE email=%s", (email,))
        existing = cur.fetchone()
        if existing:
            # Optionally update profile basics, but do not change password silently
            cur.execute(
                """
                UPDATE volunteerregistration
                SET full_name=%s, phone=%s
                WHERE email=%s
                """,
                (name, phone, email)
            )
        else:
            hashed_password = generate_password_hash(password)
            cur.execute(
                """
                INSERT INTO volunteerregistration
                (full_name, gender, age, address, city, state, email, phone, skills, password)
                VALUES (%s, NULL, NULL, NULL, NULL, NULL, %s, %s, NULL, %s)
                """,
                (name, email, phone, hashed_password)
            )

        # Insert into volunteers list for this NGO
        cur.execute(
            """
            INSERT INTO volunteers (ngo_id, name, email, phone, status, joined_on)
            VALUES (%s,%s,%s,%s,%s,NOW())
            """,
            (ngo_id, name, email, phone, status)
        )
        mysql.connection.commit()
        cur.close()
        return redirect(url_for('list_volunteers'))
    except Exception:
        try:
            cur.close()
        except Exception:
            pass
        return redirect(url_for('list_volunteers'))

# ---- Volunteers CRUD ----
@app.route('/ngo/volunteers/<int:volunteer_id>/update', methods=['POST'])
def update_volunteer(volunteer_id):
    if "ngo_id" not in session:
        return redirect(url_for("ngologin"))
    ngo_id = session["ngo_id"]

    name = request.form.get('name')
    email = request.form.get('email')
    phone = request.form.get('phone')
    status = request.form.get('status') or 'Active'
    password = request.form.get('password') or ''
    old_email = request.form.get('old_email') or email

    try:
        cur = mysql.connection.cursor()
        # Sync volunteerregistration profile; update password if provided
        try:
            cur.execute("SELECT id FROM volunteerregistration WHERE email=%s", (old_email,))
            vr = cur.fetchone()
            if vr:
                if password:
                    hashed = generate_password_hash(password)
                    cur.execute(
                        """
                        UPDATE volunteerregistration
                        SET full_name=%s, phone=%s, email=%s, password=%s
                        WHERE email=%s
                        """,
                        (name, phone, email, hashed, old_email)
                    )
                else:
                    cur.execute(
                        """
                        UPDATE volunteerregistration
                        SET full_name=%s, phone=%s, email=%s
                        WHERE email=%s
                        """,
                        (name, phone, email, old_email)
                    )
            else:
                if password:
                    hashed = generate_password_hash(password)
                    cur.execute(
                        """
                        INSERT INTO volunteerregistration
                        (full_name, gender, age, address, city, state, email, phone, skills, password)
                        VALUES (%s, NULL, NULL, NULL, NULL, NULL, %s, %s, NULL, %s)
                        """,
                        (name, email, phone, hashed)
                    )
                # if no password and profile missing, skip creating login
        except Exception:
            pass
        cur.execute(
            """
            UPDATE volunteers
            SET name=%s, email=%s, phone=%s, status=%s
            WHERE id=%s AND ngo_id=%s
            """,
            (name, email, phone, status, volunteer_id, ngo_id)
        )
        mysql.connection.commit()
        cur.close()
    except Exception:
        try: cur.close()
        except Exception: pass
    return redirect(url_for('list_volunteers'))


@app.route('/ngo/volunteers/<int:volunteer_id>/delete', methods=['POST'])
def delete_volunteer(volunteer_id):
    if "ngo_id" not in session:
        return redirect(url_for("ngologin"))
    ngo_id = session["ngo_id"]
    try:
        cur = mysql.connection.cursor()
        cur.execute("DELETE FROM volunteers WHERE id=%s AND ngo_id=%s", (volunteer_id, ngo_id))
        mysql.connection.commit()
        cur.close()
    except Exception:
        try: cur.close()
        except Exception: pass
    return redirect(url_for('list_volunteers'))


# ---- Categories CRUD ----
@app.route('/ngo/categories/<int:category_id>/update', methods=['POST'])
def update_category(category_id):
    if "ngo_id" not in session:
        return redirect(url_for("ngologin"))
    ngo_id = session["ngo_id"]
    name = request.form.get('name')
    description = request.form.get('description')
    active = 1 if request.form.get('active') == 'on' else 0
    image_file = request.files.get('image')
    image_filename = None
    if image_file and getattr(image_file, 'filename', ''):
        safe_img = secure_filename(image_file.filename)
        img_path = os.path.join(app.config['UPLOAD_FOLDER'], safe_img)
        image_file.save(img_path)
        image_filename = safe_img
    try:
        cur = mysql.connection.cursor()
        if image_filename:
            try:
                cur.execute(
                    """
                    UPDATE categories
                    SET name=%s, description=%s, active=%s, image=%s
                    WHERE id=%s AND ngo_id=%s
                    """,
                    (name, description, active, image_filename, category_id, ngo_id)
                )
            except Exception:
                # Fallback when image column doesn't exist
                cur.execute(
                    """
                    UPDATE categories
                    SET name=%s, description=%s, active=%s
                    WHERE id=%s AND ngo_id=%s
                    """,
                    (name, description, active, category_id, ngo_id)
                )
        else:
            cur.execute(
                """
                UPDATE categories
                SET name=%s, description=%s, active=%s
                WHERE id=%s AND ngo_id=%s
                """,
                (name, description, active, category_id, ngo_id)
            )
        mysql.connection.commit()
        cur.close()
    except Exception:
        try: cur.close()
        except Exception: pass
    return redirect(url_for('categories'))


@app.route('/ngo/categories/<int:category_id>/delete', methods=['POST'])
def delete_category(category_id):
    if "ngo_id" not in session:
        return redirect(url_for("ngologin"))
    ngo_id = session["ngo_id"]
    try:
        cur = mysql.connection.cursor()
        cur.execute("DELETE FROM categories WHERE id=%s AND ngo_id=%s", (category_id, ngo_id))
        mysql.connection.commit()
        cur.close()
    except Exception:
        try: cur.close()
        except Exception: pass
    return redirect(url_for('categories'))


# ---- Campaigns CRUD ----
@app.route('/ngo/campaign/<int:campaign_id>/update', methods=['POST'])
def update_campaign(campaign_id):
    if "ngo_id" not in session:
        return redirect(url_for("ngologin"))
    ngo_id = session["ngo_id"]
    name = request.form.get('name')
    description = request.form.get('description')
    status = request.form.get('status') or 'Pending'
    donors = request.form.get('donors') or 0
    raised = request.form.get('raised') or 0
    category_id = request.form.get('category_id') or None
    start_date = request.form.get('start_date') or None
    end_date = request.form.get('end_date') or None
    try:
        cur = mysql.connection.cursor()
        cur.execute(
            """
            UPDATE campaign
            SET category_id=%s, name=%s, description=%s, status=%s, donors=%s, raised=%s, start_date=%s, end_date=%s
            WHERE id=%s AND ngo_id=%s
            """,
            (category_id, name, description, status, donors, raised, start_date, end_date, campaign_id, ngo_id)
        )
        mysql.connection.commit()
        cur.close()
    except Exception:
        try: cur.close()
        except Exception: pass
    return redirect(url_for('campaign'))

@app.route('/ngo/campaign/<int:campaign_id>/delete', methods=['POST'])
def delete_campaign(campaign_id):
    if "ngo_id" not in session:
        return redirect(url_for("ngologin"))
    ngo_id = session["ngo_id"]
    try:
        cur = mysql.connection.cursor()
        cur.execute("DELETE FROM campaign WHERE id=%s AND ngo_id=%s", (campaign_id, ngo_id))
        mysql.connection.commit()
        cur.close()
    except Exception:
        try: cur.close()
        except Exception: pass
    return redirect(url_for('campaign'))


@app.route('/ngo/campaign/<int:campaign_id>/start', methods=['POST'])
def start_campaign(campaign_id):
    if "ngo_id" not in session:
        return redirect(url_for("ngologin"))
    ngo_id = session["ngo_id"]
    try:
        cur = mysql.connection.cursor()
        cur.execute(
            """
            UPDATE campaign
            SET status='Active', start_date=CURDATE()
            WHERE id=%s AND ngo_id=%s
            """,
            (campaign_id, ngo_id)
        )
        mysql.connection.commit()
        cur.close()
    except Exception:
        try:
            cur.close()
        except Exception:
            pass
    return redirect(url_for('campaign'))

if __name__ == '__main__':
    app.run(debug=True)



