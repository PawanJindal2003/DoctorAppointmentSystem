from datetime import time

from models.appointments import Appointment


class TestPatient:
    """Test suite for patient-related functionalities"""

    def test_list_doctors_as_patient(self, client, patient_token, sample_doctor):
        """Verify that a logged-in patient can list all doctors"""
        response = client.get(
            "/patient/doctors",
            headers={"Authorization": f"Bearer {patient_token}"}
        )
        assert response.status_code == 200
        # Check if the sample doctor is present in the returned list
        assert any(d["id"] == sample_doctor.id for d in response.json())

    def test_cancel_appointment_success(self, client, patient_token, sample_doctor, sample_availability, db):
        """Verify that a patient can successfully cancel their own appointment"""

        # 1. Manually create an appointment in the test database
        appt = Appointment(
            doctor_id=sample_doctor.id,
            patient_id=1,  # Matches the ID typically assigned to the first sample user
            appointment_date=sample_availability.date,
            appointment_time=time(9, 0),
            status="pending"
        )
        db.add(appt)
        db.commit()
        db.refresh(appt)

        # 2. Call the cancel endpoint
        response = client.put(
            f"/patient/appointment/cancel?appointment_id={appt.id}",
            headers={"Authorization": f"Bearer {patient_token}"}
        )

        # 3. Assertions
        assert response.status_code == 200
        assert response.json()["message"] == "Appointment cancelled successfully"
