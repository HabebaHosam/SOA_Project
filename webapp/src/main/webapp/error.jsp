<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" isErrorPage="true" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Something went wrong · MediBook</title>
    <link rel="stylesheet" href="${pageContext.request.contextPath}/css/medibook.css">
</head>
<body>
<jsp:include page="/WEB-INF/includes/header.jsp"/>
<main class="auth-wrap">
    <section class="panel auth-panel">
        <p class="eyebrow">Error</p>
        <h1>Something went wrong</h1>
        <c:choose>
            <c:when test="${not empty errorMessage}">
                <div class="alert" role="alert">
                    <c:if test="${not empty errorCode}"><span class="code"><c:out value="${errorCode}"/></span></c:if>
                    <p><c:out value="${errorMessage}"/></p>
                </div>
            </c:when>
            <c:when test="${requestScope['jakarta.servlet.error.status_code'] == 503}">
                <div class="alert" role="alert">
                    <span class="code">SERVICE_UNAVAILABLE</span>
                    <p>This service is temporarily unavailable, please try again</p>
                </div>
            </c:when>
            <c:otherwise>
                <p class="lede">The page could not be completed. Go back and try again.</p>
            </c:otherwise>
        </c:choose>
        <div class="actions">
            <c:if test="${not empty retryUrl}">
                <a class="button" href="<c:out value='${retryUrl}'/>">
                    <c:out value="${not empty retryLabel ? retryLabel : 'Try again'}"/>
                </a>
            </c:if>
            <a class="switch" href="${pageContext.request.contextPath}/index">Return to doctors</a>
        </div>
    </section>
</main>
<jsp:include page="/WEB-INF/includes/footer.jsp"/>
</body>
</html>
