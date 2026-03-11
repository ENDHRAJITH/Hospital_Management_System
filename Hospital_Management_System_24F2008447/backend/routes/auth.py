from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from models import db
from models.models import User, Patient, Doctor

auth_bp = Blueprint('auth', __name__)


def get_current_user():
    user_id = int(get_jwt_identity())
    return User.query.get(user_id)


def get_current_patient():
    user = get_current_user()
    if user.role != 'patient':
        return None
    return user.patient_profile


def get_current_doctor():
    user = get_current_user()
    if user.role != 'doctor':
        return None
    return user.doctor_profile


@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    required = ['username', 'email', 'password', 'full_name']
    for field in required:
        if not data.get(field):
            return jsonify({'error': f'{field} is required'}), 400

    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': 'Username already exists'}), 409
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already exists'}), 409

    user = User(username=data['username'], email=data['email'], role='patient')
    user.set_password(data['password'])
    db.session.add(user)
    db.session.flush()

    patient = Patient(
        user_id=user.id,
        full_name=data['full_name'],
        phone=data.get('phone', ''),
        gender=data.get('gender', ''),
        blood_group=data.get('blood_group', '')
    )
    db.session.add(patient)
    db.session.commit()

    token = create_access_token(identity=str(user.id))
    return jsonify({
        'message': 'Registration successful',
        'token': token,
        'user': user.to_dict(),
        'profile': patient.to_dict()
    }), 201


@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    if not data.get('username') or not data.get('password'):
        return jsonify({'error': 'Username and password required'}), 400

    user = User.query.filter_by(username=data['username']).first()
    if not user or not user.check_password(data['password']):
        return jsonify({'error': 'Invalid credentials'}), 401
    if not user.is_active:
        return jsonify({'error': 'Account is deactivated'}), 403

    token = create_access_token(identity=str(user.id))

    profile = None
    if user.role == 'patient' and user.patient_profile:
        profile = user.patient_profile.to_dict()
    elif user.role == 'doctor' and user.doctor_profile:
        profile = user.doctor_profile.to_dict()

    return jsonify({
        'token': token,
        'user': user.to_dict(),
        'profile': profile
    }), 200


@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def me():
    identity = get_jwt_identity()
    user = User.query.get(identity['id'])
    if not user:
        return jsonify({'error': 'User not found'}), 404

    profile = None
    if user.role == 'patient' and user.patient_profile:
        profile = user.patient_profile.to_dict()
    elif user.role == 'doctor' and user.doctor_profile:
        profile = user.doctor_profile.to_dict()

    return jsonify({'user': user.to_dict(), 'profile': profile}), 200
