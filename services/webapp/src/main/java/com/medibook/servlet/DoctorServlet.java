package com.medibook.servlet;

import com.medibook.util.ApiClient;
import com.medibook.util.ApiClient.ApiResponse;
import com.medibook.util.Config;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;

import java.io.IOException;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;

/** index.jsp: Doctor & Schedule GET /api/doctors (optional ?specialty=) */
@WebServlet("/doctors")
public class DoctorServlet extends BaseServlet {

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp)
            throws ServletException, IOException {
        String specialty = req.getParameter("specialty");
        String url = Config.get("doctor.url") + "/api/doctors";
        if (specialty != null && !specialty.isBlank()) {
            url += "?specialty=" + URLEncoder.encode(specialty.trim(), StandardCharsets.UTF_8);
        }

        try {
            ApiResponse r = ApiClient.get(url);
            if (!r.isOk()) {
                showError(req, resp, r.errorMessage());
                return;
            }
            req.setAttribute("doctors", r.asList());
            req.setAttribute("selectedSpecialty", specialty == null ? "" : specialty.trim());
            req.getRequestDispatcher("/index.jsp").forward(req, resp);
        } catch (ApiClient.ServiceUnavailableException e) {
            showError(req, resp, UNAVAILABLE);
        }
    }
}
