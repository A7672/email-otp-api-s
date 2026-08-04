from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

print('SEND')
res = client.post('/api/otp/send', json={'email':'test@example.com'})
print(res.status_code, res.json())
if res.status_code != 201:
    raise SystemExit('send failed')
sid = res.json().get('session_id')
otp = res.json().get('otp')

print('VERIFY correct')
res2 = client.post('/api/otp/verify', json={'session_id': sid, 'otp': otp})
print(res2.status_code, res2.json())

print('RESEND before verify should be 429 if cooldown active')
res3 = client.post('/api/otp/resend', json={'session_id': sid})
print(res3.status_code, res3.json())

print('VERIFY invalid session')
res4 = client.post('/api/otp/verify', json={'session_id': 'bad-session', 'otp': '000000'})
print(res4.status_code, res4.json())

print('RESEND invalid session')
res5 = client.post('/api/otp/resend', json={'session_id': 'bad-session'})
print(res5.status_code, res5.json())

