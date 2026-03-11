import requests

print('=' * 70)
print('HOSPITAL MANAGEMENT SYSTEM - FINAL VERIFICATION TEST')
print('=' * 70)

BASE_URL = 'http://localhost:5000/api'
test_results = []

def test(name, condition):
    status = '[PASS]' if condition else '[FAIL]'
    test_results.append(condition)
    print(f'{status} {name}')

# 1. Health Check
try:
    r = requests.get(f'{BASE_URL}/health')
    test('API Health Check', r.status_code == 200)
except Exception as e:
    test('API Health Check', False)

# 2. Admin Login
try:
    r = requests.post(f'{BASE_URL}/auth/login', json={'username': 'admin', 'password': 'Admin@123'})
    admin_token = r.json().get('token')
    test('Admin Login', r.status_code == 200 and admin_token)
except Exception as e:
    test('Admin Login', False)

# 3. Admin Dashboard
try:
    headers = {'Authorization': f'Bearer {admin_token}'}
    r = requests.get(f'{BASE_URL}/admin/dashboard', headers=headers)
    test('Admin Dashboard', r.status_code == 200)
except Exception as e:
    test('Admin Dashboard', False)

# 4. Get All Doctors
try:
    headers = {'Authorization': f'Bearer {admin_token}'}
    r = requests.get(f'{BASE_URL}/admin/doctors', headers=headers)
    test('Get All Doctors', r.status_code == 200)
except Exception as e:
    test('Get All Doctors', False)

# 5. Patient Registration
try:
    r = requests.post(f'{BASE_URL}/auth/register', json={
        'username': 'finaltest123',
        'email': 'finaltest@hospital.com',
        'password': 'Test@123',
        'full_name': 'Final Test Patient',
        'phone': '9999999999'
    })
    patient_token = r.json().get('token')
    test('Patient Registration', r.status_code == 201 and patient_token)
except Exception as e:
    test('Patient Registration', False)

# 6. Patient Login
try:
    r = requests.post(f'{BASE_URL}/auth/login', json={'username': 'finaltest123', 'password': 'Test@123'})
    patient_token = r.json().get('token')
    test('Patient Login', r.status_code == 200 and patient_token)
except Exception as e:
    test('Patient Login', False)

# 7. Get Doctors (Patient)
try:
    headers = {'Authorization': f'Bearer {patient_token}'}
    r = requests.get(f'{BASE_URL}/patient/doctors', headers=headers)
    test('Get Available Doctors', r.status_code == 200)
except Exception as e:
    test('Get Available Doctors', False)

# 8. Add Doctor (Admin)
try:
    headers = {'Authorization': f'Bearer {admin_token}'}
    r = requests.post(f'{BASE_URL}/admin/doctors', headers=headers, json={
        'username': 'finaltest_doc',
        'email': 'finaltest_doc@hospital.com',
        'password': 'Doc@123',
        'full_name': 'Dr. Final Test',
        'specialization': 'Cardiology',
        'qualification': 'MD',
        'phone': '8888888888'
    })
    test_doctor_id = r.json().get('id')
    test('Add Doctor', r.status_code == 201 and test_doctor_id)
except Exception as e:
    test('Add Doctor', False)

# 9. Doctor Login
try:
    r = requests.post(f'{BASE_URL}/auth/login', json={'username': 'finaltest_doc', 'password': 'Doc@123'})
    doctor_token = r.json().get('token')
    test('Doctor Login', r.status_code == 200 and doctor_token)
except Exception as e:
    test('Doctor Login', False)

# 10. Set Availability (Doctor)
try:
    from datetime import datetime, timedelta
    headers = {'Authorization': f'Bearer {doctor_token}'}
    tomorrow = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
    r = requests.post(f'{BASE_URL}/doctor/availability', headers=headers, json={
        'date': tomorrow,
        'start_time': '09:00',
        'end_time': '17:00',
        'max_appointments': 10
    })
    test('Set Doctor Availability', r.status_code == 201)
except Exception as e:
    test('Set Doctor Availability', False)

# 11. Get Slots
try:
    headers = {'Authorization': f'Bearer {patient_token}'}
    tomorrow = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
    r = requests.get(f'{BASE_URL}/patient/doctors/{test_doctor_id}/slots?date={tomorrow}', headers=headers)
    test('Get Doctor Slots', r.status_code == 200 and len(r.json().get('slots', [])) > 0)
except Exception as e:
    test('Get Doctor Slots', False)

