from fastapi import FastAPI, Path, HTTPException, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, computed_field
# to add description from typing module let's import annotated[Literal to provide options]
from typing import Annotated, Literal
import json

app=FastAPI()

class Patient(BaseModel):


# ye sb descr fastapi ki documentation me dikhai dega and user experience better hoga
    id: Annotated[str, Field(..., description='ID of the patient', examples=['P001'])]
    name:Annotated[str, Field(..., description='Name of the patient')]
    city:Annotated[str, Field(..., description = 'City where the patient is living')]
    age:Annotated[int, Field(...,gt=0, lt=120, description='Age of the patient')]
    gender:Annotated[str, Literal['male','female','others'], Field(..., description='Gender of the patient')]
    height:Annotated[float, Field(...,gt=0, description = 'Height of the patient in meters')]
    weight:Annotated[float, Field(...,gt=0, description = 'Weight of the patient in kgs')]

# for bmi and verdict(underweight,overweight,obese,,,etc) we are going to compute them using existing field using computed-field
    @computed_field
    @property
    def bmi(self)->float:
        bmi=round(self.weight/self.height**2,2)
        return bmi
    
    @computed_field
    @property
    def verdict(self)->str:
        if self.bmi < 18.5:
            return 'Underweight'
        elif self.bmi<25:
            return 'Normal'
        elif self.bmi < 30:
            return 'Overweight'
        else :
            return 'Obese'
        

def load_data():
    with open('patients.json','r') as f:
        data = json.load(f)
    return data

def save_data(data):
    with open('patients.json','w') as f:
        json.dump(data,f)

@app.get('/')
def hello():
    return {'message':'Patient Management System API'}

@app.post('/create')
def create_patient(patient: Patient):

    #patient is a pydantic object

    #loading exisitng data
    data = load_data()#Python dictionary

    #check if the patient already exists
    if patient.id in data:
        raise HttpException(status_code = 400, detail='Patient already exists')

    # new patient add kro to the database(existing data)name,gender...everything is coming including bmi and verdict coz patient is an pydantic obj
    data[patient.id] = patient.model_dump(exclude=['id'])

    #saving the data into json file for that we will make a utility func save_data like load_data
    save_data(data)

    #telling client ki kaam ho gya(json response bhejenge basically)JSONResponse import krvao
    return JSONResponse(status_code=201, content={'message':'Patient created successfully'})

