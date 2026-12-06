package com.medibook.model;

import com.google.gson.annotations.SerializedName;

/** JSON body returned by patient registration and login. */
public class PatientProfile {

    @SerializedName("patient_id")
    private int patientId;

    private String name;
    private String email;

    public int getPatientId() {
        return patientId;
    }

    public String getName() {
        return name;
    }

    public String getEmail() {
        return email;
    }
}
