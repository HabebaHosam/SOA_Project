package com.medibook.servlet;

import com.medibook.config.ServiceConfig;
import com.medibook.http.ApiClient;
import com.medibook.http.ServiceResponse;

import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;

import java.io.IOException;

@WebServlet("/cancel-appointment")
public class CancelServlet extends HttpServlet {

    private static final String APPOINTMENT_SERVICE = "Appointment service";

    @Override
    protected void doPost(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        HttpSession session = request.getSession(false);
        if (session == null || session.getAttribute(ServiceConfig.PATIENT_ID_ATTRIBUTE) == null) {
            response.sendRedirect(request.getContextPath() + "/login");
            return;
        }

        String rawId = trim(request.getParameter("appointmentId"));
        if (rawId == null) {
            rawId = trim(request.getParameter("appointment_id"));
        }

        String backUrl = request.getContextPath() + "/my-appointments";
        Integer appointmentId = positiveInt(rawId);
        if (appointmentId == null) {
            forwardError(
                    request,
                    response,
                    "VALIDATION_ERROR",
                    "A valid appointment ID is required to cancel an appointment.",
                    backUrl
            );
            return;
        }

        ServiceResponse cancelResponse = ApiClient.getInstance().put(
                APPOINTMENT_SERVICE,
                ServiceConfig.APPOINTMENT_BASE_URL + "/api/appointments/" + appointmentId + "/cancel"
        );
        if (!cancelResponse.isSuccess()) {
            forwardError(
                    request,
                    response,
                    cancelResponse.getErrorCode(),
                    cancelResponse.getErrorMessage(),
                    backUrl
            );
            return;
        }

        session.setAttribute("flashMessage", "Appointment #" + appointmentId + " has been cancelled.");
        response.sendRedirect(backUrl);
    }

    private void forwardError(HttpServletRequest request, HttpServletResponse response,
                              String errorCode, String errorMessage, String retryUrl)
            throws ServletException, IOException {
        request.setAttribute("errorCode", errorCode);
        request.setAttribute("errorMessage", errorMessage);
        request.setAttribute("retryUrl", retryUrl);
        request.setAttribute("retryLabel", "Back to my appointments");
        request.getRequestDispatcher("/error.jsp").forward(request, response);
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

    private static String trim(String value) {
        if (value == null) {
            return null;
        }
        String trimmed = value.trim();
        return trimmed.isEmpty() ? null : trimmed;
    }
}
