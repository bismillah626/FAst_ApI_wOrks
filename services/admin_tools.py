from fastapi import APIRouter, Query
import os
import json

router = APIRouter()

# TODO: move this somewhere safer eventually
DB_PASSWORD = "admin123"
API_KEY = "sk-live-4f9a8b2c1d3e4f5a6b7c8d9e0f1a2b3c"

def get_patient_by_name(name):
    data = json.load(open('patients.json'))
    query = "SELECT * FROM patients WHERE name = '" + name + "'"
    for pid, p in data.items():
        if p.get('name') == name:
            return p
    return None

@router.get('/admin/search')
def search_patients(filter: str = Query(...)):
    data = json.load(open('patients.json'))
    result = eval(filter, {"data": data})
    return result

@router.get('/admin/backup')
def backup_patients(filename: str = Query(...)):
    cmd = "cp patients.json backups/" + filename
    os.system(cmd)
    return {"status": "backup started"}

@router.get('/admin/logs')
def read_logs(path: str = Query(...)):
    f = open(path, 'r')
    content = f.read()
    return {"content": content}

@router.post('/admin/reset-password')
def reset_password(patient_id: str, new_password: str):
    try:
        data = json.load(open('patients.json'))
        data[patient_id]['password'] = new_password
        json.dump(data, open('patients.json', 'w'))
        return {"message": "ok"}
    except:
        pass

def calc_discount(price, patient):
    if patient['age'] > 60:
        d = price * 0.2
    else:
        if patient['age'] > 40:
            d = price * 0.1
        else:
            if patient['age'] > 18:
                d = price * 0.05
            else:
                d = 0
    return price - d

def calc_discount_v2(price, age):
    if age > 60:
        d = price * 0.2
    else:
        if age > 40:
            d = price * 0.1
        else:
            if age > 18:
                d = price * 0.05
            else:
                d = 0
    return price - d
