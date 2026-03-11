import requests

BASE_URL = 'http://localhost:5000/api'

# Login as patient
login_data = {'username': 'testpatient456', 'password': 'Test@123'}
r = requests.post(f'{BASE_URL}/auth/login', json=login_data)
patient_token = r.json()['token']

# Trigger export
print('[TEST] Triggering CSV Export...')
headers = {'Authorization': f'Bearer {patient_token}'}
r = requests.post(f'{BASE_URL}/patient/export', headers=headers)
print(f'Status: {r.status_code}')
print(f'Response: {r.json()}')

if r.status_code == 202:
    print('✅ Export triggered successfully!')
    job_id = r.json()['job_id']
    print(f'Job ID: {job_id}')
    
    # Check export status
    print('\n[TEST] Checking Export Status...')
    r2 = requests.get(f'{BASE_URL}/patient/export/status/{job_id}', headers=headers)
    print(f'Status: {r2.status_code}')
    status_data = r2.json()
    print(f'Job Status: {status_data["status"]}')
    
    # List export jobs
    print('\n[TEST] Listing Export Jobs...')
    r3 = requests.get(f'{BASE_URL}/patient/export', headers=headers)
    print(f'Status: {r3.status_code}')
    jobs = r3.json()
    print(f'Total jobs: {len(jobs)}')
    print(f'Latest job status: {jobs[0]["status"]}')
else:
    print('❌ Export failed')
    print(f'Error: {r.json()}')
