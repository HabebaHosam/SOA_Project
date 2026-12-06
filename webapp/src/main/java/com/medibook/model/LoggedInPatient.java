package com.medibook.model;

import java.io.Serializable;

public class LoggedInPatient implements Serializable {

    private static final long serialVersionUID = 1L;

    private final int patientId;
    private final String name;
    private final String email;

    public LoggedInPatient(int patientId, String name, String email) {
        this.patientId = patientId;
        this.name = name;
        this.email = email;
    }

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
