<%@ page contentType="text/html;charset=UTF-8" language="java" %>
<% request.setAttribute("pageTitle", "Login"); %>
<%@ include file="/WEB-INF/jspf/header.jspf" %>
<div class="card narrow">
  <h1>Login</h1>
  <c:if test="${param.registered == '1'}">
    <p class="success">Account created. Please log in.</p>
  </c:if>
  <form method="post" action="${pageContext.request.contextPath}/login">
    <label for="email">Email</label>
    <input type="email" id="email" name="email" required>

    <label for="password">Password</label>
    <input type="password" id="password" name="password" required>

    <button type="submit" class="btn">Login</button>
  </form>
  <p class="muted">New here? <a href="${pageContext.request.contextPath}/register.jsp">Create an account</a></p>
</div>
<%@ include file="/WEB-INF/jspf/footer.jspf" %>
