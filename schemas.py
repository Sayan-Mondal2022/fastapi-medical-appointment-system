from pydantic import BaseModel, Field


# Doctor Schema for representing doctor information
class Doctor(BaseModel):
    name: str = Field(min_length=2, max_length=50)
    specialization: str = Field(min_length=2, max_length=50)
    fee: int = Field(default=500, gt=0)
    experience_years: int = Field(ge=0)
    is_available: bool = Field(default=True)


# Appointment Request Schema for creating new appointments
class AppointmentRequest(BaseModel):
    patient_name: str = Field(min_length=2, max_length=50)
    doctor_id: int = Field(gt=0)
    date: str = Field(min_length=8, max_length=10)
    reason: str = Field(min_length=5, max_length=500)
    appointment_type: str = Field(default="In-person")
    senior_citizen: bool = False


class DoctorResponse(Doctor):
    id: int


class DoctorSearchResponse(BaseModel):
    message: str
    total_found: int
    doctors: list[DoctorResponse]


class DoctorSummaryResponse(BaseModel):
    total_doctors: int
    available_count: int
    most_experienced: str
    cheapest_consultation_fee: str
    specialization_count: dict


class Appointment(BaseModel):
    appointment_id: int
    patient_name: str
    doctor_id: int
    doctor_name: str
    date: str
    type: str
    senior_citizen: bool
    base_fee: float
    discount: float
    final_fee: float
    status: str = "scheduled"


class AppointmentResponse(BaseModel):
    total_appointments: int
    appointments: list[Appointment]


class AppointmentPostResponse(BaseModel):
    message: str
    appointment: Appointment


class AppointmentGetResponse(AppointmentResponse):
    message: str
