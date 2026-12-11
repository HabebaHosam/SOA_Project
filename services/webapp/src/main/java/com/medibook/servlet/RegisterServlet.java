package com.medibook.servlet;

import com.medibook.util.ApiClient;
import com.medibook.util.ApiClient.ApiResponse;
import com.medibook.util.Config;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;

import java.io.IOException;
import java.util.LinkedHashMap;
import java.util.Map;

/** register.jsp -> Patient POST /api/patients/register */
@WebServlet("/register")
public class RegisterServlet extends BaseServlet {

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws IOException {
        resp.sendRedirect(req.getContextPath() + "/register.jsp");
    }

    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp)
            throws ServletException, IOException {
        Map<String, Object> body = new LinkedHashMap<>();
        body.put("name", value(req, "name"));
        body.put("email", value(req, "email"));
        body.put("phone", value(req, "phone"));
        String password = req.getParameter("password");
        body.put("password", password == null ? "" : password);
        String plan = value(req, "insurance_plan_code");
        if (!plan.isEmpty()) {
            body.put("insurance_plan_code", plan);   // optional field
        }

        try {
            ApiResponse r = ApiClient.post(Config.get("patient.url") + "/api/patients/register", body);
            if (r.isOk()) {
                resp.sendRedirect(req.getContextPath() + "/login.jsp?registered=1");
            } else {
                showError(req, resp, r.errorMessage());
            }
        } catch (ApiClient.ServiceUnavailableException e) {
            showError(req, resp, UNAVAILABLE);
        }
    }

    private static String value(HttpServletRequest req, String name) {
        String v = req.getParameter(name);
        return v == null ? "" : v.trim();
    }
}
