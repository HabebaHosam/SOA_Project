package com.medibook.servlet;

import com.medibook.config.ServiceConfig;
import com.medibook.http.ApiClient;
import com.medibook.http.ServiceResponse;
import com.medibook.model.BookingConfirmation;
import com.medibook.model.LoggedInPatient;

import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;

import java.io.IOException;
import java.util.LinkedHashMap;
import java.util.Map;

@WebServlet("/book")
public class BookServlet extends HttpServlet {

    private static final String APPOINTMENT_SERVICE = "Appointment service";
    public static final String CONFIRMATION_SESSION_ATTRIBUTE = "bookingConfirmation";

    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        if (!hasValidSession(request)) {
            response.sendRedirect(request.getContextPath() + "/login.jsp");
            return;
        }
        response.sendRedirect(request.getContextPath() + "/index");
    }

    @Override
    protected void doPost(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        HttpSession session = request.getSession(false);
        Integer patientId = getSessionPatientId(session);
        if (patientId == null) {
            response.sendRedirect(request.getContextPath() + "/login.jsp");
            return;
        }

        Integer doctorId = firstPositiveInt(request.getParameter("doctor_id"), request.getParameter("doctorId"));
        Integer slotId = firstPositiveInt(request.getParameter("slot_id"), request.getParameter("slotId"));
        String reason = trimOrEmpty(request.getParameter("reason"));

        if (doctorId == null || slotId == null) {
            forwardError(request, response, "VALIDATION_ERROR",
                    "A valid doctor and time slot are required to confirm a booking.", doctorId);
            return;
        }

        Map<String, Object> payload = new LinkedHashMap<>();
        payload.put("patient_id", patientId);
        payload.put("doctor_id", doctorId);
        payload.put("slot_id", slotId);
        payload.put("reason", reason);

        ServiceResponse apiResponse = ApiClient.getInstance().postJson(
                APPOINTMENT_SERVICE,
                ServiceConfig.APPOINTMENT_BASE_URL + "/api/appointments/book",
                payload);

        if (!apiResponse.isSuccess()) {
            forwardError(request, response, apiResponse.getErrorCode(), apiResponse.getErrorMessage(), doctorId);
            return;
        }

        BookingConfirmation confirmation = ApiClient.getInstance().fromJson(
                apiResponse.getBody(),
                BookingConfirmation.class);

        if (!isValidConfirmation(confirmation)) {
            forwardError(request, response, "HTTP_" + apiResponse.getStatusCode(),
                    "Appointment service returned an unexpected booking response.", doctorId);
            return;
        }

        session.setAttribute(CONFIRMATION_SESSION_ATTRIBUTE, confirmation);
        String notificationNote = confirmation.isNotificationSent()
                ? "Confirmation notification sent."
                : "Confirmation notification could not be delivered.";
        session.setAttribute("flashMessage",
                "Appointment #" + confirmation.getAppointmentId() + " confirmed. " + notificationNote);
        response.sendRedirect(request.getContextPath() + "/my-appointments");
    }

    private void forwardError(HttpServletRequest request, HttpServletResponse response,
                              String errorCode, String errorMessage, Integer doctorId)
            throws ServletException, IOException {
        request.setAttribute("errorCode", errorCode);
        request.setAttribute("errorMessage", errorMessage);
        if (doctorId != null) {
            request.setAttribute("retryUrl", request.getContextPath() + "/slots?doctorId=" + doctorId);
            request.setAttribute("retryLabel", "Choose another slot");
        }
        request.getRequestDispatcher("/error.jsp").forward(request, response);
    }

    private static boolean hasValidSession(HttpServletRequest request) {
        return getSessionPatientId(request.getSession(false)) != null;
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

    private static boolean isValidConfirmation(BookingConfirmation confirmation) {
        return confirmation != null
                && confirmation.getAppointmentId() > 0
                && confirmation.getDoctor() != null
                && confirmation.getSlot() != null
                && confirmation.getInvoice() != null;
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

    private static String trimOrEmpty(String value) {
        return value == null ? "" : value.trim();
    }
}
