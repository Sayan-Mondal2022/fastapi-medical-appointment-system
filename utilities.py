from schemas import DoctorResponse, AppointmentResponse


# Function to find a doctor by ID from the list of doctors
def find_doctor(doctors: list[DoctorResponse], doctor_id: int) -> dict:
    for doctor in doctors:
        if doctor["id"] == doctor_id:
            return doctor

    return {}


# Function to calculate the final consultation fee based on the appointment type
def calculate_fees(base_fee: int, appointment_type: str) -> float:
    if appointment_type.lower() == "video":
        return base_fee + (base_fee * 0.8)

    if appointment_type.lower() == "in-person":
        return base_fee

    if appointment_type.lower() == "emergency":
        return base_fee + (base_fee * 1.5)


# Function to filter the doctors based on the keywords.
def filter_doctors_logic(
    doctors: list[DoctorResponse], **kwargs
) -> list[DoctorResponse]:
    filtered_doctors = doctors

    if kwargs["specialization"]:
        filtered_doctors = list(
            filter(
                lambda doc: doc["specialization"].lower()
                == kwargs["specialization"].lower(),
                filtered_doctors,
            )
        )

    if kwargs["max_fee"]:
        filtered_doctors = list(
            filter(lambda doc: doc["fee"] <= kwargs["max_fee"], filtered_doctors)
        )

    if kwargs["min_experience"]:
        filtered_doctors = list(
            filter(
                lambda doc: doc["experience_years"] >= kwargs["min_experience"],
                filtered_doctors,
            )
        )

    if kwargs["is_available"] is not None:
        filtered_doctors = list(
            filter(
                lambda doc: doc["is_available"] == kwargs["is_available"],
                filtered_doctors,
            )
        )

    return filtered_doctors


def check_appointments(doctor_id: int, appointments: list[AppointmentResponse]) -> bool:
    for appointment in appointments:
        if (
            appointment["doctor_id"] == doctor_id
            and appointment["status"].lower() == "scheduled"
        ):
            return True

    return False
