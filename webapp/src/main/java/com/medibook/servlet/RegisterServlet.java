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

@WebServlet("/register")
public class RegisterServlet extends HttpServlet {

    private static final String PATIENT_SERVICE = "Patient service";

    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        if (currentPatient(request) != null) {
            response.sendRedirect(request.getContextPath() + "/index");
            return;
        }
        request.getRequestDispatcher("/register.jsp").forward(request, response);
    }

    @Override
    protected void doPost(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        String name = trim(request.getParameter("name"));
        String email = trim(request.getParameter("email"));
        String phone = trim(request.getParameter("phone"));
        String password = request.getParameter("password");
        String confirmPassword = request.getParameter("confirmPassword");
        String insurancePlan = trim(request.getParameter("insurancePlan"));

        if (name == null || email == null || phone == null || password == null || password.isEmpty()) {
            forwardError(request, response, "VALIDATION_ERROR",
                    "Name, email, phone, and password are required.");
            return;
        }
        if (confirmPassword == null || !password.equals(confirmPassword)) {
            forwardError(request, response, "VALIDATION_ERROR", "Passwords do not match.");
            return;
        }

        Map<String, Object> payload = new LinkedHashMap<>();
        payload.put("name", name);
        payload.put("email", email);
        payload.put("phone", phone);
        payload.put("password", password);
        if (insurancePlan != null) {
            payload.put("insurance_plan_code", insurancePlan);
        }

        ServiceResponse result = ApiClient.getInstance().postJson(
                PATIENT_SERVICE,
                ServiceConfig.PATIENT_BASE_URL + "/api/patients/register",
                payload);

        if (!result.isSuccess()) {
            forwardError(request, response, result.getErrorCode(), result.getErrorMessage());
            return;
        }

        PatientProfile profile = ApiClient.getInstance().fromJson(result.getBody(), PatientProfile.class);
        if (profile == null || profile.getPatientId() <= 0) {
            forwardError(request, response, "HTTP_" + result.getStatusCode(),
                    "Patient service returned an unexpected registration response.");
            return;
        }

        String patientName = profile.getName() == null ? name : profile.getName();
        String patientEmail = profile.getEmail() == null ? email : profile.getEmail();
        startSession(request, new LoggedInPatient(profile.getPatientId(), patientName, patientEmail));
        request.getSession().setAttribute("flashMessage", "Welcome, " + patientName + ". Your account is ready.");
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
        request.getRequestDispatcher("/register.jsp").forward(request, response);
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
