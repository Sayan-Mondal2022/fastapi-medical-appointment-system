from pydantic import BaseModel, Field


class Doctor(BaseModel):
    name: str = Field(min_length=2, max_length=50)
    specialization: str = Field(min_length=2, max_length=50)
    fee: int = Field(default=500, gt=0)
    experience_years: int = Field(ge=0)
    is_available: bool = Field(default=True)


class DoctorResponse(Doctor):
    id: int


class AppointmentRequest(BaseModel):
    patient_name: str = Field(min_length=2, max_length=50)
    doctor_id: int = Field(gt=0)
    date: str = Field(min_length=8, max_length=10)
    reason: str = Field(min_length=5, max_length=500)
    appointment_type: str = Field(default="In-person")
    senior_citizen: bool = False


class AppointmentResponse(BaseModel):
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
