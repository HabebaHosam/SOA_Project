<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%
    if (session == null || session.getAttribute("patient_id") == null || session.getAttribute("loggedInPatient") == null) {
        response.sendRedirect(request.getContextPath() + "/login.jsp");
        return;
    }
    if (request.getAttribute("pageReady") == null) {
        response.sendRedirect(request.getContextPath() + "/my-appointments");
        return;
    }
%>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>My Appointments · MediBook</title>
    <link rel="stylesheet" href="${pageContext.request.contextPath}/css/medibook.css">
</head>
<body>
<jsp:include page="/WEB-INF/includes/header.jsp"/>
<main class="shell">
    <p class="back"><a href="${pageContext.request.contextPath}/index">Back to doctors</a></p>

    <div class="page-head">
        <div>
            <p class="eyebrow">Patient portal</p>
            <h1>My Appointments</h1>
            <p class="lede">
                Review your scheduled, completed, and cancelled visits.
                <c:if test="${not empty patientProfile}">
                    Completed visits: <strong><c:out value="${patientProfile.completedVisits}"/></strong>.
                </c:if>
            </p>
        </div>
        <a class="button" href="${pageContext.request.contextPath}/index">Book an appointment</a>
    </div>

    <c:if test="${not empty flashMessage}">
        <div class="alert ok" role="status">
            <p><c:out value="${flashMessage}"/></p>
        </div>
    </c:if>

    <c:choose>
        <c:when test="${empty appointments}">
            <section class="empty">
                <h2>No appointments yet</h2>
                <p>You have not booked any clinic appointments yet.</p>
                <div class="actions">
                    <a class="button" href="${pageContext.request.contextPath}/index">Browse doctors</a>
                </div>
            </section>
        </c:when>
        <c:otherwise>
            <section class="panel table-panel" aria-label="My appointments list">
                <div class="table-wrap">
                    <table class="appointments-table">
                        <thead>
                        <tr>
                            <th scope="col">Appointment ID</th>
                            <th scope="col">Doctor</th>
                            <th scope="col">Room</th>
                            <th scope="col">Date</th>
                            <th scope="col">Time</th>
                            <th scope="col">Reason</th>
                            <th scope="col">Status</th>
                            <th scope="col">Actions</th>
                        </tr>
                        </thead>
                        <tbody>
                        <c:forEach var="appt" items="${appointments}">
                            <tr>
                                <td class="appt-id">#<c:out value="${appt.appointmentId}"/></td>
                                <td><c:out value="${appt.doctorName}"/></td>
                                <td><c:out value="${not empty appt.room ? appt.room : '—'}"/></td>
                                <td><c:out value="${not empty appt.slotDate ? appt.slotDate : '—'}"/></td>
                                <td><c:out value="${not empty appt.startTime ? appt.startTime : '—'}"/></td>
                                <td><c:out value="${not empty appt.reason ? appt.reason : '—'}"/></td>
                                <td>
                                    <span class="status-badge <c:out value='${appt.statusCssClass}'/>">
                                        <c:out value="${appt.status}"/>
                                    </span>
                                </td>
                                <td>
                                    <c:choose>
                                        <c:when test="${appt.confirmed}">
                                            <div class="table-actions">
                                                <form class="inline-action-form"
                                                      method="post"
                                                      action="${pageContext.request.contextPath}/cancel-appointment">
                                                    <input type="hidden" name="appointmentId" value="${appt.appointmentId}">
                                                    <button type="submit" class="btn-action btn-cancel">Cancel</button>
                                                </form>
                                                <a class="btn-action btn-reschedule"
                                                   href="${pageContext.request.contextPath}/reschedule?appointmentId=${appt.appointmentId}">Reschedule</a>
                                            </div>
                                        </c:when>
                                        <c:otherwise>
                                            <span class="muted-cell">&mdash;</span>
                                        </c:otherwise>
                                    </c:choose>
                                </td>
                            </tr>
                        </c:forEach>
                        </tbody>
                    </table>
                </div>
            </section>
        </c:otherwise>
    </c:choose>
</main>
<jsp:include page="/WEB-INF/includes/footer.jsp"/>
</body>
</html>
