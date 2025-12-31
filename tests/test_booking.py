class TestBooking:
    def test_book_appointment_success(self, client, patient_token, sample_doctor, sample_availability):
        response = client.post("/patient/appointments", params={
            "appointment_date": str(sample_availability.date),
            "appointment_time": "09:00:00",
            "doctor_id": sample_doctor.id
        }, headers={"Authorization": f"Bearer {patient_token}"})

        assert response.status_code == 200
        assert "Appointment booked successfully" in response.json()["message"]

    def test_prevent_overlapping_booking(self, client, patient_token, sample_doctor, sample_availability):
        params = {
            "appointment_date": str(sample_availability.date),
            "appointment_time": "09:00:00",
            "doctor_id": sample_doctor.id
        }
        # First booking
        client.post("/patient/appointments", params=params, headers={"Authorization": f"Bearer {patient_token}"})

        # Second booking for same time
        response = client.post("/patient/appointments", params=params,
                               headers={"Authorization": f"Bearer {patient_token}"})
        assert response.status_code == 400
        assert "Doctor is not available" in response.json()["detail"]
