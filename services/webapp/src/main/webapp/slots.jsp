<%@ page contentType="text/html;charset=UTF-8" language="java" %>
<%
  if (request.getAttribute("doctor") == null) {
      response.sendRedirect(request.getContextPath() + "/doctors");
      return;
  }
  request.setAttribute("pageTitle", "Available slots");
%>
<%@ include file="/WEB-INF/jspf/header.jspf" %>
<a class="back" href="${pageContext.request.contextPath}/doctors">&larr; All doctors</a>

<div class="card">
  <h1><c:out value="${doctor.name}"/></h1>
  <p class="tag"><c:out value="${doctor.specialty}"/></p>
  <p>Room: <c:out value="${doctor.room}"/> &middot;
     Consultation fee:
     <fmt:formatNumber value="${doctor.consultation_fee}" minFractionDigits="2" maxFractionDigits="2" groupingUsed="false"/> EGP</p>
</div>

<form class="filter" method="get" action="${pageContext.request.contextPath}/slots">
  <input type="hidden" name="doctor_id" value="${doctor.doctor_id}">
  <label for="date">Filter by date</label>
  <input type="date" id="date" name="date" value="${selectedDate}">
  <button type="submit" class="btn">Show</button>
  <a href="${pageContext.request.contextPath}/slots?doctor_id=${doctor.doctor_id}">Clear</a>
</form>

<c:choose>
  <c:when test="${empty slotsByDate}">
    <p class="muted">No available slots.</p>
  </c:when>
  <c:otherwise>
    <c:forEach var="entry" items="${slotsByDate}">
      <h2 class="date"><c:out value="${entry.key}"/></h2>
      <div class="slots">
        <c:forEach var="s" items="${entry.value}">
          <div class="slot">
            <span class="time"><c:out value="${s.start_time}"/></span>
            <%-- Phase 2: this button will open book.jsp through QuoteServlet --%>
            <button class="btn small" disabled title="Booking opens in Phase 2">Book</button>
          </div>
        </c:forEach>
      </div>
    </c:forEach>
  </c:otherwise>
</c:choose>
<%@ include file="/WEB-INF/jspf/footer.jspf" %>
