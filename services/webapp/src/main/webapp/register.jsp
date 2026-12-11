<%@ page contentType="text/html;charset=UTF-8" language="java" %>
<% request.setAttribute("pageTitle", "Register"); %>
<%@ include file="/WEB-INF/jspf/header.jspf" %>
<div class="card narrow">
  <h1>Create your account</h1>
  <form method="post" action="${pageContext.request.contextPath}/register">
    <label for="name">Full name</label>
    <input type="text" id="name" name="name" required>

    <label for="email">Email</label>
    <input type="email" id="email" name="email" required>

    <label for="phone">Phone (11 digits, starts with 01)</label>
    <input type="text" id="phone" name="phone" pattern="01[0-9]{9}" maxlength="11" required>

    <label for="password">Password (at least 6 characters)</label>
    <input type="password" id="password" name="password" minlength="6" required>

    <label for="insurance_plan_code">Insurance plan</label>
    <select id="insurance_plan_code" name="insurance_plan_code">
      <option value="">None</option>
      <option value="BASIC">BASIC</option>
      <option value="GOLD">GOLD</option>
      <option value="STAFF">STAFF</option>
    </select>

    <button type="submit" class="btn">Register</button>
  </form>
  <p class="muted">Already have an account? <a href="${pageContext.request.contextPath}/login.jsp">Login</a></p>
</div>
<%@ include file="/WEB-INF/jspf/footer.jspf" %>
