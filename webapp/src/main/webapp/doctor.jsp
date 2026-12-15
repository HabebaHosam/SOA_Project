<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%
    if (request.getAttribute("pageReady") == null) {
        response.sendRedirect(request.getContextPath() + "/doctor");
        return;
    }
%>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Doctor Dashboard · MediBook</title>
    <link rel="stylesheet" href="${pageContext.request.contextPath}/css/medibook.css">
</head>
<body>
<jsp:include page="/WEB-INF/includes/header.jsp"/>
<main class="shell">
    <p class="back"><a href="${pageContext.request.contextPath}/index">Back to doctors</a></p>

    <div class="page-head">
        <div>
            <p class="eyebrow">Clinic schedule</p>
            <h1>Doctor dashboard</h1>
            <p class="lede">Pick a doctor and a date to view that day's appointments and mark visits completed.</p>
        </div>
    </div>

    <form class="panel filter-bar" action="${pageContext.request.contextPath}/doctor" method="get">
        <label class="filter-field">
            Doctor
            <select name="doctorId">
                <option value="">All doctors</option>
                <c:forEach var="doc" items="${doctors}">
                    <option value="${doc.doctorId}" <c:if test="${selectedDoctorId == doc.doctorId}">selected</c:if>>
                        <c:out value="${doc.name}"/> (<c:out value="${doc.specialty}"/>)
                    </option>
                </c:forEach>
            </select>
        </label>
        <label class="filter-date">
            Date
            <input type="date" name="date" value="<c:out value='${selectedDate}'/>" required>
        </label>
        <button type="submit">Show appointments</button>
    </form>

    <c:if test="${not empty flashMessage}">
        <div class="alert ok" role="status"><c:out value="${flashMessage}"/></div>
    </c:if>

    <c:choose>
        <c:when test="${not hasFilter}">
            <section class="empty">
                <h2>Choose a doctor and date</h2>
                <p>Select a doctor and date above to load their appointments.</p>
            </section>
        </c:when>
        <c:when test="${empty appointments}">
            <section class="empty">
                <h2>No appointments found</h2>
                <p>No appointments are scheduled for this doctor on <c:out value="${selectedDate}"/>.</p>
            </section>
        </c:when>
        <c:otherwise>
            <section class="days">
                <c:forEach var="appt" items="${appointments}">
                    <article class="panel confirmation-card">
                        <dl class="summary-grid">
                            <div>
                                <dt>Appointment</dt>
                                <dd>#<c:out value="${appt.appointmentId}"/></dd>
                            </div>
                            <div>
                                <dt>Time</dt>
                                <dd><c:out value="${appt.startTime}"/> (<c:out value="${appt.slotDate}"/>)</dd>
                            </div>
                            <c:if test="${not empty appt.doctorName}">
                                <div>
                                    <dt>Doctor</dt>
                                    <dd><c:out value="${appt.doctorName}"/></dd>
                                </div>
                            </c:if>
                            <div>
                                <dt>Patient</dt>
                                <dd><c:out value="${appt.patientName}"/></dd>
                            </div>
                            <div>
                                <dt>Reason</dt>
                                <dd><c:out value="${not empty appt.reason ? appt.reason : '—'}"/></dd>
                            </div>
                            <div>
                                <dt>Status</dt>
                                <dd><c:out value="${appt.status}"/></dd>
                            </div>
                        </dl>

                        <c:if test="${appt.confirmed}">
                            <form action="${pageContext.request.contextPath}/doctor" method="post">
                                <input type="hidden" name="appointmentId" value="${appt.appointmentId}">
                                <input type="hidden" name="doctorId" value="${selectedDoctorId}">
                                <input type="hidden" name="date" value="<c:out value='${selectedDate}'/>">
                                <button type="submit">Mark completed</button>
                            </form>
                        </c:if>
                    </article>
                </c:forEach>
            </section>
        </c:otherwise>
    </c:choose>
</main>
<jsp:include page="/WEB-INF/includes/footer.jsp"/>
</body>
</html>
