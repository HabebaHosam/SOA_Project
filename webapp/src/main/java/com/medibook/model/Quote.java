package com.medibook.model;

import com.google.gson.annotations.SerializedName;

import java.util.Locale;

/**
 * Price breakdown returned by Billing Service POST /api/billing/quote.
 */
public class Quote {

    @SerializedName("patient_id")
    private int patientId;

    @SerializedName("doctor_id")
    private int doctorId;

    @SerializedName("consultation_fee")
    private double consultationFee;

    @SerializedName("loyalty_discount")
    private double loyaltyDiscount;

    @SerializedName("insurance_plan")
    private String insurancePlan;

    @SerializedName("insurance_covered")
    private double insuranceCovered;

    @SerializedName("booking_fee")
    private double bookingFee;

    private double total;

    public int getPatientId() {
        return patientId;
    }

    public int getDoctorId() {
        return doctorId;
    }

    public double getConsultationFee() {
        return consultationFee;
    }

    public String getConsultationFeeLabel() {
        return formatEgp(consultationFee);
    }

    public double getLoyaltyDiscount() {
        return loyaltyDiscount;
    }

    public String getLoyaltyDiscountLabel() {
        return formatEgp(loyaltyDiscount);
    }

    public String getInsurancePlan() {
        return insurancePlan;
    }

    public String getInsurancePlanLabel() {
        return (insurancePlan == null || insurancePlan.isBlank()) ? "None" : insurancePlan;
    }

    public double getInsuranceCovered() {
        return insuranceCovered;
    }

    public String getInsuranceCoveredLabel() {
        return formatEgp(insuranceCovered);
    }

    public double getBookingFee() {
        return bookingFee;
    }

    public String getBookingFeeLabel() {
        return formatEgp(bookingFee);
    }

    public double getTotal() {
        return total;
    }

    public String getTotalLabel() {
        return formatEgp(total);
    }

    private static String formatEgp(double amount) {
        return String.format(Locale.US, "%.2f EGP", amount);
    }
}
