import csv
import os
import io
from datetime import datetime, date, timedelta
from celery import shared_task


@shared_task(name='jobs.tasks.send_daily_reminders')
def send_daily_reminders():
    """Daily reminder job - sends reminders to patients with appointments today."""
    from app import create_app
    app = create_app()
    with app.app_context():
        from models.models import Appointment, Patient, User
        from flask_mail import Message
        from app import mail

        today = date.today()
        appointments = Appointment.query.filter_by(date=today, status='Booked').all()

        for appt in appointments:
            try:
                patient = appt.patient
                user = patient.user if patient else None
                if not user or not user.email:
                    continue

                # Try Google Chat Webhook
                webhook_url = app.config.get('GCHAT_WEBHOOK_URL')
                if webhook_url:
                    import requests
                    message = {
                        "text": f"🏥 *HMS Reminder*: Dear {patient.full_name}, you have an appointment with Dr. {appt.doctor.full_name} today at {appt.time}. Please visit on time."
                    }
                    try:
                        requests.post(webhook_url, json=message, timeout=5)
                    except Exception:
                        pass

                # Send email reminder
                try:
                    msg = Message(
                        subject="Hospital Appointment Reminder",
                        recipients=[user.email],
                        html=f"""
                        <h2>Appointment Reminder</h2>
                        <p>Dear <strong>{patient.full_name}</strong>,</p>
                        <p>This is a reminder that you have an appointment scheduled for <strong>today</strong>.</p>
                        <ul>
                            <li><strong>Doctor:</strong> Dr. {appt.doctor.full_name}</li>
                            <li><strong>Specialization:</strong> {appt.doctor.specialization}</li>
                            <li><strong>Time:</strong> {appt.time}</li>
                            <li><strong>Date:</strong> {appt.date.strftime('%B %d, %Y')}</li>
                        </ul>
                        <p>Please arrive 10 minutes early. Take care!</p>
                        <p>— Hospital Management System</p>
                        """
                    )
                    mail.send(msg)
                except Exception as e:
                    print(f"Email error for patient {patient.id}: {e}")

            except Exception as e:
                print(f"Reminder error for appointment {appt.id}: {e}")

        return f"Sent reminders for {len(appointments)} appointments on {today}"


@shared_task(name='jobs.tasks.send_monthly_reports')
def send_monthly_reports():
    """Monthly activity report for doctors."""
    from app import create_app
    app = create_app()
    with app.app_context():
        from models.models import Doctor, Appointment, Treatment, User
        from flask_mail import Message
        from app import mail

        # Get previous month
        today = date.today()
        first_day_this_month = today.replace(day=1)
        last_month_end = first_day_this_month - timedelta(days=1)
        last_month_start = last_month_end.replace(day=1)

        doctors = Doctor.query.filter_by(is_active=True).all()

        for doctor in doctors:
            try:
                user = doctor.user
                if not user or not user.email:
                    continue

                appointments = Appointment.query.filter(
                    Appointment.doctor_id == doctor.id,
                    Appointment.date >= last_month_start,
                    Appointment.date <= last_month_end
                ).all()

                completed = [a for a in appointments if a.status == 'Completed']
                cancelled = [a for a in appointments if a.status == 'Cancelled']

                appointment_rows = ""
                for appt in appointments:
                    treatment = appt.treatment
                    appointment_rows += f"""
                    <tr>
                        <td>{appt.date.strftime('%d %b %Y')}</td>
                        <td>{appt.time}</td>
                        <td>{appt.patient.full_name if appt.patient else 'N/A'}</td>
                        <td>{appt.status}</td>
                        <td>{treatment.diagnosis[:50] + '...' if treatment and treatment.diagnosis and len(treatment.diagnosis) > 50 else (treatment.diagnosis if treatment else '-')}</td>
                        <td>{treatment.prescription[:50] + '...' if treatment and treatment.prescription and len(treatment.prescription) > 50 else (treatment.prescription if treatment else '-')}</td>
                    </tr>
                    """

                html_report = f"""
                <!DOCTYPE html>
                <html>
                <head><style>
                    body {{ font-family: Arial, sans-serif; }}
                    table {{ width: 100%; border-collapse: collapse; }}
                    th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
                    th {{ background-color: #0d6efd; color: white; }}
                    tr:nth-child(even) {{ background-color: #f2f2f2; }}
                    .summary {{ background: #e8f4f8; padding: 15px; border-radius: 8px; margin-bottom: 20px; }}
                </style></head>
                <body>
                <h2>Monthly Activity Report — {last_month_start.strftime('%B %Y')}</h2>
                <p>Dear Dr. {doctor.full_name},</p>
                <div class="summary">
                    <h3>Summary</h3>
                    <p><strong>Total Appointments:</strong> {len(appointments)}</p>
                    <p><strong>Completed:</strong> {len(completed)}</p>
                    <p><strong>Cancelled:</strong> {len(cancelled)}</p>
                    <p><strong>Unique Patients:</strong> {len(set(a.patient_id for a in appointments))}</p>
                </div>
                <h3>Appointment Details</h3>
                <table>
                    <thead>
                        <tr>
                            <th>Date</th><th>Time</th><th>Patient</th>
                            <th>Status</th><th>Diagnosis</th><th>Prescription</th>
                        </tr>
                    </thead>
                    <tbody>{appointment_rows}</tbody>
                </table>
                <p style="margin-top:20px;color:#666;">This is an automated report from the Hospital Management System.</p>
                </body>
                </html>
                """

                msg = Message(
                    subject=f"Monthly Activity Report - {last_month_start.strftime('%B %Y')}",
                    recipients=[user.email],
                    html=html_report
                )
                mail.send(msg)

            except Exception as e:
                print(f"Monthly report error for doctor {doctor.id}: {e}")

        return f"Sent monthly reports to {len(doctors)} doctors"


