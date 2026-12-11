package com.medibook.servlet;

import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;

import java.io.IOException;

/** Shared helper: every error goes to error.jsp with a friendly message. */
public abstract class BaseServlet extends HttpServlet {

    protected static final String UNAVAILABLE =
            "This service is temporarily unavailable, please try again";

    protected void showError(HttpServletRequest req, HttpServletResponse resp, String message)
            throws ServletException, IOException {
        req.setAttribute("errorMessage", message);
        req.getRequestDispatcher("/error.jsp").forward(req, resp);
    }
}