# 12. Book Appointment
try:
    headers = {'Authorization': f'Bearer {patient_token}'}
    tomorrow = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
    r = requests.post(f'{BASE_URL}/patient/appointments', headers=headers, json={
        'doctor_id': test_doctor_id,
        'date': tomorrow,
        'time': '10:00',
        'reason': 'Final Test'
    })
    appointment_id = r.json().get('id')
    test('Book Appointment', r.status_code == 201 and appointment_id)
except Exception as e:
    test('Book Appointment', False)

# 13. View Patient Appointments
try:
    headers = {'Authorization': f'Bearer {patient_token}'}
    r = requests.get(f'{BASE_URL}/patient/appointments', headers=headers)
    test('View Patient Appointments', r.status_code == 200)
except Exception as e:
    test('View Patient Appointments', False)

# 14. View Doctor Appointments
try:
    headers = {'Authorization': f'Bearer {doctor_token}'}
    r = requests.get(f'{BASE_URL}/doctor/appointments', headers=headers)
    test('View Doctor Appointments', r.status_code == 200)
except Exception as e:
    test('View Doctor Appointments', False)

# 15. Complete Appointment
try:
    headers = {'Authorization': f'Bearer {doctor_token}'}
    r = requests.put(f'{BASE_URL}/doctor/appointments/{appointment_id}/complete', headers=headers, json={
        'diagnosis': 'Test diagnosis',
        'prescription': 'Test prescription',
        'notes': 'Test notes'
    })
    test('Complete Appointment', r.status_code == 200)
except Exception as e:
    test('Complete Appointment', False)

# 16. View Treatment History
try:
    headers = {'Authorization': f'Bearer {patient_token}'}
    r = requests.get(f'{BASE_URL}/patient/history', headers=headers)
    test('View Treatment History', r.status_code == 200)
except Exception as e:
    test('View Treatment History', False)

# 17. Trigger CSV Export
try:
    headers = {'Authorization': f'Bearer {patient_token}'}
    r = requests.post(f'{BASE_URL}/patient/export', headers=headers)
    job_id = r.json().get('job_id')
    test('Trigger CSV Export', r.status_code == 202 and job_id)
except Exception as e:
    test('Trigger CSV Export', False)

# 18. Check Export Status
try:
    headers = {'Authorization': f'Bearer {patient_token}'}
    r = requests.get(f'{BASE_URL}/patient/export/status/{job_id}', headers=headers)
    test('Check Export Status', r.status_code == 200)
except Exception as e:
    test('Check Export Status', False)

# 19. List Export Jobs
try:
    headers = {'Authorization': f'Bearer {patient_token}'}
    r = requests.get(f'{BASE_URL}/patient/export', headers=headers)
    test('List Export Jobs', r.status_code == 200)
except Exception as e:
    test('List Export Jobs', False)

# 20. Unauthorized Access
try:
    r = requests.get(f'{BASE_URL}/admin/dashboard')
    test('Unauthorized Access Blocked', r.status_code == 401)
except Exception as e:
    test('Unauthorized Access Blocked', False)

# 21. Role-Based Access Control
try:
    headers = {'Authorization': f'Bearer {patient_token}'}
    r = requests.get(f'{BASE_URL}/doctor/appointments', headers=headers)
    test('Role-Based Access Control', r.status_code == 403)
except Exception as e:
    test('Role-Based Access Control', False)

# 22. Search Doctors
try:
    headers = {'Authorization': f'Bearer {admin_token}'}
    r = requests.get(f'{BASE_URL}/admin/search?query=Final&type=doctor', headers=headers)
    test('Search Doctors', r.status_code == 200)
except Exception as e:
    test('Search Doctors', False)

# 23. Search Patients
try:
    headers = {'Authorization': f'Bearer {admin_token}'}
    r = requests.get(f'{BASE_URL}/admin/search?query=final&type=patient', headers=headers)
    test('Search Patients', r.status_code == 200)
except Exception as e:
    test('Search Patients', False)

# Print summary
print('\n' + '=' * 70)
passed = sum(test_results)
total = len(test_results)
print(f'TEST RESULTS: {passed}/{total} PASSED ({int(passed/total*100)}%)')
print('=' * 70)

if passed == total:
    print('\n[SUCCESS] All tests passed! Hospital Management System is fully operational.')
elif passed >= total - 2:
    print(f'\n[SUCCESS] {passed}/{total} tests passed. System is functional.')
else:
    print(f'\n[WARNING] {passed}/{total} tests passed. Some features need attention.')
