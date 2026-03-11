from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import date, datetime, timedelta
from models import db
from models.models import Doctor, Appointment, Treatment, DoctorAvailability, Patient
from functools import wraps
from routes.auth import get_current_doctor

doctor_bp = Blueprint('doctor', __name__)


def doctor_required(fn):
    @wraps(fn)
    @jwt_required()
    def wrapper(*args, **kwargs):
        doctor = get_current_doctor()
        if not doctor:
            return jsonify({'error': 'Doctor access required'}), 403
        return fn(*args, **kwargs)
    return wrapper


@doctor_bp.route('/dashboard', methods=['GET'])
@doctor_required
def dashboard():
    doctor = get_current_doctor()
    if not doctor:
        return jsonify({'error': 'Doctor profile not found'}), 404

    today = date.today()
    week_end = today + timedelta(days=7)

    today_appointments = Appointment.query.filter_by(
        doctor_id=doctor.id, date=today
    ).filter(Appointment.status != 'Cancelled').order_by(Appointment.time).all()

    week_appointments = Appointment.query.filter(
        Appointment.doctor_id == doctor.id,
        Appointment.date >= today,
        Appointment.date <= week_end
    ).filter(Appointment.status != 'Cancelled').order_by(Appointment.date, Appointment.time).all()

    patient_ids = list(set(a.patient_id for a in week_appointments))
    patients = Patient.query.filter(Patient.id.in_(patient_ids)).all()

    return jsonify({
        'doctor': doctor.to_dict(),
        'today_appointments': [a.to_dict() for a in today_appointments],
        'week_appointments': [a.to_dict() for a in week_appointments],
        'patients': [p.to_dict() for p in patients],
        'stats': {
            'today_count': len(today_appointments),
            'week_count': len(week_appointments),
            'total_patients': len(patients)
        }
    }), 200


@doctor_bp.route('/appointments', methods=['GET'])
@doctor_required
def get_appointments():
    doctor = get_current_doctor()
    status = request.args.get('status')
    query = Appointment.query.filter_by(doctor_id=doctor.id)
    if status:
        query = query.filter_by(status=status)
    appointments = query.order_by(Appointment.date.desc(), Appointment.time).all()
    return jsonify([a.to_dict() for a in appointments]), 200


@doctor_bp.route('/appointments/<int:appt_id>/complete', methods=['PUT'])
@doctor_required
def complete_appointment(appt_id):
    doctor = get_current_doctor()
    appt = Appointment.query.filter_by(id=appt_id, doctor_id=doctor.id).first_or_404()

    data = request.get_json()
    if not data.get('diagnosis'):
        return jsonify({'error': 'Diagnosis is required'}), 400

    appt.status = 'Completed'
    appt.updated_at = datetime.utcnow()

    if appt.treatment:
        appt.treatment.diagnosis = data['diagnosis']
        appt.treatment.prescription = data.get('prescription', '')
        appt.treatment.doctor_notes = data.get('doctor_notes', '')
        if data.get('next_visit'):
            appt.treatment.next_visit = datetime.strptime(data['next_visit'], '%Y-%m-%d').date()
    else:
        next_visit = None
        if data.get('next_visit'):
            next_visit = datetime.strptime(data['next_visit'], '%Y-%m-%d').date()
        treatment = Treatment(
            appointment_id=appt.id,
            diagnosis=data['diagnosis'],
            prescription=data.get('prescription', ''),
            doctor_notes=data.get('doctor_notes', ''),
            next_visit=next_visit
        )
        db.session.add(treatment)

    db.session.commit()
    return jsonify(appt.to_dict()), 200


@doctor_bp.route('/appointments/<int:appt_id>/cancel', methods=['PUT'])
@doctor_required
def cancel_appointment(appt_id):
    doctor = get_current_doctor()
    appt = Appointment.query.filter_by(id=appt_id, doctor_id=doctor.id).first_or_404()
    appt.status = 'Cancelled'
    appt.updated_at = datetime.utcnow()
    db.session.commit()
    return jsonify(appt.to_dict()), 200


@doctor_bp.route('/patients', methods=['GET'])
@doctor_required
def get_patients():
    doctor = get_current_doctor()
    patient_ids = db.session.query(Appointment.patient_id).filter_by(doctor_id=doctor.id).distinct()
    patients = Patient.query.filter(Patient.id.in_(patient_ids)).all()
    return jsonify([p.to_dict() for p in patients]), 200


@doctor_bp.route('/patients/<int:patient_id>/history', methods=['GET'])
@doctor_required
def patient_history(patient_id):
    doctor = get_current_doctor()
    appointments = Appointment.query.filter_by(
        doctor_id=doctor.id, patient_id=patient_id
    ).order_by(Appointment.date.desc()).all()
    patient = Patient.query.get_or_404(patient_id)
    return jsonify({
        'patient': patient.to_dict(),
        'appointments': [a.to_dict() for a in appointments]
    }), 200


@doctor_bp.route('/availability', methods=['GET'])
@doctor_required
def get_availability():
    doctor = get_current_doctor()
    today = date.today()
    week_end = today + timedelta(days=7)
    avails = DoctorAvailability.query.filter(
        DoctorAvailability.doctor_id == doctor.id,
        DoctorAvailability.date >= today,
        DoctorAvailability.date <= week_end
    ).all()
    return jsonify([a.to_dict() for a in avails]), 200


@doctor_bp.route('/availability', methods=['POST'])
@doctor_required
def set_availability():
    doctor = get_current_doctor()
    data = request.get_json()
    required = ['date', 'start_time', 'end_time']
    for f in required:
        if not data.get(f):
            return jsonify({'error': f'{f} is required'}), 400

    avail_date = datetime.strptime(data['date'], '%Y-%m-%d').date()
    existing = DoctorAvailability.query.filter_by(doctor_id=doctor.id, date=avail_date).first()
    if existing:
        existing.start_time = data['start_time']
        existing.end_time = data['end_time']
        existing.max_appointments = data.get('max_appointments', 10)
        existing.is_available = data.get('is_available', True)
        db.session.commit()
        return jsonify(existing.to_dict()), 200

    avail = DoctorAvailability(
        doctor_id=doctor.id,
        date=avail_date,
        start_time=data['start_time'],
        end_time=data['end_time'],
        max_appointments=data.get('max_appointments', 10),
        is_available=data.get('is_available', True)
    )
    db.session.add(avail)
    db.session.commit()
    return jsonify(avail.to_dict()), 201


@doctor_bp.route('/availability/<int:avail_id>', methods=['DELETE'])
@doctor_required
def delete_availability(avail_id):
    doctor = get_current_doctor()
    avail = DoctorAvailability.query.filter_by(id=avail_id, doctor_id=doctor.id).first_or_404()
    db.session.delete(avail)
    db.session.commit()
    return jsonify({'message': 'Availability removed'}), 200


@doctor_bp.route('/profile', methods=['PUT'])
@doctor_required
def update_profile():
    doctor = get_current_doctor()
    data = request.get_json()
    for field in ['full_name', 'specialization', 'qualification', 'experience_years', 'phone', 'bio']:
        if field in data:
            setattr(doctor, field, data[field])
    db.session.commit()
    return jsonify(doctor.to_dict()), 200
