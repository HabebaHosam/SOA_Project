package com.medibook.servlet;

import com.medibook.util.ApiClient;
import com.medibook.util.ApiClient.ApiResponse;
import com.medibook.util.Config;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;

import java.io.IOException;
import java.util.LinkedHashMap;
import java.util.Map;

/** login.jsp -> Patient POST /api/patients/login, then keeps patient_id in the session. */
@WebServlet("/login")
public class LoginServlet extends BaseServlet {

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws IOException {
        resp.sendRedirect(req.getContextPath() + "/login.jsp");
    }

    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp)
            throws ServletException, IOException {
        Map<String, Object> body = new LinkedHashMap<>();
        String email = req.getParameter("email");
        String password = req.getParameter("password");
        body.put("email", email == null ? "" : email.trim());
        body.put("password", password == null ? "" : password);

        try {
            ApiResponse r = ApiClient.post(Config.get("patient.url") + "/api/patients/login", body);
            if (!r.isOk()) {
                showError(req, resp, r.errorMessage());
                return;
            }
            Map<String, Object> patient = r.asMap();
            Object id = patient.get("patient_id");
            if (!(id instanceof Number)) {
                showError(req, resp, "The service returned an unexpected response.");
                return;
            }
            HttpSession old = req.getSession(false);
            if (old != null) old.invalidate();            // fresh session after login
            HttpSession session = req.getSession(true);
            session.setAttribute("patient_id", ((Number) id).intValue());
            session.setAttribute("patient_name", String.valueOf(patient.get("name")));
            resp.sendRedirect(req.getContextPath() + "/doctors");
        } catch (ApiClient.ServiceUnavailableException e) {
            showError(req, resp, UNAVAILABLE);
        }
    }
}
