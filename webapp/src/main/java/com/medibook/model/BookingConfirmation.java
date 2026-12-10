package com.medibook.model;

import com.google.gson.annotations.SerializedName;

import java.io.Serializable;
import java.util.Locale;

/**
 * Response payload returned by Appointment Service POST /api/appointments/book.
 */
public class BookingConfirmation implements Serializable {

    private static final long serialVersionUID = 1L;

    @SerializedName("appointment_id")
    private int appointmentId;

    private String status;
    private BookedDoctor doctor;
    private BookedSlot slot;
    private BookedInvoice invoice;
    private String notification;

    public int getAppointmentId() {
        return appointmentId;
    }

    public String getStatus() {
        return status;
    }

    public BookedDoctor getDoctor() {
        return doctor;
    }

    public BookedSlot getSlot() {
        return slot;
    }

    public BookedInvoice getInvoice() {
        return invoice;
    }

    public String getNotification() {
        return notification;
    }

    public boolean isNotificationSent() {
        return "SENT".equalsIgnoreCase(notification);
    }

    public String getTotalLabel() {
        return invoice == null ? "0.00 EGP" : formatMoney(invoice.getTotal());
    }

    public String getInsuranceCoveredLabel() {
        return invoice == null ? "0.00 EGP" : formatMoney(invoice.getInsuranceCovered());
    }

    public String getBookingFeeLabel() {
        return invoice == null ? "0.00 EGP" : formatMoney(invoice.getBookingFee());
    }

    private static String formatMoney(double amount) {
        return String.format(Locale.US, "%.2f EGP", amount);
    }

    public static class BookedDoctor implements Serializable {

        private static final long serialVersionUID = 1L;

        @SerializedName("doctor_id")
        private int doctorId;

        private String name;
        private String room;

        public int getDoctorId() {
            return doctorId;
        }

        public String getName() {
            return name;
        }

        public String getRoom() {
            return room;
        }
    }

    public static class BookedSlot implements Serializable {

        private static final long serialVersionUID = 1L;

        @SerializedName("slot_id")
        private int slotId;

        @SerializedName("slot_date")
        private String slotDate;

        @SerializedName("start_time")
        private String startTime;

        public int getSlotId() {
            return slotId;
        }

        public String getSlotDate() {
            return slotDate;
        }

        public String getStartTime() {
            return startTime;
        }
    }

    public static class BookedInvoice implements Serializable {

        private static final long serialVersionUID = 1L;

        private double total;

        @SerializedName("insurance_covered")
        private double insuranceCovered;

        @SerializedName("booking_fee")
        private double bookingFee;

        public double getTotal() {
            return total;
        }

        public double getInsuranceCovered() {
            return insuranceCovered;
        }

        public double getBookingFee() {
            return bookingFee;
        }
    }
}
