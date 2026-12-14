<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%
    if (request.getAttribute("pageReady") == null) {
        String doctorId = request.getParameter("doctorId");
        String target = request.getContextPath() + "/slots";
        if (doctorId != null && !doctorId.isBlank()) {
            target += "?doctorId=" + java.net.URLEncoder.encode(doctorId, java.nio.charset.StandardCharsets.UTF_8);
        }
        response.sendRedirect(target);
        return;
    }
%>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Available slots · MediBook</title>
    <link rel="stylesheet" href="${pageContext.request.contextPath}/css/medibook.css">
</head>
<body>
<jsp:include page="/WEB-INF/includes/header.jsp"/>
<main class="shell">
    <p class="back"><a href="${pageContext.request.contextPath}/index">Back to doctors</a></p>

    <c:choose>
        <c:when test="${not empty doctor}">
            <div class="page-head">
                <div>
                    <p class="eyebrow"><c:out value="${doctor.specialty}"/></p>
                    <h1><c:out value="${doctor.name}"/></h1>
                    <p class="lede">
                        Available times only.
                        <c:if test="${not empty doctor.room}">Room <c:out value="${doctor.room}"/>.</c:if>
                        Fee <c:out value="${doctor.consultationFeeLabel}"/>.
                    </p>
                </div>
            </div>
        </c:when>
        <c:otherwise>
            <div class="page-head">
                <div>
                    <p class="eyebrow">Schedule</p>
                    <h1>Available slots</h1>
                </div>
            </div>
        </c:otherwise>
    </c:choose>

    <c:if test="${not empty errorMessage}">
        <div class="alert" role="alert">
            <c:if test="${not empty errorCode}"><span class="code"><c:out value="${errorCode}"/></span></c:if>
            <p><c:out value="${errorMessage}"/></p>
        </div>
    </c:if>

    <c:choose>
        <c:when test="${empty slotDays}">
            <c:if test="${empty errorMessage}">
                <section class="empty">
                    <h2>No open times</h2>
                    <p>This doctor has no available slots right now.</p>
                </section>
            </c:if>
        </c:when>
        <c:otherwise>
            <div class="days">
                <c:forEach var="day" items="${slotDays}">
                    <section class="day">
                        <h2><c:out value="${day.label}"/> (<c:out value="${day.date}"/>)</h2>
                        <ul class="times">
                            <c:forEach var="slot" items="${day.slots}">
                                <li>
                                    <a class="slot-card" href="${pageContext.request.contextPath}/quote?doctorId=${doctor.doctorId}&amp;slotId=${slot.slotId}">
                                        <span class="time"><c:out value="${slot.startTime}"/></span>
                                        <span class="state">Available</span>
                                        <span class="slot-cta">Book &rarr;</span>
                                    </a>
                                </li>
                            </c:forEach>
                        </ul>
                    </section>
                </c:forEach>
            </div>
        </c:otherwise>
    </c:choose>
</main>
<jsp:include page="/WEB-INF/includes/footer.jsp"/>
</body>
</html>
