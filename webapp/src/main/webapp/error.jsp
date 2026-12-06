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
    <section class="panel">
        <p class="eyebrow">Error</p>
        <h1>Something went wrong</h1>
        <p class="lede">The page could not be completed. Go back and try again.</p>
        <p class="switch"><a href="${pageContext.request.contextPath}/index">Return to doctors</a></p>
    </section>
</main>
</body>
</html>