@shared_task(name='jobs.tasks.export_patient_csv')
def export_patient_csv(patient_id, job_id):
    """Export patient treatment history as CSV."""
    from app import create_app
    app = create_app()
    with app.app_context():
        from models.models import Patient, Appointment, ExportJob, User
        from models import db
        from flask_mail import Message
        from app import mail
        from datetime import datetime

        job = ExportJob.query.get(job_id)
        if not job:
            return "Job not found"

        job.status = 'processing'
        db.session.commit()

        try:
            patient = Patient.query.get(patient_id)
            if not patient:
                job.status = 'failed'
                db.session.commit()
                return "Patient not found"

            appointments = Appointment.query.filter_by(patient_id=patient_id).order_by(Appointment.date.desc()).all()

            export_dir = app.config.get('EXPORT_DIR', '/tmp')
            os.makedirs(export_dir, exist_ok=True)
            filename = f"patient_{patient_id}_treatments_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            filepath = os.path.join(export_dir, filename)

            with open(filepath, 'w', newline='') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow([
                    'Patient ID', 'Patient Name', 'Consulting Doctor',
                    'Appointment Date', 'Appointment Time', 'Status',
                    'Diagnosis', 'Prescription', 'Doctor Notes', 'Next Visit'
                ])

                for appt in appointments:
                    treatment = appt.treatment
                    writer.writerow([
                        patient.id,
                        patient.full_name,
                        f"Dr. {appt.doctor.full_name}" if appt.doctor else 'N/A',
                        appt.date.isoformat(),
                        appt.time,
                        appt.status,
                        treatment.diagnosis if treatment else '',
                        treatment.prescription if treatment else '',
                        treatment.doctor_notes if treatment else '',
                        treatment.next_visit.isoformat() if treatment and treatment.next_visit else ''
                    ])

            job.status = 'completed'
            job.file_path = filename
            job.completed_at = datetime.utcnow()
            db.session.commit()

            # Send email notification
            user = patient.user
            if user and user.email:
                try:
                    msg = Message(
                        subject="Your Treatment History Export is Ready",
                        recipients=[user.email],
                        html=f"""
                        <h2>Export Complete</h2>
                        <p>Dear {patient.full_name},</p>
                        <p>Your treatment history export has been completed successfully.</p>
                        <p>Please login to the Hospital Management System to download your CSV file.</p>
                        <p>File: <strong>{filename}</strong></p>
                        <p>— Hospital Management System</p>
                        """
                    )
                    mail.send(msg)
                except Exception as e:
                    print(f"Email error: {e}")

            return f"Export completed: {filename}"

        except Exception as e:
            job.status = 'failed'
            db.session.commit()
            return f"Export failed: {str(e)}"
