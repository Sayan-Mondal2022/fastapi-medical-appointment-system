from fastapi import FastAPI, HTTPException, status, Query, Path
from schemas import Doctor

app = FastAPI()

doctors = []
appointments = []


@app.get("/", status_code=status.HTTP_200_OK)
def home():
    return {"message": "Welcome to MediCare Clinic"}


@app.get(
    "/doctors",
    status_code=status.HTTP_200_OK,
    response_model=list[Doctor],
    responses={404: {"description": "Not found"}},
)
def show_doctors():
    if not doctors:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Doctors not found"
        )

    return doctors


@app.get(
    "/doctors/{doctor_id}",
    status_code=status.HTTP_200_OK,
    response_model=Doctor,
    responses={404: {"description": "Not found"}},
)
def get_doctor_by_id(doctor_id: int = Path(..., ge=1)):
    if not doctors:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Doctor not found"
        )

    for doctor in doctors:
        if doctor.id == doctor_id:
            return doctor

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND, detail="Doctor not found"
    )


@app.post("/doctors", status_code=status.HTTP_201_CREATED)
def add_doctor(doctor: Doctor):
    if not doctor:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid data"
        )

    doctors.append(doctor)

    return doctor
