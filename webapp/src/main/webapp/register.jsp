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
    <title>Register · MediBook</title>
    <link rel="stylesheet" href="${pageContext.request.contextPath}/css/medibook.css">
</head>
<body>
<jsp:include page="/WEB-INF/includes/header.jsp"/>
<main class="auth-wrap">
    <section class="panel auth-panel">
        <p class="eyebrow">New patient</p>
        <h1>Create an account</h1>
        <p class="lede">Registration is stored by the Patient service. Insurance is optional.</p>

        <c:if test="${not empty errorMessage}">
            <div class="alert" role="alert">
                <c:if test="${not empty errorCode}"><span class="code"><c:out value="${errorCode}"/></span></c:if>
                <p><c:out value="${errorMessage}"/></p>
            </div>
        </c:if>

        <form method="post" action="${pageContext.request.contextPath}/register" autocomplete="on">
            <label>
                Full name
                <input type="text" name="name" required maxlength="100" autocomplete="name"
                       value="<c:out value='${param.name}'/>">
            </label>
            <label>
                Email
                <input type="email" name="email" required maxlength="100" autocomplete="email"
                       value="<c:out value='${param.email}'/>">
            </label>
            <label>
                Phone
                <input type="text" name="phone" required maxlength="11" inputmode="numeric"
                       pattern="01[0-9]{9}" title="11 digits starting with 01"
                       placeholder="01xxxxxxxxx" autocomplete="tel"
                       value="<c:out value='${param.phone}'/>">
            </label>
            <label>
                Password
                <input type="password" id="password" name="password" required minlength="6" autocomplete="new-password">
            </label>
            <label>
                Confirm password
                <input type="password" id="confirmPassword" name="confirmPassword" required minlength="6" autocomplete="new-password">
            </label>
            <label>
                Insurance plan
                <select name="insurancePlan">
                    <option value="" ${empty param.insurancePlan ? 'selected' : ''}>None (no insurance)</option>
                    <option value="BASIC" ${param.insurancePlan eq 'BASIC' ? 'selected' : ''}>BASIC — Basic Health</option>
                    <option value="GOLD" ${param.insurancePlan eq 'GOLD' ? 'selected' : ''}>GOLD — Gold Care</option>
                    <option value="STAFF" ${param.insurancePlan eq 'STAFF' ? 'selected' : ''}>STAFF — University Staff</option>
                </select>
            </label>
            <button type="submit">Register</button>
        </form>
        <p class="switch">Already registered? <a href="${pageContext.request.contextPath}/login">Sign in</a></p>
    </section>
</main>
<jsp:include page="/WEB-INF/includes/footer.jsp"/>
<script>
    (function () {
        var pw = document.getElementById("password");
        var confirmPw = document.getElementById("confirmPassword");
        function checkMatch() {
            if (confirmPw.value && pw.value !== confirmPw.value) {
                confirmPw.setCustomValidity("Passwords do not match.");
            } else {
                confirmPw.setCustomValidity("");
            }
        }
        pw.addEventListener("input", checkMatch);
        confirmPw.addEventListener("input", checkMatch);
    })();
</script>
</body>
</html>
