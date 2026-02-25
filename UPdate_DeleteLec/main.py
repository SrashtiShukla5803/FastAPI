#for update = put
from fastapi import FastAPI, Path, HTTPException, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, computed_field
# to add description from typing module let's import annotated[Literal to provide options]
from typing import Annotated, Literal, Optional
import json

app=FastAPI()

class Patient(BaseModel):


# ye sb descr fastapi ki documentation me dikhai dega and user experience better hoga
    id: Annotated[str, Field(..., description='ID of the patient', examples=['P001'])]
    name:Annotated[str, Field(..., description='Name of the patient')]
    city:Annotated[str, Field(..., description = 'City where the patient is living')]
    age:Annotated[int, Field(...,gt=0, lt=120, description='Age of the patient')]
    gender:Annotated[Literal['male','female','others'], Field(..., description='Gender of the patient')]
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
        

#creating new model kyonki uss vale mein saare fields are required so update k time user ko sb daalna hoga
class PatientUpdate(BaseModel):

    
     name: Annotated[
        Optional[str],
        Field(description="Name of the patient")
    ] = None

     city: Annotated[
        Optional[str],
        Field(description="City where the patient is living")
    ] = None

     age: Annotated[
        Optional[int],
        Field(gt=0, lt=120, description="Age of the patient")
    ] = None

     gender: Annotated[
        Optional[Literal["male", "female", "others"]],
        Field(description="Gender of the patient")
    ] = None

     height: Annotated[
        Optional[float],
        Field(gt=0, description="Height of the patient in meters")
    ] = None

     weight: Annotated[
        Optional[float],
        Field(gt=0, description="Weight of the patient in kgs")
    ] = None

        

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
        raise HTTPException(status_code = 400, detail='Patient already exists')

    # new patient add kro to the database(existing data)name,gender...everything is coming including bmi and verdict coz patient is an pydantic obj
    data[patient.id] = patient.model_dump(exclude=['id'])

    #saving the data into json file for that we will make a utility func save_data like load_data
    save_data(data)

    #telling client ki kaam ho gya(json response bhejenge basically)JSONResponse import krvao
    return JSONResponse(status_code=201, content={'message':'Patient created successfully'})

@app.put('/edit/{patient_id}')#patient_id as path parameter
def update_patient(patient_id:str,patient_update:PatientUpdate):

    data = load_data()

    if patient_id not in data:
        raise HTTPException(status_code=404, detail='Patient Not Found')
    
    existing_patient_info = data[patient_id]

    #converting Pydantic obj to dictionary
    updated_patient_info = patient_update.model_dump(exclude_unset=True)#agr exclude unset true naa kr krte saari fields mil jati bhale hi user sirf specific field hi update krna chah rha h

    for key,value in updated_patient_info.items():
        existing_patient_info[key]=value

    #also weight change hone pr bmi and verdict bhi change ho iska bhi soln nikala hai neeche  X[seedhe data[patient_id]=existing_patient_info nahi krna]X
    #existing_patient_info -> pydantic obj to nayi values k saath ek naya pydantic obj bhi bnega and uss process mein computed_fields bhi calculate hongi
    #existing_patient_info -> pydantic obj -> updated bmi + verdict
    # then pydantic obj -> dict

    #existing_patient_info -> pydantic obj
    # patient_pydantic_obj = Patient(**existing_patient_info) ye direct nahi kr skte kyonki isme ek field nahi hai (id) and since id field is required so it'll give error so first:
    existing_patient_info['id'] = patient_id
    patient_pydantic_obj=Patient(**existing_patient_info)

    #pydantic obj -> dict (ab id nahi chaiye)
    existing_patient_info=patient_pydantic_obj.model_dump(exclude='id')

    #add this to dict data
    data[patient_id]=existing_patient_info

    #saving data
    save_data(data)

    return JSONResponse(status_code=200, content={'message':'Patient Updated'})


@app.delete('/delete/{patient_id}')
def delete_patient(patient_id:str):

    #load data
    data = load_data()

    if patient_id not in data:
        raise HTTPException(status_code=404,detail='Patient Not Found')
    
    del data[patient_id]

    save_data(data)

    return JSONResponse(status_code=200, content={'message':'Patient Deleted'})

