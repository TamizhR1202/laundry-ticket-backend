import random
otp_store = {}

def create_otp(login_id):
    code = random.randint(100000, 999999)
    otp_store[login_id] = str(code)
    return str(code)

def verify_otp(login_id, code):
    real = otp_store.get(login_id)
    if real and real == code:
        del otp_store[login_id]
        return True
    return False
 
