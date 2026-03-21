from fastapi import FastAPI, HTTPException, status, Query, Path
from schemas import (
    Doctor,
    DoctorResponse,
    DoctorSummaryResponse,
    DoctorSearchResponse,
    Appointment,
    AppointmentRequest,
    AppointmentResponse,
    AppointmentGetResponse,
    AppointmentPostResponse,
)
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


@app.get(
    "/doctors/summary",
    status_code=status.HTTP_200_OK,
    responses=responses,
    response_model=DoctorSummaryResponse,
)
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
    "/doctors/filter",
    response_model=DoctorSearchResponse,
    status_code=status.HTTP_200_OK,
    responses=responses,
)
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

    return {
        "message": "Doctors have been filtered based on the requirements",
        "total_found": len(filtered_docs),
        "doctors": filtered_docs,
    }


@app.get(
    "/doctors/search",
    status_code=status.HTTP_200_OK,
    responses=responses,
    response_model=DoctorSearchResponse,
)
def get_doctors_by_search(
    keyword: str = Query(description="Enter Name or Specialization"),
):
    searched_docs: list[DoctorResponse] = []

    for doc in doctors:
        if (
            keyword.lower() in doc["name"].lower()
            or keyword.lower() in doc["specialization"].lower()
        ):
            searched_docs.append(doc)

    if searched_docs:
        return {
            "message": f"Doctors have been fetched based on the Keyword - {keyword}",
            "total_found": len(searched_docs),
            "doctors": searched_docs,
        }

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"No doctors found for the keyword - {keyword}",
    )


@app.get(
    "/doctors/sort",
    status_code=status.HTTP_200_OK,
    responses=responses,
    response_model=DoctorSearchResponse,
)
def get_doctors_by_sort(
    sort_by: Literal["fee", "name", "experience_years"] = Query(
        default="fee", description="Choose sort by:"
    ),
    order: Literal["asc", "desc"] = Query(
        default="asc", description="Choose order for sorting"
    ),
):
    docs = sorted(doctors, key=lambda doc: doc[sort_by], reverse=(order == "desc"))
    return {
        "message": f"The doctors have been sorted by {sort_by} in {order} order",
        "total_found": len(docs),
        "doctors": docs,
    }


@app.get("/doctors/page", status_code=status.HTTP_200_OK)
def doctors_pagination(
    page: int = Query(default=1, description="Enter the page number", ge=1),
    limit: int = Query(default=3, description="Enter the page limit", ge=1),
):
    total_pages = len(doctors) // limit

    if len(doctors) % limit:
        total_pages += 1

    start = (page - 1) * limit
    end = start + limit

    if page > total_pages:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Page no is more than the total pages",
        )

    return {
        "total_pages": total_pages,
        "page_no": page,
        "page_limit": limit,
        "doctors": doctors[start:end],
    }


@app.get("/doctors/browse", status_code=status.HTTP_200_OK, responses=responses)
def browse_doctors(
    keyword: str = Query(default=None, description="can be a name or specialization"),
    sort_by: Literal["fee", "name", "experience_years"] = Query(
        default="fee", description="Choose sort by:"
    ),
    order: Literal["asc", "desc"] = Query(
        default="asc", description="Choose order for sorting"
    ),
    page: int = Query(default=1, description="Enter the page number", ge=1),
    limit: int = Query(default=4, description="Enter the page limit", ge=1),
):
    searched_docs: list[DoctorResponse] = doctors

    if keyword:
        searched_docs = list(
            filter(
                lambda doc: (
                    keyword.lower() in doc["name"].lower()
                    or keyword.lower() in doc["specialization"].lower()
                ),
                searched_docs,
            )
        )

    if not searched_docs:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No doctors found for the keyword - {keyword}",
        )

    searched_docs.sort(key=lambda doc: doc[sort_by], reverse=(order == "desc"))

    total_pages = len(searched_docs) // limit

    if len(searched_docs) % limit:
        total_pages += 1

    start = (page - 1) * limit
    end = start + limit

    if page > total_pages:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Page no is more than the total pages",
        )

    return {
        "message": f"Doctors have been fetched based on the Keyword - {keyword}",
        "total_found": len(searched_docs),
        "total_pages": total_pages,
        "page_no": page,
        "page_limit": limit,
        "sort_by": sort_by,
        "order": order,
        "doctors": searched_docs[start:end],
    }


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


@app.post(
    "/doctors", response_model=DoctorResponse, status_code=status.HTTP_201_CREATED
)
def add_doctor(doctor: Doctor):
    if not doctor:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid data"
        )

    doctor_data = doctor.model_dump()
    doctor_data["id"] = len(doctors) + 1

    doctors.append(doctor_data)

    return doctor_data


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


@app.get(
    "/appointments",
    status_code=status.HTTP_200_OK,
    responses=responses,
    response_model=AppointmentResponse,
)
def get_appointments():
    if not appointments:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="No Appointments Found"
        )

    return {"total_appointments": len(appointments), "appointments": appointments}


@app.post(
    "/appointments",
    status_code=status.HTTP_201_CREATED,
    responses=responses,
    response_model=AppointmentPostResponse,
)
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


