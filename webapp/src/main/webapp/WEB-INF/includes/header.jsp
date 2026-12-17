<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<header class="topbar">
    <a class="brand" href="${pageContext.request.contextPath}/index">MediBook</a>
    <c:if test="${not empty sessionScope.loggedInPatient}">
        <div class="account">
            <a class="logout" href="${pageContext.request.contextPath}/my-appointments">My Appointments</a>
            <a class="logout" href="${pageContext.request.contextPath}/doctor">Doctor dashboard</a>
            <span class="who">Signed in as <strong><c:out value="${sessionScope.loggedInPatient.name}"/></strong></span>
            <a class="logout" href="${pageContext.request.contextPath}/logout">Log out</a>
        </div>
    </c:if>
</header>
