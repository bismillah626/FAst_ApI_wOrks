from fastapi import FastAPI,Path,HTTPException,Query 
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, computed_field
from typing import Annotated, Literal, Optional
import json
app = FastAPI()

class Patient(BaseModel):
    id:Annotated[str,Field(...,description='Id of the patient', examples = ['P001'])]
    name:Annotated[str,Field(...,description='Name of the patient')]
    city: Annotated[str, Field(..., description='City where the patient is living')]
    age: Annotated[int, Field(..., gt=0, lt=120, description='Age of the patient')]
    gender: Annotated[Literal['male', 'female', 'others'], Field(..., description='Gender of the patient')]
    height: Annotated[float, Field(..., gt=0, description='Height of the patient in mtrs')]
    weight: Annotated[float, Field(..., gt=0, description='Weight of the patient in kgs')]
    @computed_field
    @property
    def bmi(self)->float:
        bmi = round(self.weight/(self.height**2),2)
        return bmi
    @computed_field
    @property
    def verdict(self)->str:
        if self.bmi < 18.5:
            return 'Underweight'
        elif self.bmi < 25.0:
            return 'Normal'
        elif self.bmi < 30.0:
            return 'Overweight'
        else:
            return 'Obese'
#declaring another class for updating the info given by the doc 
#for which redeclaration is done cause fi will not be ther id won't be changed it will
#help just for mapping
class PatientUpdate(BaseModel):
    name: Annotated[Optional[str], Field(default=None)]
    city: Annotated[Optional[str], Field(default=None)]
    age: Annotated[Optional[int], Field(default=None, gt=0)]
    gender: Annotated[Optional[Literal['male', 'female', 'others']], Field(default=None)]
    height: Annotated[Optional[float], Field(default=None, gt=0)]
    weight: Annotated[Optional[float], Field(default=None, gt=0)]
def load_data():
    try:
        with open('patients.json', 'r') as f:
            data = json.load(f)
        return data
    except FileNotFoundError:
        return {} # Returns an empty dict if the file doesn't exist yet
def save_data(data):
    with open('patients.json','w') as f:
        json.dump(data,f)

@app.get('/')
def root():
    return{"message":"Welcome to HELL"}
@app.get('/view')
def view():
    data = load_data()
    return data
@app.get('/patient/{patient_id}')
def view_patient(patient_id:str = 
Path(...,description = 'ID of patients in DB',example = 'P001')):
        data = load_data()
        if patient_id in data:
            return data[patient_id]
        raise HTTPException(status_code=404,detail='Patient not found')
@app.get('/sort')
def sort_patients(sort_by: str= Query(...,description='sort on the basis of height,weight or bmi'), order: str = Query('asc',description='sort in ascending order')):
    
    valid_params = ['height','weight','bmi']
    if sort_by not in valid_params:
        raise HTTPException(status_code = 400, detail=f'Invalid field select from {valid_params}')
    if order not in ['asc','dsc']:
        raise HTTPException(status_code=400, detail=f'Invalid order chosse between asc and dsc')
    data = load_data()
    sort_order = True if order == 'dsc' else False
    sorted_data = sorted(data.values(),key = lambda x:x.get(sort_by,0),reverse = sort_order)
    return sorted_data  
#To create a new  patient
@app.post('/create')
def create_patient(patient:Patient):
    #load existing data
    data = load_data()
    #check if patient already existing
    if patient.id in data:
        raise HTTPException(status_code=400 ,detail='Patient already exists')
    #new patient add to db
    data[patient.id] = patient.model_dump(exclude=['id'])

    #save data into json_file
    save_data(data)

    return JSONResponse(status_code=201,content ={'message':'Patient created successfully'})
@app.put('/edit/{patient_id}')
def update_patient(patient_id:str, patient_update: PatientUpdate):
    data = load_data()
    if patient_id not in data:
        raise HTTPException(status_code=404, detail='Patient not found')
    existing_patient_info = data[patient_id]
    updated_patient_info = patient_update.model_dump(exclude_unset = True)
    for key, value in updated_patient_info.items():
        existing_patient_info[key] = value
    #existing patient info-> pydantic obj->updated bmi + verdict
    existing_patient_info['id'] = patient_id
    patient_pydantic_obj = Patient(**existing_patient_info)
    #pydanticobj -> dict
    existing_patient_info = patient_pydantic_obj.model_dump(exclude='id')
    #add this dict to data
    data[patient_id]=existing_patient_info
    #save data
    save_data(data)
    return JSONResponse(status_code=200, content = 'Patient updated successfully')
@app.delete('/delete/{patient_id}')
def del_patient(patient_id:str):
    data = load_data()    
    if patient_id not in data:
        raise HTTPException(status_code=404,detail='Patient not found')
    del data[patient_id]
    save_data(data)
    return JSONResponse(status_code = 200, content='Deleted patient successfully') 

