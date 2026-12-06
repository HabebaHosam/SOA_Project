<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%
    if (request.getAttribute("pageReady") == null) {
        response.sendRedirect(request.getContextPath() + "/index");
        return;
    }
%>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Doctors · MediBook</title>
    <link rel="stylesheet" href="${pageContext.request.contextPath}/css/medibook.css">
</head>
<body>
<jsp:include page="/WEB-INF/includes/header.jsp"/>
<main class="shell">
    <div class="page-head">
        <div>
            <p class="eyebrow">Find a doctor</p>
            <h1>Clinic schedule</h1>
            <p class="lede">Browse doctors and open a profile to see available times, grouped by date.</p>
        </div>
        <form class="filter" method="get" action="${pageContext.request.contextPath}/index">
            <label>
                Specialty
                <select name="specialty" onchange="this.form.submit()">
                    <option value="" ${empty selectedSpecialty ? 'selected' : ''}>All specialties</option>
                    <c:forEach var="specialty" items="${specialties}">
                        <option value="<c:out value='${specialty}'/>"
                                ${specialty eq selectedSpecialty ? 'selected' : ''}>
                            <c:out value="${specialty}"/>
                        </option>
                    </c:forEach>
                </select>
            </label>
            <noscript><button type="submit">Apply</button></noscript>
        </form>
    </div>

    <c:if test="${not empty flashMessage}">
        <div class="alert ok" role="status">
            <p><c:out value="${flashMessage}"/></p>
        </div>
    </c:if>
    <c:if test="${not empty errorMessage}">
        <div class="alert" role="alert">
            <c:if test="${not empty errorCode}"><span class="code"><c:out value="${errorCode}"/></span></c:if>
            <p><c:out value="${errorMessage}"/></p>
        </div>
    </c:if>

    <c:choose>
        <c:when test="${empty doctors}">
            <section class="empty">
                <h2>No doctors to show</h2>
                <p>
                    <c:choose>
                        <c:when test="${not empty selectedSpecialty}">
                            No doctors match <c:out value="${selectedSpecialty}"/>.
                        </c:when>
                        <c:otherwise>
                            The doctor list is empty, or the Doctor &amp; Schedule service could not be reached.
                        </c:otherwise>
                    </c:choose>
                </p>
            </section>
        </c:when>
        <c:otherwise>
            <ul class="doctor-grid">
                <c:forEach var="doctor" items="${doctors}">
                    <li class="doctor-card">
                        <p class="specialty"><c:out value="${doctor.specialty}"/></p>
                        <h2><c:out value="${doctor.name}"/></h2>
                        <dl>
                            <div>
                                <dt>Consultation fee</dt>
                                <dd><c:out value="${doctor.consultationFeeLabel}"/></dd>
                            </div>
                            <c:if test="${not empty doctor.room}">
                                <div>
                                    <dt>Room</dt>
                                    <dd><c:out value="${doctor.room}"/></dd>
                                </div>
                            </c:if>
                        </dl>
                        <a class="button" href="${pageContext.request.contextPath}/slots?doctorId=${doctor.doctorId}">
                            View available slots
                        </a>
                    </li>
                </c:forEach>
            </ul>
        </c:otherwise>
    </c:choose>
</main>
<jsp:include page="/WEB-INF/includes/footer.jsp"/>
</body>
</html>
