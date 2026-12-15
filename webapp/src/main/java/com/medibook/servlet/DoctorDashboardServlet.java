package com.medibook.servlet;

import com.medibook.config.ServiceConfig;
import com.medibook.http.ApiClient;
import com.medibook.http.ServiceResponse;
import com.medibook.model.DoctorAppointmentList;
import com.medibook.model.DoctorList;

import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;

import java.io.IOException;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.time.LocalDate;
import java.time.format.DateTimeParseException;
import java.util.List;

@WebServlet("/doctor")
public class DoctorDashboardServlet extends HttpServlet {

    private static final String DOCTOR_SERVICE = "Doctor & Schedule service";
    private static final String APPOINTMENT_SERVICE = "Appointment service";
    private static final String DEFAULT_DATE = "2026-12-27";

    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        request.setAttribute("pageReady", Boolean.TRUE);
        pullFlash(request);

        ServiceResponse doctorsResponse = ApiClient.getInstance().get(
                DOCTOR_SERVICE,
                ServiceConfig.DOCTOR_BASE_URL + "/api/doctors"
        );
        if (!doctorsResponse.isSuccess()) {
            forwardError(request, response, doctorsResponse.getErrorCode(), doctorsResponse.getErrorMessage(), null);
            return;
        }

        DoctorList doctorList = ApiClient.getInstance().fromJson(doctorsResponse.getBody(), DoctorList.class);
        if (doctorList == null) {
            forwardError(
                    request,
                    response,
                    "HTTP_" + doctorsResponse.getStatusCode(),
                    "Doctor & Schedule service returned an unexpected response.",
                    null
            );
            return;
        }
        request.setAttribute("doctors", doctorList.getDoctors());

        String rawDoctorId = trim(request.getParameter("doctorId"));
        String rawDate = trim(request.getParameter("date"));
        request.setAttribute("selectedDate", rawDate != null ? rawDate : DEFAULT_DATE);

        if (rawDoctorId == null && rawDate == null) {
            request.setAttribute("hasFilter", Boolean.FALSE);
            request.setAttribute("appointments", List.of());
            request.getRequestDispatcher("/doctor.jsp").forward(request, response);
            return;
        }

        if (rawDate == null || !isValidIsoDate(rawDate)) {
            forwardError(
                    request,
                    response,
                    "VALIDATION_ERROR",
                    "Please choose a valid date (YYYY-MM-DD).",
                    request.getContextPath() + "/doctor"
            );
            return;
        }

        Integer doctorId = null;
        if (rawDoctorId != null) {
            doctorId = positiveInt(rawDoctorId);
            if (doctorId == null) {
                forwardError(
                        request,
                        response,
                        "VALIDATION_ERROR",
                        "Please choose a valid doctor.",
                        request.getContextPath() + "/doctor"
                );
                return;
            }
        }

        request.setAttribute("hasFilter", Boolean.TRUE);
        if (doctorId != null) {
            request.setAttribute("selectedDoctorId", doctorId);
        }

        StringBuilder urlBuilder = new StringBuilder(ServiceConfig.APPOINTMENT_BASE_URL)
                .append("/api/appointments?date=")
                .append(URLEncoder.encode(rawDate, StandardCharsets.UTF_8));
        if (doctorId != null) {
            urlBuilder.append("&doctor_id=").append(doctorId);
        }
        String url = urlBuilder.toString();

        ServiceResponse apptResponse = ApiClient.getInstance().get(APPOINTMENT_SERVICE, url);
        if (!apptResponse.isSuccess()) {
            forwardError(
                    request,
                    response,
                    apptResponse.getErrorCode(),
                    apptResponse.getErrorMessage(),
                    request.getContextPath() + "/doctor"
            );
            return;
        }

        DoctorAppointmentList apptList = ApiClient.getInstance().fromJson(
                apptResponse.getBody(),
                DoctorAppointmentList.class
        );
        if (apptList == null) {
            forwardError(
                    request,
                    response,
                    "HTTP_" + apptResponse.getStatusCode(),
                    "Appointment service returned an unexpected response.",
                    request.getContextPath() + "/doctor"
            );
            return;
        }

        request.setAttribute("appointments", apptList.getAppointments());
        request.getRequestDispatcher("/doctor.jsp").forward(request, response);
    }

    @Override
    protected void doPost(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        Integer appointmentId = positiveInt(trim(request.getParameter("appointmentId")));
        Integer doctorId = positiveInt(trim(request.getParameter("doctorId")));
        String date = trim(request.getParameter("date"));

        String backUrl = buildBackUrl(request.getContextPath(), doctorId, date);

        if (appointmentId == null) {
            forwardError(
                    request,
                    response,
                    "VALIDATION_ERROR",
                    "A valid appointment ID is required to mark a visit completed.",
                    backUrl
            );
            return;
        }

        ServiceResponse completeResponse = ApiClient.getInstance().put(
                APPOINTMENT_SERVICE,
                ServiceConfig.APPOINTMENT_BASE_URL + "/api/appointments/" + appointmentId + "/complete"
        );
        if (!completeResponse.isSuccess()) {
            forwardError(
                    request,
                    response,
                    completeResponse.getErrorCode(),
                    completeResponse.getErrorMessage(),
                    backUrl
            );
            return;
        }

        HttpSession session = request.getSession(false);
        if (session != null) {
            session.setAttribute("flashMessage", "Appointment #" + appointmentId + " marked as completed.");
        }
        response.sendRedirect(backUrl);
    }

    private void forwardError(HttpServletRequest request, HttpServletResponse response,
                              String errorCode, String errorMessage, String retryUrl)
            throws ServletException, IOException {
        request.setAttribute("errorCode", errorCode);
        request.setAttribute("errorMessage", errorMessage);
        if (retryUrl != null) {
            request.setAttribute("retryUrl", retryUrl);
            request.setAttribute("retryLabel", "Back to doctor dashboard");
        }
        request.getRequestDispatcher("/error.jsp").forward(request, response);
    }

    private void pullFlash(HttpServletRequest request) {
        HttpSession session = request.getSession(false);
        if (session == null) {
            return;
        }
        Object flash = session.getAttribute("flashMessage");
        if (flash instanceof String && !((String) flash).isBlank()) {
            request.setAttribute("flashMessage", flash);
            session.removeAttribute("flashMessage");
        }
    }

    private static String buildBackUrl(String contextPath, Integer doctorId, String date) {
        if (date == null || !isValidIsoDate(date)) {
            return contextPath + "/doctor";
        }
        String base = contextPath + "/doctor?date=" + URLEncoder.encode(date, StandardCharsets.UTF_8);
        return doctorId == null ? base : base + "&doctorId=" + doctorId;
    }

    private static boolean isValidIsoDate(String value) {
        try {
            LocalDate.parse(value);
            return true;
        } catch (DateTimeParseException ex) {
            return false;
        }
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
