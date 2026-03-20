from fastapi import FastAPI, HTTPException, status, Query, Path
from schemas import Doctor, DoctorResponse, AppointmentRequest, AppointmentResponse
from responses import responses
from utilities import find_doctor, calculate_fees
from data import doctors, appointments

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


@app.get(
    "/doctors/{doctor_id}",
    status_code=status.HTTP_200_OK,
    response_model=Doctor,
    responses=responses,
)
def get_doctor_by_id(doctor_id: int = Path(..., ge=1)):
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


# Appointments:


@app.get("/appointments", status_code=status.HTTP_200_OK, responses=responses)
def get_appointments():
    if not appointments:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="No Appointments Found"
        )

    return {"Total Appointments": len(appointments), "Appointments": appointments}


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
        "doctor_name": doctor["name"],
        "date": appointment.date,
        "type": appointment.appointment_type.strip(),
        "fees": fees,
        "status": "scheduled",
    }

    appointments.append(appointment_data)

    return {
        "message": "Your appointment has been scheduled",
        "appointment": appointment_data,
    }
