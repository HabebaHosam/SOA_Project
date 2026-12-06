<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" session="false" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%
    jakarta.servlet.http.HttpSession existing = request.getSession(false);
    if (existing != null && existing.getAttribute("loggedInPatient") != null) {
        response.sendRedirect(request.getContextPath() + "/index");
        return;
    }
%>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Sign in · MediBook</title>
    <link rel="stylesheet" href="${pageContext.request.contextPath}/css/medibook.css">
</head>
<body>
<jsp:include page="/WEB-INF/includes/header.jsp"/>
<main class="auth-wrap">
    <section class="panel auth-panel">
        <p class="eyebrow">Patient access</p>
        <h1>Sign in</h1>
        <p class="lede">Use the email and password from your MediBook registration.</p>

        <c:if test="${not empty errorMessage}">
            <div class="alert" role="alert">
                <c:if test="${not empty errorCode}"><span class="code"><c:out value="${errorCode}"/></span></c:if>
                <p><c:out value="${errorMessage}"/></p>
            </div>
        </c:if>

        <form method="post" action="${pageContext.request.contextPath}/login" autocomplete="on">
            <label>
                Email
                <input type="email" name="email" required maxlength="100" autocomplete="username"
                       value="<c:out value='${param.email}'/>">
            </label>
            <label>
                Password
                <input type="password" name="password" required autocomplete="current-password">
            </label>
            <button type="submit">Sign in</button>
        </form>
        <p class="switch">New patient? <a href="${pageContext.request.contextPath}/register">Create an account</a></p>
    </section>
</main>
<jsp:include page="/WEB-INF/includes/footer.jsp"/>
</body>
</html>
