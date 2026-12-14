package com.medibook.servlet;

import com.medibook.config.ServiceConfig;
import com.medibook.http.ApiClient;
import com.medibook.http.ServiceResponse;
import com.medibook.model.Doctor;
import com.medibook.model.LoggedInPatient;
import com.medibook.model.Quote;
import com.medibook.model.Slot;

import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;

import java.io.IOException;
import java.util.LinkedHashMap;
import java.util.Map;

@WebServlet("/quote")
public class QuoteServlet extends HttpServlet {

    private static final String DOCTOR_SERVICE = "Doctor & Schedule service";
    private static final String BILLING_SERVICE = "Billing service";

    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        Integer patientId = getSessionPatientId(request.getSession(false));
        if (patientId == null) {
            response.sendRedirect(request.getContextPath() + "/login.jsp");
            return;
        }

        Integer doctorId = firstPositiveInt(request.getParameter("doctorId"), request.getParameter("doctor_id"));
        Integer slotId = firstPositiveInt(request.getParameter("slotId"), request.getParameter("slot_id"));

        if (doctorId == null || slotId == null) {
            forwardError(
                    request,
                    response,
                    "VALIDATION_ERROR",
                    "Choose a valid doctor and time slot before booking.",
                    doctorId
            );
            return;
        }

        ServiceResponse doctorResponse = ApiClient.getInstance().get(
                DOCTOR_SERVICE,
                ServiceConfig.DOCTOR_BASE_URL + "/api/doctors/" + doctorId
        );
        if (!doctorResponse.isSuccess()) {
            forwardError(
                    request,
                    response,
                    doctorResponse.getErrorCode(),
                    doctorResponse.getErrorMessage(),
                    null
            );
            return;
        }

        Doctor doctor = ApiClient.getInstance().fromJson(doctorResponse.getBody(), Doctor.class);
        if (doctor == null || doctor.getDoctorId() <= 0) {
            forwardError(
                    request,
                    response,
                    "HTTP_" + doctorResponse.getStatusCode(),
                    "Doctor & Schedule service returned an unexpected doctor response.",
                    null
            );
            return;
        }

        ServiceResponse slotResponse = ApiClient.getInstance().get(
                DOCTOR_SERVICE,
                ServiceConfig.DOCTOR_BASE_URL + "/api/slots/" + slotId
        );
        if (!slotResponse.isSuccess()) {
            forwardError(
                    request,
                    response,
                    slotResponse.getErrorCode(),
                    slotResponse.getErrorMessage(),
                    doctorId
            );
            return;
        }

        Slot slot = ApiClient.getInstance().fromJson(slotResponse.getBody(), Slot.class);
        if (slot == null || slot.getSlotId() <= 0) {
            forwardError(
                    request,
                    response,
                    "HTTP_" + slotResponse.getStatusCode(),
                    "Doctor & Schedule service returned an unexpected slot response.",
                    doctorId
            );
            return;
        }

        if (slot.getDoctorId() != doctorId) {
            forwardError(
                    request,
                    response,
                    "VALIDATION_ERROR",
                    "The selected slot does not belong to the chosen doctor.",
                    doctorId
            );
            return;
        }

        if (!"AVAILABLE".equalsIgnoreCase(slot.getStatus())) {
            forwardError(
                    request,
                    response,
                    "SLOT_NOT_AVAILABLE",
                    "This slot is no longer available. Please choose another time.",
                    doctorId
            );
            return;
        }

        Map<String, Object> payload = new LinkedHashMap<>();
        payload.put("patient_id", patientId);
        payload.put("doctor_id", doctorId);

        ServiceResponse quoteResponse = ApiClient.getInstance().postJson(
                BILLING_SERVICE,
                ServiceConfig.BILLING_BASE_URL + "/api/billing/quote",
                payload
        );
        if (!quoteResponse.isSuccess()) {
            forwardError(
                    request,
                    response,
                    quoteResponse.getErrorCode(),
                    quoteResponse.getErrorMessage(),
                    doctorId
            );
            return;
        }

        Quote quote = ApiClient.getInstance().fromJson(quoteResponse.getBody(), Quote.class);
        if (quote == null || quote.getDoctorId() <= 0) {
            forwardError(
                    request,
                    response,
                    "HTTP_" + quoteResponse.getStatusCode(),
                    "Billing service returned an unexpected quote response.",
                    doctorId
            );
            return;
        }

        request.setAttribute("pageReady", Boolean.TRUE);
        request.setAttribute("doctor", doctor);
        request.setAttribute("slot", slot);
        request.setAttribute("quote", quote);
        request.getRequestDispatcher("/book.jsp").forward(request, response);
    }

    @Override
    protected void doPost(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        doGet(request, response);
    }

    private void forwardError(HttpServletRequest request, HttpServletResponse response,
                              String errorCode, String errorMessage, Integer doctorId)
            throws ServletException, IOException {
        request.setAttribute("errorCode", errorCode);
        request.setAttribute("errorMessage", errorMessage);
        if (doctorId != null) {
            request.setAttribute("retryUrl", request.getContextPath() + "/slots?doctorId=" + doctorId);
            request.setAttribute("retryLabel", "Back to available slots");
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

    private static Integer firstPositiveInt(String primary, String fallback) {
        Integer first = positiveInt(primary);
        return first != null ? first : positiveInt(fallback);
    }

    private static Integer positiveInt(String raw) {
        if (raw == null || !raw.matches("[1-9]\\d{0,8}")) {
            return null;
        }
        try {
            int value = Integer.parseInt(raw);
            return value > 0 ? value : null;
        } catch (NumberFormatException ex) {
            return null;
        }
    }
}
