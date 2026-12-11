<%@ page contentType="text/html;charset=UTF-8" language="java" %>
<%
  // Pages never call Flask directly: if opened without going through the servlet, go through it.
  if (request.getAttribute("doctors") == null) {
      response.sendRedirect(request.getContextPath() + "/doctors");
      return;
  }
  request.setAttribute("pageTitle", "Doctors");
%>
<%@ include file="/WEB-INF/jspf/header.jspf" %>
<h1>Our doctors</h1>

<form class="filter" method="get" action="${pageContext.request.contextPath}/doctors">
  <label for="specialty">Specialty</label>
  <select id="specialty" name="specialty" onchange="this.form.submit()">
    <option value="">All</option>
    <c:forEach var="sp" items="Cardiology,ENT,Dermatology,Pediatrics,Dentistry">
      <option value="${sp}" ${sp == selectedSpecialty ? 'selected' : ''}>${sp}</option>
    </c:forEach>
  </select>
  <noscript><button type="submit" class="btn">Filter</button></noscript>
</form>

<c:choose>
  <c:when test="${empty doctors}">
    <p class="muted">No doctors found for this specialty.</p>
  </c:when>
  <c:otherwise>
    <div class="grid">
      <c:forEach var="d" items="${doctors}">
        <div class="card">
          <h2><c:out value="${d.name}"/></h2>
          <p class="tag"><c:out value="${d.specialty}"/></p>
          <p>Room: <c:out value="${d.room}"/></p>
          <p class="price">
            <fmt:formatNumber value="${d.consultation_fee}" minFractionDigits="2" maxFractionDigits="2" groupingUsed="false"/> EGP
          </p>
          <a class="btn" href="${pageContext.request.contextPath}/slots?doctor_id=${d.doctor_id}">View slots</a>
        </div>
      </c:forEach>
    </div>
  </c:otherwise>
</c:choose>
<%@ include file="/WEB-INF/jspf/footer.jspf" %>
