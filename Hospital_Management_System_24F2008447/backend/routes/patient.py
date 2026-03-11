from flask import Blueprint, request, jsonify, send_from_directory, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import date, datetime, timedelta
from models import db
from models.models import Patient, Doctor, Appointment, DoctorAvailability, Department, ExportJob
from functools import wraps
from routes.auth import get_current_patient

patient_bp = Blueprint('patient', __name__)


def patient_required(fn):
    @wraps(fn)
    @jwt_required()
    def wrapper(*args, **kwargs):
        patient = get_current_patient()
        if not patient:
            return jsonify({'error': 'Patient access required'}), 403
        return fn(*args, **kwargs)
    return wrapper


@patient_bp.route('/dashboard', methods=['GET'])
@patient_required
def dashboard():
    patient = get_current_patient()
    if not patient:
        return jsonify({'error': 'Patient profile not found'}), 404

    today = date.today()
    upcoming = Appointment.query.filter(
        Appointment.patient_id == patient.id,
        Appointment.date >= today,
        Appointment.status == 'Booked'
    ).order_by(Appointment.date, Appointment.time).all()

    past = Appointment.query.filter(
        Appointment.patient_id == patient.id,
        Appointment.status == 'Completed'
    ).order_by(Appointment.date.desc()).all()

    departments = Department.query.all()

    return jsonify({
        'patient': patient.to_dict(),
        'upcoming_appointments': [a.to_dict() for a in upcoming],
        'past_appointments': [a.to_dict() for a in past],
        'departments': [d.to_dict() for d in departments]
    }), 200


@patient_bp.route('/profile', methods=['PUT'])
@patient_required
def update_profile():
    patient = get_current_patient()
    data = request.get_json()
    for field in ['full_name', 'phone', 'address', 'blood_group', 'emergency_contact', 'medical_history', 'gender']:
        if field in data:
            setattr(patient, field, data[field])
    if data.get('date_of_birth'):
        patient.date_of_birth = datetime.strptime(data['date_of_birth'], '%Y-%m-%d').date()
    db.session.commit()
    return jsonify(patient.to_dict()), 200


@patient_bp.route('/doctors', methods=['GET'])
@patient_required
def search_doctors():
    specialization = request.args.get('specialization', '')
    name = request.args.get('name', '')
    today = date.today()
    week_end = today + timedelta(days=7)

    query = Doctor.query.filter_by(is_active=True)
    if specialization:
        query = query.filter(Doctor.specialization.ilike(f'%{specialization}%'))
    if name:
        query = query.filter(Doctor.full_name.ilike(f'%{name}%'))

    doctors = query.all()
    result = []
    for doctor in doctors:
        doc_dict = doctor.to_dict()
        # Get availability for next 7 days
        avails = DoctorAvailability.query.filter(
            DoctorAvailability.doctor_id == doctor.id,
            DoctorAvailability.date >= today,
            DoctorAvailability.date <= week_end,
            DoctorAvailability.is_available == True
        ).all()
        doc_dict['availability'] = [a.to_dict() for a in avails]
        result.append(doc_dict)

    return jsonify(result), 200


@patient_bp.route('/doctors/<int:doctor_id>/slots', methods=['GET'])
@patient_required
def get_doctor_slots(doctor_id):
    date_str = request.args.get('date')
    if not date_str:
        return jsonify({'error': 'Date required'}), 400

    slot_date = datetime.strptime(date_str, '%Y-%m-%d').date()
    avail = DoctorAvailability.query.filter_by(
        doctor_id=doctor_id, date=slot_date, is_available=True
    ).first()

    if not avail:
        return jsonify({'slots': [], 'availability': None}), 200

    # Generate time slots (30 min intervals)
    booked_times = [a.time for a in Appointment.query.filter_by(
        doctor_id=doctor_id, date=slot_date
    ).filter(Appointment.status != 'Cancelled').all()]

    start_h, start_m = map(int, avail.start_time.split(':'))
    end_h, end_m = map(int, avail.end_time.split(':'))
    slots = []
    current = datetime.now().replace(hour=start_h, minute=start_m, second=0, microsecond=0)
    end = datetime.now().replace(hour=end_h, minute=end_m, second=0, microsecond=0)

    while current < end:
        time_str = current.strftime('%H:%M')
        slots.append({
            'time': time_str,
            'available': time_str not in booked_times
        })
        current += timedelta(minutes=30)

    return jsonify({'slots': slots, 'availability': avail.to_dict()}), 200


@patient_bp.route('/appointments', methods=['GET'])
@patient_required
def get_appointments():
    patient = get_current_patient()
    appointments = Appointment.query.filter_by(patient_id=patient.id).order_by(
        Appointment.date.desc(), Appointment.time
    ).all()
    return jsonify([a.to_dict() for a in appointments]), 200


