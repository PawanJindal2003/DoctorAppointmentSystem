from datetime import date


class TestAvailability:
    def test_doctor_set_availability(self, client, doctor_token):
        response = client.post("/doctor/set-availability", json={
            "availability_date": str(date.today()),
            "start_time": "08:00:00",
            "end_time": "10:00:00"
        }, headers={"Authorization": f"Bearer {doctor_token}"})
        assert response.status_code == 200

    def test_get_doctor_availability_as_patient(self, client, patient_token, sample_doctor, sample_availability):
        response = client.get(
            f"/patient/doctors/{sample_doctor.id}/availability",
            headers={"Authorization": f"Bearer {patient_token}"}
        )
        assert response.status_code == 200
        # Check if the slots are generated (09:00, 09:30)
        slots = response.json()
        assert len(slots) >= 1
