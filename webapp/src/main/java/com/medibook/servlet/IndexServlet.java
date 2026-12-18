package com.medibook.servlet;

import com.medibook.config.ServiceConfig;
import com.medibook.http.ApiClient;
import com.medibook.http.ServiceResponse;
import com.medibook.model.Doctor;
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
import java.util.List;
import java.util.TreeSet;

@WebServlet("/index")
public class IndexServlet extends HttpServlet {

    private static final String DOCTOR_SERVICE = "Doctor & Schedule service";

    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        request.setAttribute("pageReady", Boolean.TRUE);
        pullFlash(request);

        String specialty = trim(request.getParameter("specialty"));
        request.setAttribute("selectedSpecialty", specialty == null ? "" : specialty);

        ServiceResponse allResponse = ApiClient.getInstance().get(
                DOCTOR_SERVICE,
                ServiceConfig.DOCTOR_BASE_URL + "/api/doctors");

        if (!allResponse.isSuccess()) {
            forwardError(request, response, allResponse.getErrorCode(), allResponse.getErrorMessage());
            return;
        }

        DoctorList allDoctors = ApiClient.getInstance().fromJson(allResponse.getBody(), DoctorList.class);
        if (allDoctors == null) {
            forwardError(request, response, "HTTP_" + allResponse.getStatusCode(),
                    "Doctor & Schedule service returned an unexpected response.");
            return;
        }

        TreeSet<String> specialties = new TreeSet<>();
        for (Doctor doctor : allDoctors.getDoctors()) {
            if (doctor.getSpecialty() != null && !doctor.getSpecialty().isBlank()) {
                specialties.add(doctor.getSpecialty());
            }
        }
        if (specialty != null) {
            specialties.add(specialty);
        }
        request.setAttribute("specialties", specialties);

        if (specialty == null) {
            request.setAttribute("doctors", allDoctors.getDoctors());
            request.getRequestDispatcher("/index.jsp").forward(request, response);
            return;
        }

        String filteredUrl = ServiceConfig.DOCTOR_BASE_URL + "/api/doctors?specialty="
                + URLEncoder.encode(specialty, StandardCharsets.UTF_8);
        ServiceResponse filtered = ApiClient.getInstance().get(DOCTOR_SERVICE, filteredUrl);
        if (!filtered.isSuccess()) {
            forwardError(request, response, filtered.getErrorCode(), filtered.getErrorMessage());
            return;
        }

        DoctorList filteredDoctors = ApiClient.getInstance().fromJson(filtered.getBody(), DoctorList.class);
        if (filteredDoctors == null) {
            forwardError(request, response, "HTTP_" + filtered.getStatusCode(),
                    "Doctor & Schedule service returned an unexpected response.");
            return;
        }
        request.setAttribute("doctors", filteredDoctors.getDoctors());
        request.getRequestDispatcher("/index.jsp").forward(request, response);
    }

    private void forwardError(HttpServletRequest request, HttpServletResponse response,
                              String errorCode, String errorMessage)
            throws ServletException, IOException {
        request.setAttribute("errorCode", errorCode);
        request.setAttribute("errorMessage", errorMessage);
        request.setAttribute("retryUrl", request.getContextPath() + "/index");
        request.setAttribute("retryLabel", "Try again");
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

    private static String trim(String value) {
        if (value == null) {
            return null;
        }
        String trimmed = value.trim();
        return trimmed.isEmpty() ? null : trimmed;
    }
}
