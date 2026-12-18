package com.medibook.servlet;

import com.medibook.config.ServiceConfig;
import com.medibook.http.ApiClient;
import com.medibook.http.ServiceResponse;
import com.medibook.model.Doctor;
import com.medibook.model.LoggedInPatient;
import com.medibook.model.RescheduleResult;
import com.medibook.model.Slot;
import com.medibook.model.SlotGrouper;
import com.medibook.model.SlotList;

import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;

import java.io.IOException;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

@WebServlet("/reschedule")
public class RescheduleServlet extends HttpServlet {

    private static final String APPOINTMENT_SERVICE = "Appointment service";
    private static final String DOCTOR_SERVICE = "Doctor & Schedule service";
    public static final String RESCHEDULE_FLASH_ATTRIBUTE = "rescheduleSuccess";

    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        HttpSession session = request.getSession(false);
        Integer sessionPatientId = getSessionPatientId(session);
        if (sessionPatientId == null) {
            response.sendRedirect(request.getContextPath() + "/login.jsp");
            return;
        }

        pullFlash(request, session);

        Integer appointmentId = firstPositiveInt(
                request.getParameter("appointmentId"),
                request.getParameter("appointment_id"));
        if (appointmentId == null) {
            forwardError(request, response, "VALIDATION_ERROR",
                    "A valid appointment ID is required to reschedule.", null, null);
            return;
        }

        ServiceResponse apptResponse = ApiClient.getInstance().get(
                APPOINTMENT_SERVICE,
                ServiceConfig.APPOINTMENT_BASE_URL + "/api/appointments/" + appointmentId);
        if (!apptResponse.isSuccess()) {
            forwardError(request, response, apptResponse.getErrorCode(),
                    apptResponse.getErrorMessage(), null, null);
            return;
        }

        RescheduleResult appointment = ApiClient.getInstance().fromJson(
                apptResponse.getBody(), RescheduleResult.class);
        if (appointment == null || appointment.getAppointmentId() <= 0 || appointment.getDoctorId() <= 0) {
            forwardError(request, response, "HTTP_" + apptResponse.getStatusCode(),
                    "Appointment service returned an unexpected response.", null, null);
            return;
        }

        if (appointment.getPatientId() != sessionPatientId) {
            forwardError(request, response, "VALIDATION_ERROR",
                    "You can only reschedule your own appointments.", null, null);
            return;
        }

        if (!"CONFIRMED".equalsIgnoreCase(appointment.getStatus())) {
            forwardError(request, response, "INVALID_STATUS",
                    "Only CONFIRMED appointments can be rescheduled.", null, null);
            return;
        }

        ServiceResponse doctorResponse = ApiClient.getInstance().get(
                DOCTOR_SERVICE,
                ServiceConfig.DOCTOR_BASE_URL + "/api/doctors/" + appointment.getDoctorId());
        if (!doctorResponse.isSuccess()) {
            forwardError(request, response, doctorResponse.getErrorCode(),
                    doctorResponse.getErrorMessage(), null, null);
            return;
        }
        Doctor doctor = ApiClient.getInstance().fromJson(doctorResponse.getBody(), Doctor.class);
        if (doctor == null || doctor.getDoctorId() <= 0) {
            forwardError(request, response, "HTTP_" + doctorResponse.getStatusCode(),
                    "Doctor & Schedule service returned an unexpected doctor response.", null, null);
            return;
        }

        Slot currentSlot = loadCurrentSlot(appointment.getSlotId());

        ServiceResponse slotsResponse = ApiClient.getInstance().get(
                DOCTOR_SERVICE,
                ServiceConfig.DOCTOR_BASE_URL + "/api/doctors/" + appointment.getDoctorId() + "/slots");
        if (!slotsResponse.isSuccess()) {
            forwardError(request, response, slotsResponse.getErrorCode(),
                    slotsResponse.getErrorMessage(), null, null);
            return;
        }
        SlotList slotList = ApiClient.getInstance().fromJson(slotsResponse.getBody(), SlotList.class);
        if (slotList == null) {
            forwardError(request, response, "HTTP_" + slotsResponse.getStatusCode(),
                    "Doctor & Schedule service returned an unexpected slots response.", null, null);
            return;
        }

        List<Slot> availableSlots = new ArrayList<>();
        for (Slot slot : slotList.getSlots()) {
            if (slot != null
                    && slot.getSlotId() != appointment.getSlotId()
                    && (slot.getStatus() == null || "AVAILABLE".equalsIgnoreCase(slot.getStatus()))) {
                availableSlots.add(slot);
            }
        }

