# FastAPI Medical Appointment System (MediCare Clinic)

## 1. Project Overview
The **FastAPI Medical Appointment System** (MediCare Clinic) is a comprehensive RESTful API built using FastAPI. It provides a robust backend to manage clinic operations, efficiently handling both Doctors and Patient Appointments.

This project was built as part of my learning during a **FastAPI module** in an internship training. It demonstrates a solid understanding of API design, routing, data validation using Pydantic, and modularizing logic for a cleaner, maintainable codebase.

### Key Functionalities & Use Cases
- **Doctor Management:** Add, retrieve, update, and delete doctor profiles. Provides advanced features like finding doctors by specific keywords, filtering by criteria (specialization, fee, experience, availability), sorting, and pagination.
- **Appointment Scheduling:** Book new appointments dynamically while verifying doctor availability. Prevent double-booking or scheduling with unavailable doctors.
- **Dynamic Fee Calculation:** Automatically computes the final consultation fee based on the appointment type (e.g., in-person, video, emergency) and applies discounts automatically (e.g., senior citizen discount).
- **Appointment Lifecycle:** Update statuses to flexibly transition appointments (scheduled ➔ confirmed ➔ completed or cancelled). It actively restricts the deletion of doctors who still have scheduled appointments to maintain data integrity.
- **Summary & Reporting:** Dedicated endpoints to view a comprehensive summary of clinic operations, including the total count of doctors, specialization breakdown, most experienced doctor, and the cheapest consultation fee.

## 2. Tech Stack
Based on the project structure and implementation, the following technologies are utilized:

### Backend & Framework
- **FastAPI:** High-performance web framework for building APIs with Python.
- **Python (3.9+):** Core programming language.

### Data & Validation
- **Pydantic:** Used strictly for requesting, validating, and standardizing data inputs and response models.

### Database
- **In-Memory Data Structures:** The application currently relies on Python Lists & Dictionaries (`data.py`) acting as a mock database for conceptual implementation and state management.

### Tools & Servers
- **Uvicorn:** Lightning-fast ASGI web server implementation to run the FastAPI application.

## 3. Installation & Setup Guide

Ensure that you have **Python 3.9+** installed on your system.

### Step-by-step Instructions:

1. **Clone the Repository**
   ```bash
   # Clone the reposity to your local machine
   git clone <your-repository-url>
   
   # Navigate into the project directory
   cd fastapi-medical-appointment-system
   ```

2. **Create and Activate a Virtual Environment**
   It's a best practice to keep dependencies isolated.
   ```bash
   # On Windows
   python -m venv .venv
   .venv\Scripts\activate

   # On macOS/Linux
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Running the Server**
   ```bash
   uvicorn main:app --reload
   ```
   The API will now be running on `http://127.0.0.1:8000`.

   **Tip:** You can access the interactive auto-generated Swagger UI at `http://127.0.0.1:8000/docs`.

## 4. Project Structure
The project has been carefully refactored into modular components to separate business logic from route definitions, improving readability and maintainability.

```text
├── main.py            # Core application file containing all FastAPI endpoints and routers.
├── schemas.py         # Pydantic models for data validation and request/response serialization.
├── data.py            # Initial mock database containing mocked records.
├── utilities.py       # Reusable helper functions containing core business logic (e.g., filtering, calculating fees).
├── responses.py       # Contains predefined response status formats.
├── requirements.txt   # List of dependencies required to run the project.
├── README.md          # Project documentation clearly explaining setup and functionalities.
└── API_DOCUMENTATION.md # Detailed developer-friendly API reference.
```

## 5. API Documentation
A highly detailed, code-driven API Reference including all endpoints, methods, parameters, request body schemas, and response formats is provided in a separate file.

👉 **[View Full API Documentation](./API_DOCUMENTATION.md)**

## 6. Features
Derived straight from the active codebase, these are the implemented business features:
- **Welcome Route:** A root endpoint to verify the API's operational status.
- **Comprehensive Doctor Routing:** Endpoints to view all doctors, request a summary, filter precisely, search by name/specialization, sort by cost/experience, and browse using an integrated lookup.
- **Safe CRUD Operations:** Manage doctors effectively while ensuring safely constrained deletions (no doctor is deleted unethically while holding active schedules).
- **Extensive Appointment Operations:** Support for custom appointment types (`video`, `in-person`, `emergency`), base & final fee structures, patient-based search routines, active/scheduled filters, sorting options, and dedicated transition states (`scheduled`, `confirmed`, `completed`, `cancelled`).
- **Pagination Support:** Scalable data viewing allowing partitioned data rendering for both doctors and appointments.

## 7. Acknowledgements
A special and professional note of thanks to **Innomatics Research Labs** for their continuous support, guided internship training, and the practical environment provided which allowed me to learn, experiment, and implement this FastAPI project gracefully.

## 8. Conclusion
Thank you for exploring this project! Building this system has proven to be an invaluable hands-on learning experience on my path to becoming a proficient backend developer using Python and FastAPI. Feedback and contributions are always welcome. Keep coding!
