from pydantic import BaseModel, EmailStr, AnyUrl, Field, model_validator, field_validator, computed_field
from typing import List, Dict, Optional, Annotated

class Patient(BaseModel):
    #Annotated is used to provide metadata to clients about the parameters or attribute
    #Feild can be used to set mathematical limits for the attribute
    name: Annotated[str, Field(max_length=50, title='Name of the Patient', description = 'Give the name of the patient in less than 50 chars', examples = ['Nigga','Amitabh'])]
    email: EmailStr
    Linkedin_url: AnyUrl
    age: int = Field(gt=0,lt=120)
    weight: Annotated[float, Field(gt=0,strict=True)]
    height: float # mtr
    married:Annotated[bool, Field(default=None, description = 'is the patient married')]
    contact_details: Dict[str,str]

    @computed_field
    @property
    def bmi(self) -> float:
        bmi = round(self.weight/(self.height**2),2)
        return bmi
#field_validator  is used to update feild paraeter using custom function
    @field_validator('email')
    @classmethod
    def email_validator(cls, value):

        valid_domains = ['hdfc.com', 'icici.com']
        # abc@gmail.com
        domain_name = value.split('@')[-1]

        if domain_name not in valid_domains:
            raise ValueError('Not a valid domain')

        return value

    @model_validator(mode='after')
    def validate_emergency_contact(cls, model):
        if model.age > 60 and 'emergency' not in model.contact_details:
            raise ValueError('Patients older than 60 must have an emergency contact')
        return model
def update_patient_data(patient: Patient):

    print(patient.name)
    print(patient.age)
    #print(patient.allergies)
    print(patient.married)
    print('BMI', patient.bmi) 
    print('updated')

patient_info = {'name':'nitish', 'email':'abc@hdfc.com', 'Linkedin_url':'http://linkedin.com','age': '30', 'weight': 75.2,'height': 1.8, 'contact_details':{'phone':'2353462'}}

patient1 = Patient(**patient_info)

update_patient_data(patient1)


