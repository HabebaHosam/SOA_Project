package com.medibook.model;

import com.google.gson.annotations.SerializedName;

import java.util.List;

public class DoctorAppointmentList {

    @SerializedName("doctor_id")
    private int doctorId;

    private String date;
    private List<DoctorAppointment> appointments;
    private int count;

    public int getDoctorId() {
        return doctorId;
    }

    public String getDate() {
        return date;
    }

    public List<DoctorAppointment> getAppointments() {
        return appointments == null ? List.of() : appointments;
    }

    public int getCount() {
        return count;
    }
}
