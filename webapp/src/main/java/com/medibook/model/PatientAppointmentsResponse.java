package com.medibook.model;

import com.google.gson.annotations.SerializedName;

import java.util.List;

/**
 * Response payload returned by Patient Service GET /api/patients/{patient_id}/appointments.
 */
public class PatientAppointmentsResponse {

    @SerializedName("patient_id")
    private int patientId;

    private String name;
    private String email;
    private String phone;

    @SerializedName("insurance_plan_code")
    private String insurancePlanCode;

    @SerializedName("completed_visits")
    private int completedVisits;

    private List<PatientAppointment> appointments;

    public int getPatientId() {
        return patientId;
    }

    public String getName() {
        return name;
    }

    public String getEmail() {
        return email;
    }

    public String getPhone() {
        return phone;
    }

    public String getInsurancePlanCode() {
        return insurancePlanCode;
    }

    public int getCompletedVisits() {
        return completedVisits;
    }

    public List<PatientAppointment> getAppointments() {
        return appointments == null ? List.of() : appointments;
    }
}