@patient_bp.route('/appointments', methods=['POST'])
@patient_required
def book_appointment():
    patient = get_current_patient()
    data = request.get_json()
    required = ['doctor_id', 'date', 'time']
    for f in required:
        if not data.get(f):
            return jsonify({'error': f'{f} is required'}), 400

    appt_date = datetime.strptime(data['date'], '%Y-%m-%d').date()
    if appt_date < date.today():
        return jsonify({'error': 'Cannot book past dates'}), 400

    # Check if booking for today and time has passed
    if appt_date == date.today():
        current_time = datetime.now().strftime('%H:%M')
        if data['time'] <= current_time:
            return jsonify({'error': 'Cannot book past time slots for today'}), 400

    # Check for conflicting appointment
    existing = Appointment.query.filter_by(
        doctor_id=data['doctor_id'], date=appt_date, time=data['time']
    ).filter(Appointment.status != 'Cancelled').first()
    if existing:
        return jsonify({'error': 'This slot is already booked'}), 409

    # Check doctor availability
    avail = DoctorAvailability.query.filter_by(
        doctor_id=data['doctor_id'], date=appt_date, is_available=True
    ).first()
    if not avail:
        return jsonify({'error': 'Doctor is not available on this date'}), 400

    # Check max appointments limit
    current_appointments = Appointment.query.filter_by(
        doctor_id=data['doctor_id'], date=appt_date
    ).filter(Appointment.status != 'Cancelled').count()
    if current_appointments >= avail.max_appointments:
        return jsonify({'error': 'Doctor has reached maximum appointments for this date'}), 409

    appt = Appointment(
        patient_id=patient.id,
        doctor_id=data['doctor_id'],
        date=appt_date,
        time=data['time'],
        reason=data.get('reason', ''),
        status='Booked'
    )
    db.session.add(appt)
    db.session.commit()
    return jsonify(appt.to_dict()), 201


@patient_bp.route('/appointments/<int:appt_id>', methods=['PUT'])
@patient_required
def reschedule_appointment(appt_id):
    patient = get_current_patient()
    appt = Appointment.query.filter_by(id=appt_id, patient_id=patient.id).first_or_404()

    if appt.status != 'Booked':
        return jsonify({'error': 'Only booked appointments can be rescheduled'}), 400

    data = request.get_json()
    new_date = datetime.strptime(data['date'], '%Y-%m-%d').date() if data.get('date') else appt.date
    new_time = data.get('time', appt.time)

    # Check conflict
    conflict = Appointment.query.filter_by(
        doctor_id=appt.doctor_id, date=new_date, time=new_time
    ).filter(Appointment.status != 'Cancelled', Appointment.id != appt_id).first()
    if conflict:
        return jsonify({'error': 'This slot is already booked'}), 409

    appt.date = new_date
    appt.time = new_time
    appt.updated_at = datetime.utcnow()
    db.session.commit()
    return jsonify(appt.to_dict()), 200


@patient_bp.route('/appointments/<int:appt_id>/cancel', methods=['PUT'])
@patient_required
def cancel_appointment(appt_id):
    patient = get_current_patient()
    appt = Appointment.query.filter_by(id=appt_id, patient_id=patient.id).first_or_404()
    if appt.status != 'Booked':
        return jsonify({'error': 'Only booked appointments can be cancelled'}), 400
    appt.status = 'Cancelled'
    appt.updated_at = datetime.utcnow()
    db.session.commit()
    return jsonify(appt.to_dict()), 200


@patient_bp.route('/history', methods=['GET'])
@patient_required
def treatment_history():
    patient = get_current_patient()
    appointments = Appointment.query.filter_by(
        patient_id=patient.id, status='Completed'
    ).order_by(Appointment.date.desc()).all()
    return jsonify([a.to_dict() for a in appointments]), 200


@patient_bp.route('/export', methods=['GET'])
@patient_required
def list_export_jobs():
    patient = get_current_patient()
    jobs = ExportJob.query.filter_by(patient_id=patient.id).order_by(ExportJob.created_at.desc()).all()
    return jsonify([job.to_dict() for job in jobs]), 200


@patient_bp.route('/export', methods=['POST'])
@patient_required
def trigger_export():
    from jobs.tasks import export_patient_csv
    patient = get_current_patient()

    job = ExportJob(patient_id=patient.id, status='pending')
    db.session.add(job)
    db.session.commit()

    try:
        # Try to run async job with Celery
        export_patient_csv.delay(patient.id, job.id)
    except Exception as e:
        # If Celery is not available, run synchronously
        try:
            export_patient_csv(patient.id, job.id)
        except Exception as task_error:
            job.status = 'failed'
            db.session.commit()
            return jsonify({'error': 'Export failed', 'message': str(task_error)}), 500

    return jsonify({'message': 'Export started', 'job_id': job.id}), 202


@patient_bp.route('/export/status/<int:job_id>', methods=['GET'])
@patient_required
def export_status(job_id):
    patient = get_current_patient()
    job = ExportJob.query.filter_by(id=job_id, patient_id=patient.id).first_or_404()
    return jsonify(job.to_dict()), 200


@patient_bp.route('/export/download/<int:job_id>', methods=['GET'])
@patient_required
def download_export(job_id):
    patient = get_current_patient()
    job = ExportJob.query.filter_by(id=job_id, patient_id=patient.id, status='completed').first_or_404()
    export_dir = current_app.config.get('EXPORT_DIR', '/tmp')
    return send_from_directory(export_dir, job.file_path, as_attachment=True)


@patient_bp.route('/departments', methods=['GET'])
@patient_required
def get_departments():
    from models.models import Department
    depts = Department.query.all()
    return jsonify([d.to_dict() for d in depts]), 200
