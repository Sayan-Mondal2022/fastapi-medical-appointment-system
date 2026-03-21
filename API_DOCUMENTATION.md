# API Documentation - MediCare Clinic

This document outlines all available API endpoints, HTTP methods, validation schemas, expected payloads, and responses for the FastAPI Medical Appointment System, derived directly from the application code.

**Base URL:** `http://127.0.0.1:8000`

---

## Table of Contents
1. [General](#general)
2. [Doctors](#doctors)
3. [Appointments](#appointments)

---

## General

### 1. Home / Root
- **Method:** `GET`
- **Endpoint:** `/`
- **Description:** Root endpoint to verify if the API is running correctly.
- **Response Format:** JSON
- **Sample Response:**
  ```json
  {
    "message": "Welcome to MediCare Clinic"
  }
  ```
- **Status Codes:** `200 OK`

---

## Doctors

### 1. Show Doctors
- **Method:** `GET`
- **Endpoint:** `/doctors`
- **Description:** Retrieves a complete list of all doctors in the clinic.
- **Response Model:** List of `DoctorResponse`
- **Status Codes:** `200 OK`, `404 Not Found` (if no doctors exist)

### 2. Get Doctors Summary
- **Method:** `GET`
- **Endpoint:** `/doctors/summary`
- **Description:** Retrieves a generalized summary metric including total count, availability, most experienced doctor, cheapest fee, and a count of specific specializations.
- **Response Model:** `DoctorSummaryResponse`
- **Status Codes:** `200 OK`, `404 Not Found`

### 3. Filter Doctors
- **Method:** `GET`
- **Endpoint:** `/doctors/filter`
- **Description:** Filter doctors by various criteria dynamically.
- **Query Parameters:**
  - `specialization` (Literal: "Cardiologist", "Dermatologist", "Pediatrician", "General") - _Optional_
  - `max_fee` (integer, >= 0) - _Optional_
  - `min_experience` (integer, >= 0) - _Optional_
  - `is_available` (boolean) - _Optional_
- **Response Model:** `DoctorSearchResponse`
- **Status Codes:** `200 OK`

### 4. Search Doctors
- **Method:** `GET`
- **Endpoint:** `/doctors/search`
- **Description:** Search for doctors using a specific keyword (matching name or specialization natively).
- **Query Parameters:**
  - `keyword` (string, required) - _Keyword to lookup_
- **Response Model:** `DoctorSearchResponse`
- **Status Codes:** `200 OK`, `404 Not Found`

### 5. Sort Doctors
- **Method:** `GET`
- **Endpoint:** `/doctors/sort`
- **Description:** Sort the doctors list in ascending or descending order.
- **Query Parameters:**
  - `sort_by` (Literal: "fee", "name", "experience_years") - _Default: "fee"_
  - `order` (Literal: "asc", "desc") - _Default: "asc"_
- **Response Model:** `DoctorSearchResponse`
- **Status Codes:** `200 OK`

### 6. Doctors Pagination
- **Method:** `GET`
- **Endpoint:** `/doctors/page`
- **Description:** Extract a subset page of the available doctors securely bounded by a total limit per page.
- **Query Parameters:**
  - `page` (integer, >= 1) - _Default: 1_
  - `limit` (integer, >= 1) - _Default: 3_
- **Status Codes:** `200 OK`, `400 Bad Request`

### 7. Browse Doctors
- **Method:** `GET`
- **Endpoint:** `/doctors/browse`
- **Description:** Combines Search, Sort, and Paginate features in a singular convenient endpoint. Filtered implicitly first, sorted second linearly.
- **Query Parameters:**
  - `keyword` (string) - _Optional_
  - `sort_by` (Literal: "fee", "name", "experience_years") - _Default: "fee"_
  - `order` (Literal: "asc", "desc") - _Default: "asc"_
  - `page` (integer, >= 1) - _Default: 1_
  - `limit` (integer, >= 1) - _Default: 4_
- **Status Codes:** `200 OK`, `400 Bad Request`, `404 Not Found`

### 8. Get Doctor By ID
- **Method:** `GET`
- **Endpoint:** `/doctors/{doctor_id}`
- **Description:** Retrieve a specific doctor's information based on their localized ID.
- **Path Parameters:**
  - `doctor_id` (integer, >= 1, required)
- **Response Model:** `Doctor`
- **Status Codes:** `200 OK`, `404 Not Found`

### 9. Add a Doctor
- **Method:** `POST`
- **Endpoint:** `/doctors`
- **Description:** Registers a new doctor securely into the system.
- **Request Body:** (`Doctor` schema)
  ```json
  {
    "name": "string (min 2, max 50)",
    "specialization": "string (min 2, max 50)",
    "fee": 500,
    "experience_years": 0,
    "is_available": true
  }
  ```
- **Response Model:** `DoctorResponse`
- **Status Codes:** `201 Created`, `400 Bad Request`

### 10. Update Doctor Info
- **Method:** `PUT`
- **Endpoint:** `/doctors/{doctor_id}`
- **Description:** Updates the consultation fee and/or absolute availability status of a targeted doctor.
- **Path Parameters:**
  - `doctor_id` (integer, >= 1, required)
- **Query Parameters:**
  - `fee` (integer, >= 0) - _Optional_
  - `is_available` (boolean) - _Optional_
- **Status Codes:** `200 OK`, `404 Not Found`

### 11. Delete Doctor
- **Method:** `DELETE`
- **Endpoint:** `/doctors/{doctor_id}`
- **Description:** Deletes a doctor from the system completely. Will fail rigorously if the doctor holds active `scheduled` appointments.
- **Path Parameters:**
  - `doctor_id` (integer, >= 1, required)
- **Status Codes:** `200 OK`, `400 Bad Request`, `404 Not Found`

---

## Appointments

### 1. Get All Appointments
- **Method:** `GET`
- **Endpoint:** `/appointments`
- **Description:** Retrieves a generic list of all existing appointments currently managed within the clinic.
- **Response Model:** `AppointmentResponse`
- **Status Codes:** `200 OK`, `404 Not Found`

### 2. Schedule New Appointment
- **Method:** `POST`
- **Endpoint:** `/appointments`
- **Description:** Book a new appointment. Calculates base fees strictly based on the appointment type string and dynamically factors senior accessibility discounts naturally.
- **Request Body:** (`AppointmentRequest` schema)
  ```json
  {
    "patient_name": "string (min 2, max 50)",
    "doctor_id": 1,
    "date": "2026-03-24",
    "reason": "string (min 5, max 500)",
    "appointment_type": "string ('in-person', 'video', 'emergency')",
    "senior_citizen": false
  }
  ```
- **Response Model:** `AppointmentPostResponse`
- **Status Codes:** `201 Created`, `400 Bad Request`, `404 Not Found`

### 3. Search Appointments By Patient Name
- **Method:** `GET`
- **Endpoint:** `/appointments/search`
- **Description:** Lookup appointments specifically matching a query of the internal patient string identifier.
- **Query Parameters:**
  - `patient_name` (string, required)
- **Response Model:** `AppointmentGetResponse`
- **Status Codes:** `200 OK`, `404 Not Found`

### 4. Sort Appointments
- **Method:** `GET`
- **Endpoint:** `/appointments/sort`
- **Description:** Linearly map out available appointments based on explicit sorting fields. Sorting by "fee" defaults practically to sorting by `final_fee`.
- **Query Parameters:**
  - `sort_by` (Literal: "fee", "date") - _Default: "fee"_
  - `order` (Literal: "asc", "desc") - _Default: "asc"_
- **Response Model:** `AppointmentGetResponse`
- **Status Codes:** `200 OK`

### 5. Get Active Appointments
- **Method:** `GET`
- **Endpoint:** `/appointment/active`
- **Description:** Fetches all appointments possessing a status functionally set to either `scheduled` or `confirmed`.
- **Response Model:** `AppointmentGetResponse`
- **Status Codes:** `200 OK`, `404 Not Found`

### 6. Appointments Pagination
- **Method:** `GET`
- **Endpoint:** `/appointments/page`
- **Description:** Slice through extensive appointment data structures natively.
- **Query Parameters:**
  - `page` (integer, >= 1) - _Default: 1_
  - `limit` (integer, >= 1) - _Default: 3_
- **Status Codes:** `200 OK`, `400 Bad Request`

### 7. View Appointments By Doctor
- **Method:** `GET`
- **Endpoint:** `/appointments/by-doctor/{doctor_id}`
- **Description:** Filter absolute scheduled mappings linked purely to one distinct doctor identifier.
- **Path Parameters:**
  - `doctor_id` (integer, >= 1, required)
- **Status Codes:** `200 OK`, `404 Not Found`

### 8. Mark Appointment as Completed
- **Method:** `PUT`
- **Endpoint:** `/appointments/{appointment_id}/complete`
- **Description:** Signals the application backend to mark a `scheduled` or `confirmed` appointment effectively as `completed`.
- **Path Parameters:**
  - `appointment_id` (integer, >= 1, required)
- **Status Codes:** `200 OK`, `400 Bad Request`, `404 Not Found`

### 9. Confirm Appointment
- **Method:** `PUT`
- **Endpoint:** `/appointments/{appointment_id}/confirm`
- **Description:** Promotes an actively `scheduled` appointment explicitly to standard `confirmed` status.
- **Path Parameters:**
  - `appointment_id` (integer, >= 1, required)
- **Status Codes:** `200 OK`, `400 Bad Request`, `404 Not Found`

### 10. Cancel Appointment
- **Method:** `PUT`
- **Endpoint:** `/appointments/{appointment_id}/cancel`
- **Description:** Rescinds a booked appointment gracefully (`scheduled` or `confirmed` status). Evaluates if the doctor holds auxiliary upcoming mappings and if bare, resets their availability flag safely back to true natively.
- **Path Parameters:**
  - `appointment_id` (integer, >= 1, required)
- **Status Codes:** `200 OK`, `400 Bad Request`, `404 Not Found`
