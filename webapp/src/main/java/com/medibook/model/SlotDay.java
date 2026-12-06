package com.medibook.model;

import java.util.List;

public class SlotDay {

    private final String date;
    private final String label;
    private final List<Slot> slots;

    public SlotDay(String date, String label, List<Slot> slots) {
        this.date = date;
        this.label = label;
        this.slots = slots;
    }

    public String getDate() {
        return date;
    }

    public String getLabel() {
        return label;
    }

    public List<Slot> getSlots() {
        return slots;
    }
}
