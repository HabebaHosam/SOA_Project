package com.medibook.servlet;

import com.medibook.config.ServiceConfig;
import com.medibook.http.ApiClient;
import com.medibook.http.ServiceResponse;
import com.medibook.model.Doctor;
import com.medibook.model.DoctorList;
import com.medibook.model.PatientAppointment;
import com.medibook.model.PatientAppointmentsResponse;
import com.medibook.model.Slot;

import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;

import java.io.IOException;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * Loads the signed-in patient's appointments from Patient Service and enriches
 * doctor and slot metadata from Doctor &amp; Schedule Service for my-appointments.jsp.
 */
@WebServlet("/my-appointments")
public class MyAppointmentsServlet extends HttpServlet {

    private static final String PATIENT_SERVICE = "Patient service";
    private static final String DOCTOR_SERVICE = "Doctor & Schedule service";

    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        HttpSession session = request.getSession(false);
        Integer patientId = getSessionPatientId(session);
        if (patientId == null) {
            response.sendRedirect(request.getContextPath() + "/login.jsp");
            return;
        }

        pullFlash(request, session);

        ServiceResponse apiResponse = ApiClient.getInstance().get(
                PATIENT_SERVICE,
                ServiceConfig.PATIENT_BASE_URL + "/api/patients/" + patientId + "/appointments"
        );
        if (!apiResponse.isSuccess()) {
            forwardError(request, response, apiResponse.getErrorCode(), apiResponse.getErrorMessage());
            return;
        }

        PatientAppointmentsResponse payload = ApiClient.getInstance().fromJson(
                apiResponse.getBody(),
                PatientAppointmentsResponse.class
        );
        if (payload == null || payload.getPatientId() <= 0) {
            forwardError(
                    request,
                    response,
                    "HTTP_" + apiResponse.getStatusCode(),
                    "Patient service returned an unexpected response."
            );
            return;
        }

        List<PatientAppointment> appointments = payload.getAppointments();
        if (!appointments.isEmpty() && !enrichAppointments(request, response, appointments)) {
            return;
        }

        request.setAttribute("pageReady", Boolean.TRUE);
        request.setAttribute("patientProfile", payload);
        request.setAttribute("appointments", appointments);
        request.getRequestDispatcher("/my-appointments.jsp").forward(request, response);
    }

    private boolean enrichAppointments(HttpServletRequest request, HttpServletResponse response,
                                       List<PatientAppointment> appointments)
            throws ServletException, IOException {
        boolean needsDoctorDetails = false;
        for (PatientAppointment appt : appointments) {
            if (isBlank(appt.getDoctorName()) || isBlank(appt.getRoom())) {
                needsDoctorDetails = true;
                break;
            }
        }

        Map<Integer, Doctor> doctorsById = new HashMap<>();
        if (needsDoctorDetails) {
            ServiceResponse doctorsResponse = ApiClient.getInstance().get(
                    DOCTOR_SERVICE,
                    ServiceConfig.DOCTOR_BASE_URL + "/api/doctors"
            );
            if (!doctorsResponse.isSuccess()) {
                forwardError(request, response, doctorsResponse.getErrorCode(), doctorsResponse.getErrorMessage());
                return false;
            }

            DoctorList doctorList = ApiClient.getInstance().fromJson(doctorsResponse.getBody(), DoctorList.class);
            if (doctorList == null) {
                forwardError(
                        request,
                        response,
                        "HTTP_" + doctorsResponse.getStatusCode(),
                        "Doctor & Schedule service returned an unexpected response."
                );
                return false;
            }
            for (Doctor doctor : doctorList.getDoctors()) {
                doctorsById.put(doctor.getDoctorId(), doctor);
            }
        }

        Map<Integer, Slot> slotsById = new HashMap<>();
        for (PatientAppointment appt : appointments) {
            Doctor doctor = doctorsById.get(appt.getDoctorId());
            if (doctor != null) {
                if (isBlank(appt.getDoctorName())) {
                    appt.setDoctorName(doctor.getName());
                }
                if (isBlank(appt.getRoom())) {
                    appt.setRoom(doctor.getRoom());
                }
            }
            if (isBlank(appt.getDoctorName())) {
                appt.setDoctorName("Doctor #" + appt.getDoctorId());
            }

            if ((isBlank(appt.getSlotDate()) || isBlank(appt.getStartTime())) && appt.getSlotId() > 0) {
                Slot slot = slotsById.get(appt.getSlotId());
                if (slot == null) {
                    ServiceResponse slotResponse = ApiClient.getInstance().get(
                            DOCTOR_SERVICE,
                            ServiceConfig.DOCTOR_BASE_URL + "/api/slots/" + appt.getSlotId()
                    );
                    if (!slotResponse.isSuccess()) {
                        forwardError(request, response, slotResponse.getErrorCode(), slotResponse.getErrorMessage());
                        return false;
                    }
                    slot = ApiClient.getInstance().fromJson(slotResponse.getBody(), Slot.class);
                    if (slot == null || slot.getSlotId() <= 0) {
                        forwardError(
                                request,
                                response,
                                "HTTP_" + slotResponse.getStatusCode(),
                                "Doctor & Schedule service returned an unexpected slot response."
                        );
                        return false;
                    }
                    slotsById.put(appt.getSlotId(), slot);
                }
                if (isBlank(appt.getSlotDate())) {
                    appt.setSlotDate(slot.getSlotDate());
                }
                if (isBlank(appt.getStartTime())) {
                    appt.setStartTime(slot.getStartTime());
                }
            }
        }

        return true;
    }

    private void forwardError(HttpServletRequest request, HttpServletResponse response,
                              String errorCode, String errorMessage)
            throws ServletException, IOException {
        request.setAttribute("errorCode", errorCode);
        request.setAttribute("errorMessage", errorMessage);
        request.setAttribute("retryUrl", request.getContextPath() + "/my-appointments");
        request.setAttribute("retryLabel", "Try again");
        request.getRequestDispatcher("/error.jsp").forward(request, response);
    }

    private static void pullFlash(HttpServletRequest request, HttpSession session) {
        if (session == null) {
            return;
        }
        Object flash = session.getAttribute("flashMessage");
        if (flash instanceof String && !((String) flash).isBlank()) {
            request.setAttribute("flashMessage", flash);
            session.removeAttribute("flashMessage");
        }
    }

    private static Integer getSessionPatientId(HttpSession session) {
        if (session == null) {
            return null;
        }
        Object idAttr = session.getAttribute(ServiceConfig.PATIENT_ID_ATTRIBUTE);
        if (!(idAttr instanceof Integer)) {
            return null;
        }
        int id = (Integer) idAttr;
        return id > 0 ? id : null;
    }

    private static boolean isBlank(String value) {
        return value == null || value.isBlank();
    }
}
