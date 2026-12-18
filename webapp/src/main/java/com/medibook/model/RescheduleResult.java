package com.medibook.model;

import com.google.gson.annotations.SerializedName;

import java.io.Serializable;

/**
 * Response payload for GET /api/appointments/{id} and PUT /api/appointments/{id}/reschedule.
 */
public class RescheduleResult implements Serializable {

    private static final long serialVersionUID = 1L;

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
    private BookingConfirmation.BookedSlot slot;
    private String notification;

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

    public BookingConfirmation.BookedSlot getSlot() {
        return slot;
    }

    public String getNotification() {
        return notification;
    }

    public boolean isNotificationSent() {
        return "SENT".equalsIgnoreCase(notification);
    }
}
