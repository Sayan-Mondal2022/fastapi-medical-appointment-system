from schemas import DoctorResponse, AppointmentResponse

doctors: list[DoctorResponse] = [
    {
        "id": 1,
        "name": "Dr. Rahul Sharma",
        "specialization": "Cardiologist",
        "fee": 800,
        "experience_years": 12,
        "is_available": True,
    },
    {
        "id": 2,
        "name": "Dr. Priya Mehta",
        "specialization": "Dermatologist",
        "fee": 600,
        "experience_years": 8,
        "is_available": True,
    },
    {
        "id": 3,
        "name": "Dr. Ankit Verma",
        "specialization": "Pediatrician",
        "fee": 500,
        "experience_years": 6,
        "is_available": False,
    },
    {
        "id": 4,
        "name": "Dr. Sneha Iyer",
        "specialization": "General",
        "fee": 400,
        "experience_years": 5,
        "is_available": True,
    },
    {
        "id": 5,
        "name": "Dr. Arjun Reddy",
        "specialization": "Cardiologist",
        "fee": 1000,
        "experience_years": 15,
        "is_available": False,
    },
    {
        "id": 6,
        "name": "Dr. Neha Kapoor",
        "specialization": "Dermatologist",
        "fee": 700,
        "experience_years": 10,
        "is_available": True,
    },
]


appointments: list[AppointmentResponse] = []
