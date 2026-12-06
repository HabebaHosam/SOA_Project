package com.medibook.model;

import java.time.LocalDate;
import java.time.format.DateTimeFormatter;
import java.time.format.DateTimeParseException;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

public final class SlotGrouper {

    private static final DateTimeFormatter LABEL =
            DateTimeFormatter.ofPattern("EEEE, d MMMM yyyy", Locale.ENGLISH);

    private SlotGrouper() {
    }

    public static List<SlotDay> byDate(List<Slot> slots) {
        Map<String, List<Slot>> grouped = new LinkedHashMap<>();
        if (slots != null) {
            for (Slot slot : slots) {
                String date = slot.getSlotDate() == null ? "" : slot.getSlotDate();
                grouped.computeIfAbsent(date, key -> new ArrayList<>()).add(slot);
            }
        }

        List<SlotDay> days = new ArrayList<>();
        for (Map.Entry<String, List<Slot>> entry : grouped.entrySet()) {
            days.add(new SlotDay(entry.getKey(), labelFor(entry.getKey()), entry.getValue()));
        }
        return days;
    }

    private static String labelFor(String isoDate) {
        try {
            return LocalDate.parse(isoDate).format(LABEL);
        } catch (DateTimeParseException ex) {
            return isoDate == null || isoDate.isBlank() ? "Unknown date" : isoDate;
        }
    }
}
