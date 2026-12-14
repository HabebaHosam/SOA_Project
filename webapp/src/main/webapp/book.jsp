<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%
    if (session == null || session.getAttribute("patient_id") == null || session.getAttribute("loggedInPatient") == null) {
        response.sendRedirect(request.getContextPath() + "/login.jsp");
        return;
    }
    if (request.getAttribute("pageReady") == null) {
        String doctorId = request.getParameter("doctorId");
        if (doctorId == null || doctorId.isBlank()) {
            doctorId = request.getParameter("doctor_id");
        }
        String slotId = request.getParameter("slotId");
        if (slotId == null || slotId.isBlank()) {
            slotId = request.getParameter("slot_id");
        }
        if (doctorId != null && !doctorId.isBlank() && slotId != null && !slotId.isBlank()) {
            String target = request.getContextPath() + "/quote?doctorId="
                    + java.net.URLEncoder.encode(doctorId.trim(), java.nio.charset.StandardCharsets.UTF_8)
                    + "&slotId="
                    + java.net.URLEncoder.encode(slotId.trim(), java.nio.charset.StandardCharsets.UTF_8);
            response.sendRedirect(target);
        } else {
            response.sendRedirect(request.getContextPath() + "/index");
        }
        return;
    }
    if (request.getAttribute("doctor") == null || request.getAttribute("slot") == null || request.getAttribute("quote") == null) {
        response.sendRedirect(request.getContextPath() + "/index");
        return;
    }
