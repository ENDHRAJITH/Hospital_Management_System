import os
from flask import Flask, jsonify
from flask_jwt_extended import JWTManager
from datetime import timedelta
from flask_cors import CORS
from flask_caching import Cache
from flask_mail import Mail
from models import db
from config import Config
from celery_config import make_celery

mail = Mail()
cache = Cache()
celery = None


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Ensure exports dir exists
    os.makedirs(app.config['EXPORT_DIR'], exist_ok=True)

    # Extensions
    db.init_app(app)
    JWTManager(app)
    CORS(app, resources={r"/api/*": {"origins": "*"}})
    mail.init_app(app)

    # Cache - fallback to SimpleCache if Redis unavailable
    try:
        cache.init_app(app)
    except Exception:
        app.config['CACHE_TYPE'] = 'SimpleCache'
        cache.init_app(app)

    # Register blueprints
    from routes.auth import auth_bp
    from routes.admin import admin_bp
    from routes.doctor import doctor_bp
    from routes.patient import patient_bp

    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')
    app.register_blueprint(doctor_bp, url_prefix='/api/doctor')
    app.register_blueprint(patient_bp, url_prefix='/api/patient')

    @app.route('/api/health')
    def health():
        return jsonify({'status': 'ok', 'message': 'HMS API is running'}), 200

    return app


def create_celery_app():
    app = create_app()
    global celery
    celery = make_celery(app)
    return celery


app = create_app()
celery = make_celery(app)


def init_db():
    """Initialize database and create admin user."""
    from models.models import User, Department, Doctor
    from werkzeug.security import generate_password_hash

    db.create_all()

    # Create admin if not exists
    admin = User.query.filter_by(role='admin').first()
    if not admin:
        admin = User(
            username='admin',
            email='admin@hospital.com',
            role='admin'
        )
        admin.set_password('Admin@123')
        db.session.add(admin)
        db.session.commit()
        print("✅ Admin user created: username=admin, password=Admin@123")

    # Create default departments
    default_departments = [
        ('Cardiology', 'Heart and cardiovascular system'),
        ('Neurology', 'Brain, spinal cord and nervous system'),
        ('Orthopedics', 'Bones, joints, ligaments, tendons and muscles'),
        ('Pediatrics', 'Medical care of infants, children and adolescents'),
        ('Dermatology', 'Skin, hair and nail conditions'),
        ('Ophthalmology', 'Eye and vision care'),
        ('Gynecology', "Women's reproductive health"),
        ('General Medicine', 'General health care and treatment'),
        ('Dentistry', 'Oral health and dental care'),
        ('Psychiatry', 'Mental health and behavioral disorders'),
    ]
    for name, desc in default_departments:
        if not Department.query.filter_by(name=name).first():
            dept = Department(name=name, description=desc)
            db.session.add(dept)
    db.session.commit()
    print("✅ Default departments created")


if __name__ == '__main__':
    with app.app_context():
        init_db()
    app.run(debug=True, port=5000)
