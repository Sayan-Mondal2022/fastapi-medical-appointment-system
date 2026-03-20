from schemas import DoctorResponse


def find_doctor(doctors: list[DoctorResponse], doctor_id: int):
    for doctor in doctors:
        if doctor["id"] == doctor_id:
            return doctor

    return None


def calculate_fees(base_fee: int, appointment_type: str):
    if appointment_type.lower() == "video":
        return base_fee + (base_fee * 0.8)

    if appointment_type.lower() == "in-person":
        return base_fee

    if appointment_type.lower() == "emergency":
        return base_fee + (base_fee * 1.5)
