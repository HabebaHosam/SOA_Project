package com.medibook.servlet;

import com.medibook.util.ApiClient;
import com.medibook.util.ApiClient.ApiResponse;
import com.medibook.util.Config;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;

import java.io.IOException;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** slots.jsp: Doctor & Schedule GET /api/doctors/{id} and .../slots (optional ?date=) */
@WebServlet("/slots")
public class SlotServlet extends BaseServlet {

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp)
            throws ServletException, IOException {
        int doctorId;
        try {
            doctorId = Integer.parseInt(req.getParameter("doctor_id"));
        } catch (NumberFormatException e) {
            showError(req, resp, "A valid doctor is required to show slots.");
            return;
        }

        String date = req.getParameter("date");
        boolean hasDate = date != null && !date.isBlank();
        if (hasDate && !date.matches("\\d{4}-\\d{2}-\\d{2}")) {
            showError(req, resp, "The date must look like 2026-12-27.");
            return;
        }

        String base = Config.get("doctor.url") + "/api/doctors/" + doctorId;
        try {
            ApiResponse doctor = ApiClient.get(base);
            if (!doctor.isOk()) {
                showError(req, resp, doctor.errorMessage());
                return;
            }
            ApiResponse slots = ApiClient.get(base + "/slots" + (hasDate ? "?date=" + date : ""));
            if (!slots.isOk()) {
                showError(req, resp, slots.errorMessage());
                return;
            }

            // Slots arrive sorted by date and time; group them by date for the page
            Map<String, List<Map<String, Object>>> byDate = new LinkedHashMap<>();
            for (Map<String, Object> slot : slots.asList()) {
                byDate.computeIfAbsent(String.valueOf(slot.get("slot_date")), k -> new ArrayList<>()).add(slot);
            }

            req.setAttribute("doctor", doctor.asMap());
            req.setAttribute("slotsByDate", byDate);
            req.setAttribute("selectedDate", hasDate ? date : "");
            req.getRequestDispatcher("/slots.jsp").forward(req, resp);
        } catch (ApiClient.ServiceUnavailableException e) {
            showError(req, resp, UNAVAILABLE);
        }
    }
}
