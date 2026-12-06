package com.medibook.servlet;

import com.medibook.config.ServiceConfig;
import com.medibook.http.ApiClient;
import com.medibook.http.ServiceResponse;
import com.medibook.model.Doctor;
import com.medibook.model.SlotGrouper;
import com.medibook.model.SlotList;

import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;

import java.io.IOException;
import java.util.List;

@WebServlet("/slots")
public class SlotsServlet extends HttpServlet {

    private static final String DOCTOR_SERVICE = "Doctor & Schedule service";

    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {
        request.setAttribute("pageReady", Boolean.TRUE);
        request.setAttribute("slotDays", List.of());

        Integer doctorId = positiveInt(request.getParameter("doctorId"));
        if (doctorId == null) {
            request.setAttribute("errorCode", "VALIDATION_ERROR");
            request.setAttribute("errorMessage", "Choose a doctor to see available appointment times.");
            request.getRequestDispatcher("/slots.jsp").forward(request, response);
            return;
        }
        request.setAttribute("doctorId", doctorId);

        ServiceResponse doctorResponse = ApiClient.getInstance().get(
                DOCTOR_SERVICE,
                ServiceConfig.DOCTOR_BASE_URL + "/api/doctors/" + doctorId);
        if (!doctorResponse.isSuccess()) {
            request.setAttribute("errorCode", doctorResponse.getErrorCode());
            request.setAttribute("errorMessage", doctorResponse.getErrorMessage());
            request.getRequestDispatcher("/slots.jsp").forward(request, response);
            return;
        }

        Doctor doctor = ApiClient.getInstance().fromJson(doctorResponse.getBody(), Doctor.class);
        if (doctor == null || doctor.getDoctorId() <= 0) {
            request.setAttribute("errorCode", "HTTP_" + doctorResponse.getStatusCode());
            request.setAttribute("errorMessage", "Doctor & Schedule service returned an unexpected response.");
            request.getRequestDispatcher("/slots.jsp").forward(request, response);
            return;
        }
        request.setAttribute("doctor", doctor);

        ServiceResponse slotsResponse = ApiClient.getInstance().get(
                DOCTOR_SERVICE,
                ServiceConfig.DOCTOR_BASE_URL + "/api/doctors/" + doctorId + "/slots");
        if (!slotsResponse.isSuccess()) {
            request.setAttribute("errorCode", slotsResponse.getErrorCode());
            request.setAttribute("errorMessage", slotsResponse.getErrorMessage());
            request.getRequestDispatcher("/slots.jsp").forward(request, response);
            return;
        }

        SlotList slotList = ApiClient.getInstance().fromJson(slotsResponse.getBody(), SlotList.class);
        if (slotList == null) {
            request.setAttribute("errorCode", "HTTP_" + slotsResponse.getStatusCode());
            request.setAttribute("errorMessage", "Doctor & Schedule service returned an unexpected response.");
        } else {
            request.setAttribute("slotDays", SlotGrouper.byDate(slotList.getSlots()));
        }
        request.getRequestDispatcher("/slots.jsp").forward(request, response);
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
