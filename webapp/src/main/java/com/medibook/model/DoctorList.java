package com.medibook.model;

import java.util.List;

public class DoctorList {

    private List<Doctor> doctors;

    public List<Doctor> getDoctors() {
        return doctors == null ? List.of() : doctors;
    }
}
