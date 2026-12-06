package com.medibook.model;

import java.util.List;

public class SlotList {

    private List<Slot> slots;

    public List<Slot> getSlots() {
        return slots == null ? List.of() : slots;
    }
}
