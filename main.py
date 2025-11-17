from fastapi import FastAPI, Path, HTTPException, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, computed_field
from typing import Annotated, Literal, Optional
import json

app = FastAPI()


class Patient(BaseModel):
    id: Annotated[str, Field(..., description="The ID of the patient", example="P001")]
    name: Annotated[str, Field(..., description="The name of the patient")]
    city: Annotated[str, Field(..., description="The city of the patient")]
    age: Annotated[int, Field(..., gt = 0, lt = 110, description="The age of the patient")]
    gender: Annotated[Literal['Male', 'Female'], Field(..., description= "The gender of patient")]
    height: Annotated[float, Field(..., gt = 0, description="The height of the patient in cm")]
    weight: Annotated[float, Field(..., gt = 0, description="The weight of the patient in kg")]

    @computed_field
    @property   
    def bmi(self) -> float:
        height_in_meters = self.height / 100
        bmi_value = self.weight / (height_in_meters ** 2)
        return round(bmi_value, 2)
    
    @computed_field
    @property
    def verdict(self) -> str:
        bmi_value = self.bmi
        if bmi_value < 18.5:
            return "Underweight"
        elif 18.5 <= bmi_value < 24.9:
            return "Normal weight"
        elif 25 <= bmi_value < 29.9:
            return "Overweight"
        else:
            return "Obesity"

class UpdatePatient(BaseModel):
    name: Annotated[Optional[str], Field(default = None)]
    city: Annotated[Optional[str], Field(default = None)]
    age: Annotated[Optional[int], Field(default = None, gt = 0)]
    gender: Annotated[Optional[Literal['Male', 'Female']], Field(default = None)]
    height: Annotated[Optional[float], Field(default = None, gt = 0)]
    weight: Annotated[Optional[float], Field(default = None, gt = 0)]


def load_data():
    with open('data/patients.json', 'r') as file:
        data = json.load(file)
    return data

def save_data(data):
    with open('data/patients.json', 'w') as file:
        json.dump(data, file)

@app.get('/')
def home():
    return {'message':'Patient Management System API'}

@app.get('/about')
def about():
    return {'message':'A fully functional Patient Management System API built with FastAPI.'}

@app.get('/view')
def view():
    data = load_data()
    return data

@app.get('/patients/{patient_id}')
def view_patient(patient_id: str = Path(..., description="The ID of the patient to retrieve", example="P001")):
    data = load_data()
    if patient_id in data:
        return data[patient_id]
    raise HTTPException(status_code=404, detail="Patient not found")

@app.get('/sort')
def sort_patients(sort_by : str = Query(..., description="Field to sort patients by age, height, weight, bmi"), 
                    order: str = Query("asc", description="Sort order: asc or desc")):
    
    valid_sort_fields = ['age', 'height', 'weight', 'bmi']
    if sort_by not in valid_sort_fields:
        raise HTTPException(status_code=400, detail=f"Invalid sort field. Choose from {valid_sort_fields}")

    if order not in ['asc', 'desc']:
        raise HTTPException(status_code=400, detail="Invalid order. Choose 'asc' or 'desc'")
    
    data = load_data()

    sort_order = True if order == 'desc' else False

    sorted_data = sorted(data.values(), key=lambda x: x.get(sort_by, 0), reverse=sort_order)
    return sorted_data

@app.post('/create')
def create_patient(patient: Patient):
    data = load_data()

    if patient.id in data:
        raise HTTPException(status_code=400, detail="Patient with this ID already exists")
    
    data[patient.id] = patient.model_dump(exclude=['id'])

    save_data(data)

    return JSONResponse(status_code = 201, content={"message": "Patient created successfully"})


@app.put('/update/{patient_id}')
def update_patient(patient_id: str, patient_update: UpdatePatient):
    data = load_data()

    if patient_id not in data:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    existing_patient_data = data[patient_id]
    update_data = patient_update.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        existing_patient_data[key] = value

    patient_pydantic = Patient(id=patient_id, **existing_patient_data)
    existing_patient_data = patient_pydantic.model_dump(exclude=['id'])

    data[patient_id] = existing_patient_data

    save_data(data)

    return JSONResponse(status_code = 200 , content = {"message": "Patient updated successfully"})

@app.delete('/delete/{patient_id}')
def delete_patient(patient_id: str):
    data = load_data()

    if patient_id not in data:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    del data[patient_id]

    save_data(data)

    return JSONResponse(status_code = 200 , content = {"message": "Patient deleted successfully"})










