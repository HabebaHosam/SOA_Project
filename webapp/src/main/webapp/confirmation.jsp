<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%
    if (session == null || session.getAttribute("patient_id") == null || session.getAttribute("loggedInPatient") == null) {
        response.sendRedirect(request.getContextPath() + "/login.jsp");
        return;
    }
    Object bookingObj = request.getAttribute("booking");
    if (bookingObj == null) {
        bookingObj = session.getAttribute(com.medibook.servlet.BookServlet.CONFIRMATION_SESSION_ATTRIBUTE);
        if (bookingObj != null) {
            request.setAttribute("booking", bookingObj);
        }
    }
    if (bookingObj == null) {
        response.sendRedirect(request.getContextPath() + "/index");
        return;
    }
%>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Booking Confirmed · MediBook</title>
    <link rel="stylesheet" href="${pageContext.request.contextPath}/css/medibook.css">
</head>
<body>
<jsp:include page="/WEB-INF/includes/header.jsp"/>
<main class="shell">
    <p class="back"><a href="${pageContext.request.contextPath}/index">Back to doctors</a></p>

    <div class="page-head">
        <div>
            <p class="eyebrow">Booking confirmation</p>
            <h1>Appointment #<c:out value="${booking.appointmentId}"/></h1>
            <p class="lede">
                Status: <strong><c:out value="${not empty booking.status ? booking.status : 'CONFIRMED'}"/></strong>.
                Keep your appointment number for clinic check-in.
            </p>
        </div>
    </div>

    <section class="panel confirmation-card">
        <c:choose>
            <c:when test="${booking.notificationSent}">
                <div class="alert ok" role="status">
                    <span class="code">NOTIFICATION <c:out value="${booking.notification}"/></span>
                    <p>Confirmation details have been sent to your registered email and phone.</p>
                </div>
            </c:when>
            <c:otherwise>
                <div class="alert" role="status">
                    <span class="code">NOTIFICATION <c:out value="${not empty booking.notification ? booking.notification : 'FAILED'}"/></span>
                    <p>Your appointment is confirmed, but the confirmation notification could not be delivered.</p>
                </div>
            </c:otherwise>
        </c:choose>

        <dl class="summary-grid">
            <div>
                <dt>Appointment number</dt>
                <dd>#<c:out value="${booking.appointmentId}"/></dd>
            </div>
            <div>
                <dt>Doctor</dt>
                <dd><c:out value="${booking.doctor.name}"/></dd>
            </div>
            <div>
                <dt>Room</dt>
                <dd><c:out value="${not empty booking.doctor.room ? booking.doctor.room : 'Assigned at check-in'}"/></dd>
            </div>
            <div>
                <dt>Appointment date</dt>
                <dd><c:out value="${booking.slot.slotDate}"/></dd>
            </div>
            <div>
                <dt>Appointment time</dt>
                <dd><c:out value="${booking.slot.startTime}"/></dd>
            </div>
            <div>
                <dt>Total amount to pay</dt>
                <dd class="total-due"><c:out value="${booking.totalLabel}"/></dd>
            </div>
            <div>
                <dt>Insurance covered</dt>
                <dd><c:out value="${booking.insuranceCoveredLabel}"/></dd>
            </div>
            <div>
                <dt>Booking fee</dt>
                <dd><c:out value="${booking.bookingFeeLabel}"/></dd>
            </div>
            <div>
                <dt>Notification status</dt>
                <dd><c:out value="${not empty booking.notification ? booking.notification : 'FAILED'}"/></dd>
            </div>
        </dl>

        <div class="actions">
            <c:if test="${empty booking.status or booking.status eq 'CONFIRMED'}">
                <a class="button" href="${pageContext.request.contextPath}/reschedule?appointmentId=${booking.appointmentId}">
                    Reschedule appointment
                </a>
            </c:if>
            <a class="btn-secondary" href="${pageContext.request.contextPath}/my-appointments">My appointments</a>
            <a class="btn-secondary" href="${pageContext.request.contextPath}/index">Browse doctors</a>
        </div>
    </section>
</main>
<jsp:include page="/WEB-INF/includes/footer.jsp"/>
</body>
</html>
