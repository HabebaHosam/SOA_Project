<footer class="footer">
    <p>MediBook clinic appointments</p>
</footer>
<script>
    (function () {
        document.querySelectorAll("select").forEach(function (select) {
            if (select.dataset.enhanced) return;
            select.dataset.enhanced = "1";

            var wrapper = document.createElement("div");
            wrapper.className = "mb-select";
            select.parentNode.insertBefore(wrapper, select);
            wrapper.appendChild(select);
            select.classList.add("mb-select-native");
            select.tabIndex = -1;

            var trigger = document.createElement("button");
            trigger.type = "button";
            trigger.className = "mb-select-trigger";
            trigger.setAttribute("aria-haspopup", "listbox");
            trigger.setAttribute("aria-expanded", "false");

            var labelSpan = document.createElement("span");
            var chevron = document.createElement("span");
            chevron.className = "mb-select-chevron";
            trigger.appendChild(labelSpan);
            trigger.appendChild(chevron);

            var menu = document.createElement("ul");
            menu.className = "mb-select-menu";
            menu.setAttribute("role", "listbox");

            function syncLabel() {
                var selected = select.options[select.selectedIndex];
                labelSpan.textContent = selected ? selected.textContent.trim() : "";
                menu.querySelectorAll(".mb-select-option").forEach(function (item, idx) {
                    item.classList.toggle("selected", idx === select.selectedIndex);
                });
            }

            Array.prototype.forEach.call(select.options, function (opt, index) {
                var li = document.createElement("li");
                li.className = "mb-select-option";
                li.setAttribute("role", "option");
                li.textContent = opt.textContent.trim();
                li.addEventListener("click", function (e) {
                    e.preventDefault();
                    e.stopPropagation();
                    select.selectedIndex = index;
                    syncLabel();
                    wrapper.classList.remove("open");
                    trigger.setAttribute("aria-expanded", "false");
                    select.dispatchEvent(new Event("change", { bubbles: true }));
                });
                menu.appendChild(li);
            });

            wrapper.addEventListener("click", function (e) {
                e.preventDefault();
            });

            trigger.addEventListener("click", function (e) {
                e.preventDefault();
                e.stopPropagation();
                var isOpen = wrapper.classList.toggle("open");
                trigger.setAttribute("aria-expanded", isOpen ? "true" : "false");
                document.querySelectorAll(".mb-select.open").forEach(function (other) {
                    if (other !== wrapper) {
                        other.classList.remove("open");
                        other.querySelector(".mb-select-trigger").setAttribute("aria-expanded", "false");
                    }
                });
            });

            wrapper.appendChild(trigger);
            wrapper.appendChild(menu);
            syncLabel();
        });

        document.addEventListener("click", function () {
            document.querySelectorAll(".mb-select.open").forEach(function (el) {
                el.classList.remove("open");
                el.querySelector(".mb-select-trigger").setAttribute("aria-expanded", "false");
            });
        });

        document.addEventListener("keydown", function (e) {
            if (e.key === "Escape") {
                document.querySelectorAll(".mb-select.open").forEach(function (el) {
                    el.classList.remove("open");
                    el.querySelector(".mb-select-trigger").setAttribute("aria-expanded", "false");
                });
            }
        });
    })();
</script>