        request.setAttribute("pageReady", Boolean.TRUE);
        request.setAttribute("appointment", appointment);
        request.setAttribute("doctor", doctor);
        request.setAttribute("currentSlot", currentSlot);
        request.setAttribute("slotDays", SlotGrouper.byDate(availableSlots));
        request.getRequestDispatcher("/reschedule.jsp").forward(request, response);
    }

    @Override
    protected void doPost(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        HttpSession session = request.getSession(false);
        Integer sessionPatientId = getSessionPatientId(session);
        if (sessionPatientId == null) {
            response.sendRedirect(request.getContextPath() + "/login.jsp");
            return;
        }

        Integer appointmentId = firstPositiveInt(
                request.getParameter("appointment_id"),
                request.getParameter("appointmentId"));
        Integer newSlotId = firstPositiveInt(
                request.getParameter("new_slot_id"),
                request.getParameter("newSlotId"));

        String retryUrl = appointmentId != null
                ? request.getContextPath() + "/reschedule?appointmentId=" + appointmentId
                : null;
        String retryLabel = appointmentId != null ? "Back to reschedule" : null;

        if (appointmentId == null || newSlotId == null) {
            forwardError(request, response, "VALIDATION_ERROR",
                    "Please choose a valid appointment and a new time slot.",
                    retryUrl, retryLabel);
            return;
        }

        Map<String, Object> payload = new LinkedHashMap<>();
        payload.put("new_slot_id", newSlotId);

        ServiceResponse apiResponse = ApiClient.getInstance().putJson(
                APPOINTMENT_SERVICE,
                ServiceConfig.APPOINTMENT_BASE_URL + "/api/appointments/" + appointmentId + "/reschedule",
                payload);

        if (!apiResponse.isSuccess()) {
            forwardError(request, response, apiResponse.getErrorCode(),
                    apiResponse.getErrorMessage(), retryUrl, retryLabel);
            return;
        }

        RescheduleResult result = ApiClient.getInstance().fromJson(
                apiResponse.getBody(), RescheduleResult.class);
        if (result == null || result.getAppointmentId() <= 0 || result.getSlot() == null) {
            forwardError(request, response, "HTTP_" + apiResponse.getStatusCode(),
                    "Appointment service returned an unexpected reschedule response.",
                    retryUrl, retryLabel);
            return;
        }

        session.setAttribute(RESCHEDULE_FLASH_ATTRIBUTE, result);

        String returnTo = request.getParameter("returnTo");
        if ("my-appointments".equalsIgnoreCase(returnTo)) {
            String notificationLabel = result.getNotification() == null ? "FAILED" : result.getNotification();
            session.setAttribute("flashMessage",
                    "Appointment #" + appointmentId + " rescheduled to "
                            + result.getSlot().getSlotDate() + " at " + result.getSlot().getStartTime()
                            + " (Notification: " + notificationLabel + "). Invoice remains unchanged.");
            response.sendRedirect(request.getContextPath() + "/my-appointments");
            return;
        }
        response.sendRedirect(request.getContextPath() + "/reschedule?appointmentId=" + appointmentId);
    }

    private Slot loadCurrentSlot(int slotId) {
        if (slotId <= 0) {
            return null;
        }
        ServiceResponse slotResponse = ApiClient.getInstance().get(
                DOCTOR_SERVICE,
                ServiceConfig.DOCTOR_BASE_URL + "/api/slots/" + slotId);
        if (!slotResponse.isSuccess()) {
            return null;
        }
        return ApiClient.getInstance().fromJson(slotResponse.getBody(), Slot.class);
    }

    private void pullFlash(HttpServletRequest request, HttpSession session) {
        if (session == null) {
            return;
        }
        Object flash = session.getAttribute(RESCHEDULE_FLASH_ATTRIBUTE);
        if (flash instanceof RescheduleResult) {
            request.setAttribute(RESCHEDULE_FLASH_ATTRIBUTE, flash);
            session.removeAttribute(RESCHEDULE_FLASH_ATTRIBUTE);
        }
    }

    private void forwardError(HttpServletRequest request, HttpServletResponse response,
                              String errorCode, String errorMessage,
                              String retryUrl, String retryLabel)
            throws ServletException, IOException {
        request.setAttribute("errorCode", errorCode);
        request.setAttribute("errorMessage", errorMessage);
        if (retryUrl != null) {
            request.setAttribute("retryUrl", retryUrl);
            request.setAttribute("retryLabel", retryLabel);
        }
        request.getRequestDispatcher("/error.jsp").forward(request, response);
    }

    private static Integer getSessionPatientId(HttpSession session) {
        if (session == null) {
            return null;
        }
        Object idAttr = session.getAttribute(ServiceConfig.PATIENT_ID_ATTRIBUTE);
        Object patientAttr = session.getAttribute(ServiceConfig.PATIENT_ATTRIBUTE);
        if (!(idAttr instanceof Integer) || !(patientAttr instanceof LoggedInPatient)) {
            return null;
        }
        int id = (Integer) idAttr;
        return id > 0 ? id : null;
    }

    private static Integer firstPositiveInt(String first, String second) {
        Integer value = positiveInt(first);
        return value != null ? value : positiveInt(second);
    }

    private static Integer positiveInt(String raw) {
        if (raw == null) {
            return null;
        }
        String trimmed = raw.trim();
        if (!trimmed.matches("[1-9]\\d{0,8}")) {
            return null;
        }
        try {
            int value = Integer.parseInt(trimmed);
            return value > 0 ? value : null;
        } catch (NumberFormatException ex) {
            return null;
        }
    }
}
