from fastapi import FastAPI, HTTPException, status, Query, Path
from schemas import Doctor, DoctorResponse, AppointmentRequest, AppointmentResponse
from responses import responses
from utilities import (
    find_doctor,
    calculate_fees,
    filter_doctors_logic,
    check_appointments,
)
from data import doctors, appointments
from typing import Literal

app = FastAPI()


@app.get("/", status_code=status.HTTP_200_OK)
def home():
    return {"message": "Welcome to MediCare Clinic"}


# Doctors


@app.get(
    "/doctors",
    status_code=status.HTTP_200_OK,
    response_model=list[DoctorResponse],
    responses=responses,
)
def show_doctors():
    if not doctors:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Doctors not found"
        )

    return doctors


@app.get("/doctors/summary", status_code=status.HTTP_200_OK, responses=responses)
def get_doctors_summary():
    if not doctors:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Doctors not found"
        )

    available_count = 0
    most_exp = doctors[0]
    low_const_fee = doctors[0]
    specialization_count = {}

    for doctor in doctors:
        if doctor["is_available"]:
            available_count += 1

        if doctor["experience_years"] > most_exp["experience_years"]:
            most_exp = doctor

        if doctor["fee"] < low_const_fee["fee"]:
            low_const_fee = doctor

        specialization_count[doctor["specialization"]] = 1 + specialization_count.get(
            doctor["specialization"], 0
        )

    return {
        "total_doctors": len(doctors),
        "available_count": available_count,
        "most_experienced": most_exp["name"],
        "cheapest_consultation_fee": f"Rs. {low_const_fee["fee"]}",
        "specialization_count": specialization_count,
    }


@app.get("/doctors/filter", status_code=status.HTTP_200_OK, responses=responses)
def get_doctors_by_filter(
    specialization: (
        Literal["Cardiologist", "Dermatologist", "Pediatrician", "General"] | None
    ) = Query(
        default=None,
        description="Filter by specialization",
    ),
    max_fee: int | None = Query(
        default=None, description="Enter the maximum consultation fees", ge=0
    ),
    min_experience: int | None = Query(
        default=None, description="Enter the minimum years of experience", ge=0
    ),
    is_available: bool | None = Query(default=None, description="Enter True or False"),
):
    filtered_docs = filter_doctors_logic(
        doctors=doctors,
        specialization=specialization,
        max_fee=max_fee,
        min_experience=min_experience,
        is_available=is_available,
    )

    return filtered_docs


@app.get(
    "/doctors/{doctor_id}",
    status_code=status.HTTP_200_OK,
    response_model=Doctor,
    responses=responses,
)
def get_doctor_by_id(
    doctor_id: int = Path(..., ge=1),
):
    if not doctors:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Doctor not found"
        )

    doctor = find_doctor(doctors, doctor_id)
    if doctor:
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

    doctor_data = doctor.model_dump()
    doctor_data["id"] = len(doctors) + 1

    doctors.append(doctor_data)

    return doctor


@app.put("/doctors/{doctor_id}", status_code=status.HTTP_200_OK, responses=responses)
def update_doctor_info(
    doctor_id: int = Path(description="Enter the doctor Id", ge=1),
    fee: int | None = Query(
        default=None, description="Enter the updated consultation fees", ge=0
    ),
    is_available: bool | None = Query(
        default=None, description="Update the availability of the doctor"
    ),
):
    if not doctors:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="No doctor found"
        )
    update = False
    for doctor in doctors:
        if doctor["id"] == doctor_id:
            if fee:
                update = True
                doctor["fee"] = fee

            if is_available is not None:
                update = True
                doctor["is_available"] = is_available

            return {
                "message": (
                    "Doctor details have been updated"
                    if update
                    else "Doctor details found"
                ),
                "doctor": doctor,
            }

    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No doctor found")


@app.delete("/doctors/{doctor_id}", status_code=status.HTTP_200_OK, responses=responses)
def delete_doctor(doctor_id: int = Path(description="Enter the doctor ID", ge=1)):
    if not doctors:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="No doctor found"
        )

    for doctor in doctors:
        if doctor["id"] == doctor_id:
            if check_appointments(doctor_id, appointments):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Can't delete a doctor with active appointments",
                )
            doctors.remove(doctor)

            return {"message": "Doctor data has been deleted"}

    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No doctor found")


# Appointments:


@app.get("/appointments", status_code=status.HTTP_200_OK, responses=responses)
def get_appointments():
    if not appointments:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="No Appointments Found"
        )

    return {"total_appointments": len(appointments), "appointments": appointments}


@app.post("/appointments", status_code=status.HTTP_201_CREATED, responses=responses)
def add_appointment(appointment: AppointmentRequest):
    if not doctors:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Doctors not found"
        )

    doctor = find_doctor(doctors, appointment.doctor_id)

    if not doctor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Prescribed doctor is not found you can try opting other doctors",
        )

    if not doctor["is_available"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Prescribed doctor is not available you can try opting other doctors",
        )

    if appointment.appointment_type.strip().lower() not in {
        "video",
        "in-person",
        "emergency",
    }:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Entered Appointment type must be either of these ['video', 'in-person', 'emergency']",
        )

    fees = calculate_fees(doctor["fee"], appointment.appointment_type.strip())

    appointment_data = {
        "appointment_id": len(appointments) + 1,
        "patient_name": appointment.patient_name,
        "doctor_id": appointment.doctor_id,
        "doctor_name": doctor["name"],
        "date": appointment.date,
        "type": appointment.appointment_type.strip(),
        "senior_citizen": appointment.senior_citizen,
        "base_fee": fees,
        "discount": fees * 0.15 if appointment.senior_citizen else 0,
        "final_fee": fees - (fees * 0.15 if appointment.senior_citizen else 0),
        "status": "scheduled",
    }

    appointments.append(appointment_data)

    return {
        "message": "Your appointment has been scheduled",
        "appointment": appointment_data,
    }
