package com.medibook.model;

import com.google.gson.annotations.SerializedName;

/**
 * Appointment item returned inside GET /api/patients/{patient_id}/appointments,
 * enriched with doctor and slot details for display in my-appointments.jsp.
 */
public class PatientAppointment {

    @SerializedName("appointment_id")
    private int appointmentId;

    @SerializedName("patient_id")
    private int patientId;

    @SerializedName("doctor_id")
    private int doctorId;

    @SerializedName("slot_id")
    private int slotId;

    private String reason;
    private String status;

    @SerializedName("created_at")
    private String createdAt;

    @SerializedName("updated_at")
    private String updatedAt;

    @SerializedName("doctor_name")
    private String doctorName;

    private String room;

    @SerializedName("slot_date")
    private String slotDate;

    @SerializedName("start_time")
    private String startTime;

    public int getAppointmentId() {
        return appointmentId;
    }

    public int getPatientId() {
        return patientId;
    }

    public int getDoctorId() {
        return doctorId;
    }

    public int getSlotId() {
        return slotId;
    }

    public String getReason() {
        return reason;
    }

    public String getStatus() {
        return status;
    }

    public String getCreatedAt() {
        return createdAt;
    }

    public String getUpdatedAt() {
        return updatedAt;
    }

    public String getDoctorName() {
        return doctorName;
    }

    public void setDoctorName(String doctorName) {
        this.doctorName = doctorName;
    }

    public String getRoom() {
        return room;
    }

    public void setRoom(String room) {
        this.room = room;
    }

    public String getSlotDate() {
        return slotDate;
    }

    public void setSlotDate(String slotDate) {
        this.slotDate = slotDate;
    }

    public String getStartTime() {
        return startTime;
    }

    public void setStartTime(String startTime) {
        this.startTime = startTime;
    }

    public boolean isConfirmed() {
        return "CONFIRMED".equalsIgnoreCase(status);
    }

    public String getStatusCssClass() {
        if ("CONFIRMED".equalsIgnoreCase(status)) {
            return "status-confirmed";
        }
        if ("COMPLETED".equalsIgnoreCase(status)) {
            return "status-completed";
        }
        if ("CANCELLED".equalsIgnoreCase(status)) {
            return "status-cancelled";
        }
        return "status-default";
    }
}