@app.get(
    "/appointments/search",
    status_code=status.HTTP_200_OK,
    responses=responses,
    response_model=AppointmentGetResponse,
)
def get_appointments_by_patient_name(
    patient_name: str = Query(description="Enter the patient name"),
):
    searched_appointments: list[Appointment] = []

    for appointment in appointments:
        if patient_name.lower() in appointment["patient_name"].lower():
            searched_appointments.append(appointment)

    if searched_appointments:
        return {
            "message": f"Appointments have been fetched based on the patient name - {patient_name}",
            "total_appointments": len(searched_appointments),
            "appointments": searched_appointments,
        }

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"No appointments found for the patient name - {patient_name}",
    )


@app.get(
    "/appointments/sort",
    status_code=status.HTTP_200_OK,
    responses=responses,
    response_model=AppointmentGetResponse,
)
def get_appointments_by_sort(
    sort_by: Literal["fee", "date"] = Query(
        default="fee", description="Choose sort by:"
    ),
    order: Literal["asc", "desc"] = Query(
        default="asc", description="Choose order for sorting"
    ),
):
    if sort_by == "fee":
        sort_by = "final_fee"

    sorted_appointments = sorted(
        appointments,
        key=lambda appointment: appointment[sort_by],
        reverse=(order == "desc"),
    )
    return {
        "message": f"Appointments has been sorted by {sort_by} in {order} order",
        "total_appointments": len(sorted_appointments),
        "appointments": sorted_appointments,
    }


@app.get(
    "/appointment/active",
    status_code=status.HTTP_200_OK,
    responses=responses,
    response_model=AppointmentGetResponse,
)
def get_active_appointments():
    active_appointments: list[Appointment] = []

    for appointment in appointments:
        if appointment["status"].lower() in {"scheduled", "confirmed"}:
            active_appointments.append(appointment)

    if active_appointments:
        return {
            "message": "Active appointments have been fetched",
            "total_appointments": len(active_appointments),
            "appointments": active_appointments,
        }

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"No active appointments found",
    )


@app.get("/appointments/page")
def appointments_pagination(
    page: int = Query(default=1, description="Enter the page number", ge=1),
    limit: int = Query(default=3, description="Enter the page limit", ge=1),
):
    total_pages = len(appointments) // limit

    if len(appointments) % limit:
        total_pages += 1

    start = (page - 1) * limit
    end = start + limit

    if page > total_pages:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Page no is more than the total pages",
        )

    return {
        "total_pages": total_pages,
        "page_no": page,
        "page_limit": limit,
        "appointments": appointments[start:end],
    }


@app.get(
    "/appointments/by-doctor/{doctor_id}",
    status_code=status.HTTP_200_OK,
    responses=responses,
)
def get_appointments_by_doctor_id(
    doctor_id: int = Path(description="Enter the doctor id", ge=1)
):
    appointments_by_doctor: list[Appointment] = []

    for appointment in appointments:
        if appointment["doctor_id"] == doctor_id:
            appointments_by_doctor.append(appointment)

    if appointments_by_doctor:
        return {
            "message": f"Appointments for doctor id-{doctor_id}",
            "appointments": appointments_by_doctor,
        }

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"No appointments found for doctor id-{doctor_id}",
    )


@app.put(
    "/appointments/{appointment_id}/complete",
    status_code=status.HTTP_200_OK,
    responses=responses,
)
def complete_appointment(
    appointment_id: int = Path(description="Enter the Appointment Id", ge=1)
):
    # Get the Appointment:
    for appointment in appointments:
        if appointment["appointment_id"] == appointment_id:
            if appointment["status"].lower() in {"scheduled", "confirmed"}:
                appointment["status"] = "completed"

                return {
                    "message": f"appointment status has been changed to completed for id-{appointment_id}"
                }

            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="The appointment is either already completed or cancelled",
            )

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Appointment with id-{appointment_id} is not found",
    )


@app.put(
    "/appointments/{appointment_id}/confirm",
    status_code=status.HTTP_200_OK,
    responses=responses,
)
def confirm_appointment(
    appointment_id: int = Path(description="Enter the Appointment Id", ge=1)
):
    # Get the Appointment:
    for appointment in appointments:
        if appointment["appointment_id"] == appointment_id:
            if appointment["status"].lower() in {"scheduled"}:
                appointment["status"] = "confirmed"

                return {
                    "message": f"appointment status has been changed to confirmed for id-{appointment_id}"
                }

            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="The appointment must be scheduled inorder to confirm it.",
            )

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Appointment with id-{appointment_id} is not found",
    )


@app.put(
    "/appointments/{appointment_id}/cancel",
    status_code=status.HTTP_200_OK,
    responses=responses,
)
def cancel_appointment(
    appointment_id: int = Path(description="Enter the Appointment Id", ge=1)
):
    # Get the Appointment:
    for appointment in appointments:
        if appointment["appointment_id"] == appointment_id:
            if appointment["status"].lower() in {"scheduled", "confirmed"}:
                appointment["status"] = "cancelled"

                if not check_appointments(appointment["doctor_id"], appointments):
                    doc = find_doctor(doctors, appointment["doctor_id"])
                    if doc:
                        doc["is_available"] = True

                return {
                    "message": f"appointment status has been changed to cancelled for id-{appointment_id}"
                }

            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="The appointment must scheduled or confirmed inorder to cancel it",
            )

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Appointment with id-{appointment_id} is not found",
    )
