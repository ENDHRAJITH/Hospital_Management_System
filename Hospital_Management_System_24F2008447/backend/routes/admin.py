from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db
from models.models import User, Doctor, Patient, Appointment, Department, DoctorAvailability
from functools import wraps
from routes.auth import get_current_user

admin_bp = Blueprint('admin', __name__)


def admin_required(fn):
    @wraps(fn)
    @jwt_required()
    def wrapper(*args, **kwargs):
        user = get_current_user()
        if user.role != 'admin':
            return jsonify({'error': 'Admin access required'}), 403
        return fn(*args, **kwargs)
    return wrapper


@admin_bp.route('/dashboard', methods=['GET'])
@admin_required
def dashboard():
    total_doctors = Doctor.query.filter_by(is_active=True).count()
    total_patients = Patient.query.filter_by(is_active=True).count()
    total_appointments = Appointment.query.count()
    booked = Appointment.query.filter_by(status='Booked').count()
    completed = Appointment.query.filter_by(status='Completed').count()
    cancelled = Appointment.query.filter_by(status='Cancelled').count()

    return jsonify({
        'total_doctors': total_doctors,
        'total_patients': total_patients,
        'total_appointments': total_appointments,
        'booked': booked,
        'completed': completed,
        'cancelled': cancelled
    }), 200


# ---- Departments ----
@admin_bp.route('/departments', methods=['GET'])
@admin_required
def get_departments():
    depts = Department.query.all()
    return jsonify([d.to_dict() for d in depts]), 200


@admin_bp.route('/departments', methods=['POST'])
@admin_required
def add_department():
    data = request.get_json()
    if not data.get('name'):
        return jsonify({'error': 'Name required'}), 400
    if Department.query.filter_by(name=data['name']).first():
        return jsonify({'error': 'Department already exists'}), 409
    dept = Department(name=data['name'], description=data.get('description', ''))
    db.session.add(dept)
    db.session.commit()
    return jsonify(dept.to_dict()), 201


@admin_bp.route('/departments/<int:dept_id>', methods=['PUT'])
@admin_required
def update_department(dept_id):
    dept = Department.query.get_or_404(dept_id)
    data = request.get_json()
    if data.get('name'):
        dept.name = data['name']
    if data.get('description') is not None:
        dept.description = data['description']
    db.session.commit()
    return jsonify(dept.to_dict()), 200


@admin_bp.route('/departments/<int:dept_id>', methods=['DELETE'])
@admin_required
def delete_department(dept_id):
    dept = Department.query.get_or_404(dept_id)
    db.session.delete(dept)
    db.session.commit()
    return jsonify({'message': 'Department deleted'}), 200


# ---- Doctors ----
@admin_bp.route('/doctors', methods=['GET'])
@admin_required
def get_doctors():
    doctors = Doctor.query.all()
    return jsonify([d.to_dict() for d in doctors]), 200


@admin_bp.route('/doctors', methods=['POST'])
@admin_required
def add_doctor():
    data = request.get_json()
    required = ['username', 'email', 'password', 'full_name', 'specialization']
    for f in required:
        if not data.get(f):
            return jsonify({'error': f'{f} is required'}), 400

    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': 'Username already exists'}), 409
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already exists'}), 409

    user = User(username=data['username'], email=data['email'], role='doctor')
    user.set_password(data['password'])
    db.session.add(user)
    db.session.flush()

    doctor = Doctor(
        user_id=user.id,
        full_name=data['full_name'],
        specialization=data['specialization'],
        qualification=data.get('qualification', ''),
        experience_years=data.get('experience_years', 0),
        phone=data.get('phone', ''),
        bio=data.get('bio', ''),
        department_id=data.get('department_id')
    )
    db.session.add(doctor)
    db.session.commit()
    return jsonify(doctor.to_dict()), 201


@admin_bp.route('/doctors/<int:doctor_id>', methods=['PUT'])
@admin_required
def update_doctor(doctor_id):
    doctor = Doctor.query.get_or_404(doctor_id)
    data = request.get_json()
    for field in ['full_name', 'specialization', 'qualification', 'experience_years', 'phone', 'bio', 'department_id']:
        if field in data:
            setattr(doctor, field, data[field])
    if 'email' in data:
        doctor.user.email = data['email']
    db.session.commit()
    return jsonify(doctor.to_dict()), 200


@admin_bp.route('/doctors/<int:doctor_id>', methods=['DELETE'])
@admin_required
def delete_doctor(doctor_id):
    doctor = Doctor.query.get_or_404(doctor_id)
    doctor.is_active = False
    doctor.user.is_active = False
    db.session.commit()
    return jsonify({'message': 'Doctor deactivated'}), 200


@admin_bp.route('/doctors/<int:doctor_id>/activate', methods=['PUT'])
@admin_required
def activate_doctor(doctor_id):
    doctor = Doctor.query.get_or_404(doctor_id)
    doctor.is_active = True
    doctor.user.is_active = True
    db.session.commit()
    return jsonify({'message': 'Doctor activated'}), 200


# ---- Patients ----
@admin_bp.route('/patients', methods=['GET'])
@admin_required
def get_patients():
    patients = Patient.query.all()
    return jsonify([p.to_dict() for p in patients]), 200


@admin_bp.route('/patients/<int:patient_id>', methods=['GET'])
@admin_required
def get_patient(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    return jsonify(patient.to_dict()), 200


@admin_bp.route('/patients/<int:patient_id>', methods=['PUT'])
@admin_required
def update_patient(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    data = request.get_json()
    for field in ['full_name', 'phone', 'address', 'blood_group', 'emergency_contact', 'medical_history']:
        if field in data:
            setattr(patient, field, data[field])
    db.session.commit()
    return jsonify(patient.to_dict()), 200


@admin_bp.route('/patients/<int:patient_id>/deactivate', methods=['PUT'])
@admin_required
def deactivate_patient(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    patient.is_active = False
    patient.user.is_active = False
    db.session.commit()
    return jsonify({'message': 'Patient deactivated'}), 200


@admin_bp.route('/patients/<int:patient_id>/activate', methods=['PUT'])
@admin_required
def activate_patient(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    patient.is_active = True
    patient.user.is_active = True
    db.session.commit()
    return jsonify({'message': 'Patient activated'}), 200


# ---- Appointments ----
@admin_bp.route('/appointments', methods=['GET'])
@admin_required
def get_all_appointments():
    appointments = Appointment.query.order_by(Appointment.date.desc(), Appointment.time).all()
    return jsonify([a.to_dict() for a in appointments]), 200


# ---- Search ----
@admin_bp.route('/search', methods=['GET'])
@admin_required
def search():
    q = request.args.get('q', '').strip()
    search_type = request.args.get('type', 'all')

    results = {}
    if search_type in ('all', 'doctor'):
        doctors = Doctor.query.filter(
            (Doctor.full_name.ilike(f'%{q}%')) |
            (Doctor.specialization.ilike(f'%{q}%'))
        ).all()
        results['doctors'] = [d.to_dict() for d in doctors]

    if search_type in ('all', 'patient'):
        patients = Patient.query.join(User).filter(
            (Patient.full_name.ilike(f'%{q}%')) |
            (Patient.phone.ilike(f'%{q}%')) |
            (User.email.ilike(f'%{q}%'))
        ).all()
        results['patients'] = [p.to_dict() for p in patients]

    return jsonify(results), 200
