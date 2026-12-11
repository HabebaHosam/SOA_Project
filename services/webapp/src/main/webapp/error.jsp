<%@ page contentType="text/html;charset=UTF-8" language="java" %>
<% request.setAttribute("pageTitle", "Something went wrong"); %>
<%@ include file="/WEB-INF/jspf/header.jspf" %>
<div class="card narrow error">
  <h1>Something went wrong</h1>
  <p><c:out value="${empty errorMessage ? 'The page you asked for could not be shown.' : errorMessage}"/></p>
  <a class="btn" href="javascript:history.back()">Go back</a>
  <a href="${pageContext.request.contextPath}/doctors">Doctors</a>
</div>
<%@ include file="/WEB-INF/jspf/footer.jspf" %>
