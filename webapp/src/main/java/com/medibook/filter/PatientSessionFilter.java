package com.medibook.filter;

import com.medibook.config.ServiceConfig;
import com.medibook.model.LoggedInPatient;

import jakarta.servlet.Filter;
import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.ServletRequest;
import jakarta.servlet.ServletResponse;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;

import java.io.IOException;
import java.util.Set;

/** Sends visitors without a patient session to login.jsp. */
public class PatientSessionFilter implements Filter {

    private static final Set<String> PUBLIC_PATHS = Set.of(
            "/login",
            "/login.jsp",
            "/register",
            "/register.jsp",
            "/error.jsp",
            "/logout"
    );

    @Override
    public void doFilter(ServletRequest request, ServletResponse response, FilterChain chain)
            throws IOException, ServletException {
        HttpServletRequest httpRequest = (HttpServletRequest) request;
        HttpServletResponse httpResponse = (HttpServletResponse) response;

        String contextPath = httpRequest.getContextPath();
        String uri = httpRequest.getRequestURI();
        String path = uri.startsWith(contextPath) ? uri.substring(contextPath.length()) : uri;

        if (PUBLIC_PATHS.contains(path) || path.startsWith("/css/")) {
            chain.doFilter(request, response);
            return;
        }

        HttpSession session = httpRequest.getSession(false);
        Object patientId = session == null ? null : session.getAttribute(ServiceConfig.PATIENT_ID_ATTRIBUTE);
        Object patient = session == null ? null : session.getAttribute(ServiceConfig.PATIENT_ATTRIBUTE);

        if (!(patientId instanceof Integer) || !(patient instanceof LoggedInPatient)) {
            httpResponse.sendRedirect(contextPath + "/login.jsp");
            return;
        }
        chain.doFilter(request, response);
    }
}
