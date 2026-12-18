<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%
    if (session == null || session.getAttribute("patient_id") == null || session.getAttribute("loggedInPatient") == null) {
        response.sendRedirect(request.getContextPath() + "/login.jsp");
        return;
    }
    if (request.getAttribute("pageReady") == null) {
        String appointmentId = request.getParameter("appointmentId");
        if (appointmentId != null && !appointmentId.isBlank()) {
            response.sendRedirect(request.getContextPath() + "/reschedule?appointmentId="
                    + java.net.URLEncoder.encode(appointmentId, java.nio.charset.StandardCharsets.UTF_8));
        } else {
            response.sendRedirect(request.getContextPath() + "/index");
        }
        return;
    }
%>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Reschedule Appointment · MediBook</title>
    <link rel="stylesheet" href="${pageContext.request.contextPath}/css/medibook.css">
</head>
<body>
<jsp:include page="/WEB-INF/includes/header.jsp"/>
<main class="shell">
    <p class="back"><a href="${pageContext.request.contextPath}/my-appointments">Back to my appointments</a></p>

    <div class="page-head">
        <div>
            <p class="eyebrow">Reschedule visit</p>
            <h1>Appointment #<c:out value="${appointment.appointmentId}"/></h1>
            <p class="lede">
                Choose another available time slot with
                <strong><c:out value="${doctor.name}"/></strong>
                <c:if test="${not empty doctor.room}"> (Room <c:out value="${doctor.room}"/>)</c:if>.
                Your existing invoice remains unchanged.
            </p>
        </div>
    </div>

    <c:if test="${not empty rescheduleSuccess}">
        <div class="alert ${rescheduleSuccess.notificationSent ? 'ok' : ''}" role="status">
            <span class="code">RESCHEDULED · NOTIFICATION <c:out value="${not empty rescheduleSuccess.notification ? rescheduleSuccess.notification : 'FAILED'}"/></span>
            <p>
                Appointment #<c:out value="${rescheduleSuccess.appointmentId}"/> moved to
                <strong><c:out value="${rescheduleSuccess.slot.slotDate}"/></strong> at
                <strong><c:out value="${rescheduleSuccess.slot.startTime}"/></strong>.
                <c:choose>
                    <c:when test="${rescheduleSuccess.notificationSent}">
                        Confirmation notification was sent. Invoice remains unchanged.
                    </c:when>
                    <c:otherwise>
                        The slot was updated, though notification delivery failed. Invoice remains unchanged.
                    </c:otherwise>
                </c:choose>
            </p>
            <p class="actions" style="margin-top: 0.75rem;">
                <a class="button" href="${pageContext.request.contextPath}/my-appointments">Back to my appointments</a>
            </p>
        </div>
    </c:if>

    <section class="panel confirmation-card" style="margin-bottom: 1.25rem;">
        <dl class="summary-grid">
            <div>
                <dt>Doctor</dt>
                <dd><c:out value="${doctor.name}"/> (<c:out value="${doctor.specialty}"/>)</dd>
            </div>
            <div>
                <dt>Room</dt>
                <dd><c:out value="${not empty doctor.room ? doctor.room : 'Assigned at check-in'}"/></dd>
            </div>
            <div>
                <dt>Current date &amp; time</dt>
                <dd>
                    <c:choose>
                        <c:when test="${not empty currentSlot}">
                            <c:out value="${currentSlot.slotDate}"/> at <c:out value="${currentSlot.startTime}"/>
                        </c:when>
                        <c:otherwise>
                            Slot #<c:out value="${appointment.slotId}"/>
                        </c:otherwise>
                    </c:choose>
                </dd>
            </div>
            <div>
                <dt>Status</dt>
                <dd><c:out value="${appointment.status}"/></dd>
            </div>
        </dl>
    </section>

    <c:choose>
        <c:when test="${empty slotDays}">
            <section class="empty">
                <h2>No other open times</h2>
                <p>This doctor currently has no other available slots to reschedule into.</p>
            </section>
        </c:when>
        <c:otherwise>
            <form method="post" action="${pageContext.request.contextPath}/reschedule">
                <input type="hidden" name="appointment_id" value="${appointment.appointmentId}">

                <div class="days">
                    <c:forEach var="day" items="${slotDays}">
                        <section class="day">
                            <h2><c:out value="${day.label}"/> (<c:out value="${day.date}"/>)</h2>
                            <ul class="times">
                                <c:forEach var="slot" items="${day.slots}">
                                    <li>
                                        <label class="slot-choice">
                                            <input type="radio" name="new_slot_id" value="${slot.slotId}" required>
                                            <span class="time"><c:out value="${slot.startTime}"/></span>
                                            <span class="state">Available</span>
                                        </label>
                                    </li>
                                </c:forEach>
                            </ul>
                        </section>
                    </c:forEach>
                </div>

                <div class="actions">
                    <button type="submit">Confirm Reschedule</button>
                    <a class="btn-secondary" href="${pageContext.request.contextPath}/my-appointments">Cancel</a>
                </div>
            </form>
        </c:otherwise>
    </c:choose>
</main>
<jsp:include page="/WEB-INF/includes/footer.jsp"/>
</body>
</html>