%>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Confirm Booking · MediBook</title>
    <link rel="stylesheet" href="${pageContext.request.contextPath}/css/medibook.css">
    <style>
        .booking-layout {
            display: grid;
            grid-template-columns: minmax(0, 1.15fr) minmax(300px, 0.85fr);
            gap: 1.25rem;
            align-items: start;
        }

        .booking-stack {
            display: grid;
            gap: 1.25rem;
        }

        .booking-panel {
            padding: 1.5rem;
            display: grid;
            gap: 1rem;
        }

        .price-panel {
            padding: 1.5rem;
            display: grid;
            gap: 1rem;
            background: linear-gradient(180deg, #fffdf8 0%, #f8f3e9 100%);
            border-color: #d6c8b2;
        }

        .panel-head {
            display: flex;
            justify-content: space-between;
            align-items: baseline;
            gap: 0.75rem;
            flex-wrap: wrap;
        }

        .plan-pill {
            display: inline-block;
            padding: 0.25rem 0.7rem;
            border-radius: 999px;
            background: #eef6f5;
            border: 1px solid rgba(15, 92, 86, 0.22);
            color: var(--teal-dark);
            font-size: 0.78rem;
            font-weight: 700;
            letter-spacing: 0.03em;
        }

        .price-list {
            margin: 0;
            display: grid;
            gap: 0.75rem;
        }

        .price-row {
            display: flex;
            justify-content: space-between;
            align-items: baseline;
            gap: 1rem;
            padding-bottom: 0.7rem;
            border-bottom: 1px dashed var(--line);
        }

        .price-row dt {
            color: var(--muted);
            font-size: 0.92rem;
        }

        .price-row dd {
            margin: 0;
            font-weight: 650;
            white-space: nowrap;
        }

        .price-row.discount dd {
            color: var(--ok);
        }

        .price-total {
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 1rem;
            padding: 1rem 1.1rem;
            border-radius: 14px;
            background: var(--teal-dark);
            color: #f7f3ea;
        }

        .price-total span {
            font-size: 0.92rem;
            opacity: 0.9;
        }

        .price-total strong {
            font-size: 1.4rem;
            font-weight: 700;
            white-space: nowrap;
        }

        .price-note {
            margin: 0;
            color: var(--muted);
            font-size: 0.84rem;
            line-height: 1.45;
        }

        textarea {
            width: 100%;
            min-height: 6.5rem;
            resize: vertical;
            font: inherit;
            border: 1px solid var(--line);
            background: #fff;
            border-radius: 12px;
            padding: 0.75rem 0.85rem;
            color: var(--ink);
            line-height: 1.5;
        }

        textarea:focus {
            outline: 3px solid rgba(15, 92, 86, 0.28);
            outline-offset: 2px;
        }

        .field-meta {
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 0.75rem;
            color: var(--muted);
            font-size: 0.82rem;
            margin-top: -0.35rem;
        }

        .btn-secondary {
            display: inline-block;
            padding: 0.72rem 1.1rem;
            border-radius: 999px;
            border: 1px solid var(--line);
            background: #f6f1e7;
            color: var(--ink);
            text-decoration: none;
            font-weight: 600;
        }

        .btn-secondary:hover {
            border-color: var(--teal);
            background: #eef6f5;
        }

        button[disabled] {
            opacity: 0.7;
            cursor: not-allowed;
        }

        @media (max-width: 820px) {
            .booking-layout {
                grid-template-columns: 1fr;
            }
        }
    </style>
</head>
<body>
<jsp:include page="/WEB-INF/includes/header.jsp"/>
<main class="shell">
    <p class="back">
        <a href="${pageContext.request.contextPath}/slots?doctorId=${doctor.doctorId}">Back to available slots</a>
    </p>

    <div class="page-head">
        <div>
            <p class="eyebrow">Appointment checkout</p>
            <h1>Review &amp; confirm booking</h1>
            <p class="lede">Verify the doctor, time slot, and billing breakdown before confirming your visit.</p>
        </div>
    </div>

    <c:if test="${not empty errorMessage}">
        <div class="alert" role="alert">
            <c:if test="${not empty errorCode}"><span class="code"><c:out value="${errorCode}"/></span></c:if>
            <p><c:out value="${errorMessage}"/></p>
        </div>
    </c:if>

    <div class="booking-layout">
        <div class="booking-stack">
            <section class="panel booking-panel" aria-labelledby="summary-heading">
                <div class="panel-head">
                    <div>
                        <p class="eyebrow">Appointment details</p>
                        <h2 id="summary-heading">Booking summary</h2>
                    </div>
                </div>

                <dl class="summary-grid">
                    <div>
                        <dt>Doctor</dt>
                        <dd><c:out value="${doctor.name}"/></dd>
                    </div>
                    <div>
                        <dt>Specialty</dt>
                        <dd><c:out value="${doctor.specialty}"/></dd>
                    </div>
                    <c:if test="${not empty doctor.room}">
                        <div>
                            <dt>Room</dt>
                            <dd><c:out value="${doctor.room}"/></dd>
                        </div>
                    </c:if>
                    <div>
                        <dt>Appointment date</dt>
                        <dd><c:out value="${slot.slotDate}"/></dd>
                    </div>
                    <div>
                        <dt>Appointment time</dt>
                        <dd><c:out value="${slot.startTime}"/></dd>
                    </div>
                    <div>
                        <dt>Consultation fee</dt>
                        <dd><c:out value="${doctor.consultationFeeLabel}"/></dd>
                    </div>
                </dl>
            </section>

            <section class="panel booking-panel" aria-labelledby="reason-heading">
                <div>
                    <p class="eyebrow">Visit information</p>
                    <h2 id="reason-heading">Confirm your visit</h2>
                </div>

                <form id="bookingForm" method="post" action="${pageContext.request.contextPath}/book">
                    <input type="hidden" name="doctor_id" value="${doctor.doctorId}">
                    <input type="hidden" name="slot_id" value="${slot.slotId}">

                    <label for="reason">
                        Reason for Visit
                        <textarea id="reason" name="reason" rows="4" maxlength="255" required
                                  placeholder="Briefly describe your symptoms or reason for this appointment..."><c:out value="${param.reason}"/></textarea>
                    </label>

                    <div class="field-meta">
                        <span>Required &middot; up to 255 characters</span>
                        <span id="reasonCount" aria-live="polite">0 / 255</span>
                    </div>

                    <div class="actions">
                        <button type="submit" id="confirmBtn">Confirm Booking</button>
                        <a class="btn-secondary" href="${pageContext.request.contextPath}/slots?doctorId=${doctor.doctorId}">
                            Choose another slot
                        </a>
                    </div>
                </form>
            </section>
        </div>

        <aside class="panel price-panel" aria-labelledby="pricing-heading">
            <div class="panel-head">
                <div>
                    <p class="eyebrow">Billing quote</p>
                    <h2 id="pricing-heading">Price breakdown</h2>
                </div>
                <span class="plan-pill">Plan: <c:out value="${quote.insurancePlanLabel}"/></span>
            </div>

            <dl class="price-list">
                <div class="price-row">
                    <dt>Consultation fee</dt>
                    <dd><c:out value="${quote.consultationFeeLabel}"/></dd>
                </div>
                <div class="price-row ${quote.loyaltyDiscount > 0 ? 'discount' : ''}">
                    <dt>Loyalty discount</dt>
                    <dd>
                        <c:choose>
                            <c:when test="${quote.loyaltyDiscount > 0}">&minus;<c:out value="${quote.loyaltyDiscountLabel}"/></c:when>
                            <c:otherwise><c:out value="${quote.loyaltyDiscountLabel}"/></c:otherwise>
                        </c:choose>
                    </dd>
                </div>
                <div class="price-row ${quote.insuranceCovered > 0 ? 'discount' : ''}">
                    <dt>Insurance coverage (<c:out value="${quote.insurancePlanLabel}"/>)</dt>
                    <dd>
                        <c:choose>
                            <c:when test="${quote.insuranceCovered > 0}">&minus;<c:out value="${quote.insuranceCoveredLabel}"/></c:when>
                            <c:otherwise><c:out value="${quote.insuranceCoveredLabel}"/></c:otherwise>
                        </c:choose>
                    </dd>
                </div>
                <div class="price-row">
                    <dt>Booking fee</dt>
                    <dd><c:out value="${quote.bookingFeeLabel}"/></dd>
                </div>
            </dl>

            <div class="price-total">
                <span>Final total payable</span>
                <strong><c:out value="${quote.totalLabel}"/></strong>
            </div>

            <p class="price-note">
                Quote calculated by the Billing Service. Booking fee is never covered by insurance.
            </p>
        </aside>
    </div>
</main>
<jsp:include page="/WEB-INF/includes/footer.jsp"/>
<script>
    (function () {
        var form = document.getElementById("bookingForm");
        var reason = document.getElementById("reason");
        var counter = document.getElementById("reasonCount");
        var confirmBtn = document.getElementById("confirmBtn");

        function updateCounter() {
            var length = reason.value.length;
            counter.textContent = length + " / 255";
            if (reason.value.trim().length === 0) {
                reason.setCustomValidity("Please enter a reason for your visit.");
            } else {
                reason.setCustomValidity("");
            }
        }

        reason.addEventListener("input", updateCounter);
        updateCounter();

        form.addEventListener("submit", function (event) {
            updateCounter();
            if (!form.checkValidity()) {
                event.preventDefault();
                return;
            }
            confirmBtn.disabled = true;
            confirmBtn.textContent = "Confirming...";
        });
    })();
</script>
</body>
</html>
