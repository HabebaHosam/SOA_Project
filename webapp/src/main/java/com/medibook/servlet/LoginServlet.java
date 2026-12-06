package com.medibook.servlet;

import com.medibook.config.ServiceConfig;
import com.medibook.http.ApiClient;
import com.medibook.http.ServiceResponse;
import com.medibook.model.LoggedInPatient;
import com.medibook.model.PatientProfile;

import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;

import java.io.IOException;
import java.util.LinkedHashMap;
import java.util.Map;

@WebServlet("/login")
public class LoginServlet extends HttpServlet {

    private static final String PATIENT_SERVICE = "Patient service";

    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        if (currentPatient(request) != null) {
            response.sendRedirect(request.getContextPath() + "/index");
            return;
        }
        request.getRequestDispatcher("/login.jsp").forward(request, response);
    }

    @Override
    protected void doPost(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        String email = trim(request.getParameter("email"));
        String password = request.getParameter("password");

        if (email == null || password == null || password.isEmpty()) {
            forwardError(request, response, "VALIDATION_ERROR", "Email and password are required.");
            return;
        }

        Map<String, String> payload = new LinkedHashMap<>();
        payload.put("email", email);
        payload.put("password", password);

        ServiceResponse result = ApiClient.getInstance().postJson(
                PATIENT_SERVICE,
                ServiceConfig.PATIENT_BASE_URL + "/api/patients/login",
                payload);

        if (!result.isSuccess()) {
            forwardError(request, response, result.getErrorCode(), result.getErrorMessage());
            return;
        }

        PatientProfile profile = ApiClient.getInstance().fromJson(result.getBody(), PatientProfile.class);
        if (profile == null || profile.getPatientId() <= 0) {
            forwardError(request, response, "HTTP_" + result.getStatusCode(),
                    "Patient service returned an unexpected login response.");
            return;
        }

        String patientName = profile.getName() == null ? email : profile.getName();
        startSession(request, new LoggedInPatient(profile.getPatientId(), patientName, email));
        response.sendRedirect(request.getContextPath() + "/index");
    }

    private void startSession(HttpServletRequest request, LoggedInPatient patient) {
        HttpSession existing = request.getSession(false);
        if (existing != null) {
            existing.invalidate();
        }
        HttpSession session = request.getSession(true);
        session.setAttribute(ServiceConfig.PATIENT_ID_ATTRIBUTE, patient.getPatientId());
        session.setAttribute(ServiceConfig.PATIENT_ATTRIBUTE, patient);
    }

    private void forwardError(HttpServletRequest request, HttpServletResponse response,
                              String code, String message) throws ServletException, IOException {
        request.setAttribute("errorCode", code);
        request.setAttribute("errorMessage", message);
        request.getRequestDispatcher("/login.jsp").forward(request, response);
    }

    private LoggedInPatient currentPatient(HttpServletRequest request) {
        HttpSession session = request.getSession(false);
        if (session == null) {
            return null;
        }
        Object value = session.getAttribute(ServiceConfig.PATIENT_ATTRIBUTE);
        return value instanceof LoggedInPatient ? (LoggedInPatient) value : null;
    }

    private static String trim(String value) {
        if (value == null) {
            return null;
        }
        String trimmed = value.trim();
        return trimmed.isEmpty() ? null : trimmed;
    }
}
