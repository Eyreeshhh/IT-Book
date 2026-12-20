"""ITB Digital Library — Figma-inspired desktop GUI.

Install: python -m pip install customtkinter
Run:     python itb_digital_library_gui.py

One predefined library, with temporary capacities:
  5 computer seats, 8 individual seats, 8 group seats, 30 floor spots.
Each entry is one person-capacity spot. Status is stored in memory only.
No QR code, sensor, notification service, or external database.
"""

import tkinter as tk
import customtkinter as ctk


class LibraryModel:
    """All four groups use identical list-based occupancy operations."""

    def __init__(self):
        self.computer_seats = [False] * 5
        self.individual_seats = [False] * 8
        self.group_seats = [False] * 8
        self.floor_spaces = [False] * 30
        self.groups = {
            "Computer seats": ("C", self.computer_seats),
            "Individual seats": ("I", self.individual_seats),
            "Group seats": ("G", self.group_seats),
            "Floor space": ("F", self.floor_spaces),
        }

    def numbers(self, category=None):
        groups = [self.groups[category]] if category else self.groups.values()
        capacity = sum(len(items) for _, items in groups)
        occupied = sum(sum(items) for _, items in groups)
        return capacity, occupied, capacity - occupied

    def seat_id(self, category, index):
        prefix, items = self.groups[category]
        if not 0 <= index < len(items):
            raise IndexError("Spot does not exist")
        return f"{prefix}{index + 1}"

    def update(self, category, index, check_in):
        """Return (success, readable status message)."""
        if category not in self.groups:
            return False, "Unknown seat category."
        prefix, items = self.groups[category]
        if not 0 <= index < len(items):
            return False, "That spot does not exist."
        label = f"{prefix}{index + 1}"
        if check_in and items[index]:
            return False, f"{label} is already occupied."
        if not check_in and not items[index]:
            return False, f"{label} is already available."
        items[index] = check_in
        return True, f"{label} successfully {'checked in' if check_in else 'checked out'}."


ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

BG = "#092A3C"
CARD = "#123F50"
CARD_LIGHT = "#1B5362"
WHITE = "#F0FFFA"
MUTED = "#ADD5D2"
MINT = "#BFF9DD"
TEAL = "#2CD8B9"
GREEN = "#35D59A"
RED = "#FF9D9D"


class LibraryApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.model = LibraryModel()
        self.mode = tk.StringVar(value="Check In")
        self.title("ITB Digital Library — Seat Availability")
        self.geometry("465x835")
        self.minsize(420, 740)
        self.configure(fg_color=BG)
        self._popup = None

        # The subtle grid recalls the user's turquoise Figma design.
        self.grid_canvas = tk.Canvas(self, bg=BG, highlightthickness=0)
        self.grid_canvas.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.grid_canvas.bind("<Configure>", self._draw_grid)

        self.body = ctk.CTkFrame(self, fg_color="transparent")
        self.body.place(relx=0.5, rely=0.5, anchor="center", relwidth=.91, relheight=.94)
        self._build()
        self.refresh()

    def _draw_grid(self, event):
        self.grid_canvas.delete("grid")
        for x in range(0, event.width, 24):
            self.grid_canvas.create_line(x, 0, x, event.height, fill="#164357", tags="grid")
        for y in range(0, event.height, 24):
            self.grid_canvas.create_line(0, y, event.width, y, fill="#164357", tags="grid")

    def _build(self):
        ctk.CTkLabel(
            self.body, text="▣  ITB Digital Library", text_color=WHITE,
            font=ctk.CTkFont(size=25, weight="bold")
        ).pack(anchor="w", pady=(20, 2))
        ctk.CTkLabel(
            self.body, text="Find your space before you arrive.",
            text_color=MUTED, font=ctk.CTkFont(size=13)
        ).pack(anchor="w", pady=(0, 24))

        self.summary_box = ctk.CTkFrame(self.body, fg_color=CARD, corner_radius=18)
        self.summary_box.pack(fill="x", pady=(0, 18))
        ctk.CTkLabel(
            self.summary_box, text="CURRENT LIBRARY STATUS", text_color=MUTED,
            font=ctk.CTkFont(size=11, weight="bold")
        ).pack(anchor="w", padx=20, pady=(16, 8))

        stat_row = ctk.CTkFrame(self.summary_box, fg_color="transparent")
        stat_row.pack(fill="x", padx=14)
        self.stat_labels = {}
        for j, key in enumerate(("Occupied", "Available", "Capacity")):
            box = ctk.CTkFrame(stat_row, fg_color="transparent")
            box.grid(row=0, column=j, sticky="ew", padx=5)
            stat_row.grid_columnconfigure(j, weight=1)
            label = ctk.CTkLabel(
                box, text="—", text_color=GREEN if key == "Available" else WHITE,
                font=ctk.CTkFont(size=27, weight="bold")
            )
            label.pack()
            ctk.CTkLabel(
                box, text=key, text_color=MUTED,
                font=ctk.CTkFont(size=12)
            ).pack()
            self.stat_labels[key] = label
        self.progress = ctk.CTkProgressBar(
            self.summary_box, height=10, progress_color=GREEN,
            fg_color="#2A6571", corner_radius=9
        )
        self.progress.pack(fill="x", padx=20, pady=(19, 5))
        self.occupancy_note = ctk.CTkLabel(
            self.summary_box, text="", text_color=MUTED,
            font=ctk.CTkFont(size=11)
        )
        self.occupancy_note.pack(anchor="w", padx=20, pady=(0, 16))

        ctk.CTkLabel(
            self.body, text="Choose an action", text_color=WHITE,
            font=ctk.CTkFont(size=17, weight="bold")
        ).pack(anchor="w", pady=(0, 8))
        ctk.CTkSegmentedButton(
            self.body, values=["Check In", "Check Out"], variable=self.mode,
            fg_color=CARD, selected_color=TEAL,
            selected_hover_color="#25BFA3", unselected_color=CARD_LIGHT,
            text_color=BG,
            font=ctk.CTkFont(size=14, weight="bold"), height=40,
            command=lambda _: self.refresh()
        ).pack(fill="x", pady=(0, 22))

        ctk.CTkLabel(
            self.body, text="Please choose your space", text_color=WHITE,
            font=ctk.CTkFont(size=17, weight="bold")
        ).pack(anchor="w", pady=(0, 12))

        self.buttons = {}
        for category, title, icon in (
            ("Computer seats", "Computer seats", "▣"),
            ("Normal seats", "Normal seats", "▤"),
            ("Floor space", "Floor space", "◇"),
        ):
            frame = ctk.CTkFrame(self.body, fg_color=CARD, corner_radius=14)
            frame.pack(fill="x", pady=5)
            ctk.CTkLabel(
                frame, text=icon, text_color=MINT,
                font=ctk.CTkFont(size=24)
            ).pack(side="left", padx=(16, 12), pady=11)
            button = ctk.CTkButton(
                frame, text=title, anchor="w", fg_color=MINT,
                hover_color="#9DEACB", text_color="#0B776D",
                font=ctk.CTkFont(size=15, weight="bold"),
                corner_radius=18, height=36,
                command=lambda c=category: self.open_category(c)
            )
            button.pack(side="left", fill="x", expand=True, padx=(0, 10))
            number = ctk.CTkLabel(
                frame, text="", text_color=MINT,
                font=ctk.CTkFont(size=12, weight="bold"), width=65
            )
            number.pack(side="right", padx=(0, 9))
            self.buttons[category] = number

        self.status_message = ctk.CTkLabel(
            self.body, text="", text_color=MUTED, wraplength=380,
            font=ctk.CTkFont(size=12)
        )
        self.status_message.pack(anchor="w", pady=(17, 0))
        ctk.CTkLabel(
            self.body, text="Demo data only • resets when closed",
            text_color=MUTED, font=ctk.CTkFont(size=11)
        ).pack(side="bottom", pady=(15, 0))

    def refresh(self):
        total, used, available = self.model.numbers()
        for key, value in (("Occupied", used), ("Available", available), ("Capacity", total)):
            self.stat_labels[key].configure(text=str(value))
        self.progress.set(used / total if total else 0)
        seats_available = sum(self.model.numbers(k)[2] for k in (
            "Computer seats", "Individual seats", "Group seats"
        ))
        floor_available = self.model.numbers("Floor space")[2]
        self.occupancy_note.configure(
            text=f"{used / total:.0%} occupied  •  {seats_available} seats + "
                 f"{floor_available} floor spots available"
        )
        for category, names in (
            ("Computer seats", ["Computer seats"]),
            ("Normal seats", ["Individual seats", "Group seats"]),
            ("Floor space", ["Floor space"]),
        ):
            free = sum(self.model.numbers(name)[2] for name in names)
            self.buttons[category].configure(text=f"{free} free")
        if available == 0:
            self.status_message.configure(text="All 51 spots are currently occupied.", text_color=RED)
        else:
            action = "occupy" if self.mode.get() == "Check In" else "release"
            self.status_message.configure(
                text=f"Choose a category to {action} a spot.", text_color=MUTED
            )

    def open_category(self, category):
        if category == "Normal seats":
            self._normal_seat_dialog()
        else:
            self._seat_dialog(category)

    def _make_popup(self, title, geometry="405x610"):
        if self._popup is not None and self._popup.winfo_exists():
            self._popup.destroy()
        popup = ctk.CTkToplevel(self)
        popup.title(title)
        popup.geometry(geometry)
        popup.configure(fg_color=BG)
        popup.transient(self)
        popup.grab_set()
        popup.after(100, popup.lift)
        self._popup = popup
        return popup

    def _normal_seat_dialog(self):
        popup = self._make_popup("Choose a normal seat type", "390x295")
        ctk.CTkLabel(
            popup, text="Normal seats", text_color=WHITE,
            font=ctk.CTkFont(size=22, weight="bold")
        ).pack(pady=(26, 8))
        ctk.CTkLabel(
            popup, text="Which type would you like?", text_color=MUTED
        ).pack(pady=(0, 15))
        for category in ("Individual seats", "Group seats"):
            capacity, used, free = self.model.numbers(category)
            ctk.CTkButton(
                popup, text=f"{category}   ({free}/{capacity} available)",
                height=48, fg_color=MINT, text_color=BG,
                hover_color="#9DEACB", corner_radius=15,
                command=lambda c=category: self._seat_dialog(c)
            ).pack(fill="x", padx=28, pady=6)

    def _seat_dialog(self, category):
        prefix, spaces = self.model.groups[category]
        popup = self._make_popup(category, "420x650")
        _, occupied, available = self.model.numbers(category)
        ctk.CTkLabel(
            popup, text=category, text_color=WHITE,
            font=ctk.CTkFont(size=24, weight="bold")
        ).pack(anchor="w", padx=25, pady=(20, 2))
        action = self.mode.get()
        ctk.CTkLabel(
            popup, text=f"{action}  •  {available} available  •  {occupied} occupied",
            text_color=MUTED, font=ctk.CTkFont(size=13)
        ).pack(anchor="w", padx=25, pady=(0, 14))

        holder = ctk.CTkScrollableFrame(
            popup, fg_color=CARD, corner_radius=16
        )
        holder.pack(fill="both", expand=True, padx=20, pady=(0, 12))
        selection = tk.IntVar(value=-1)
        buttons = []
        for idx, is_occupied in enumerate(spaces):
            label = f"{prefix}{idx + 1}"
            permitted = (not is_occupied) if action == "Check In" else is_occupied
            btn = ctk.CTkButton(
                holder, text=f"{label}\n{'Occupied' if is_occupied else 'Available'}",
                width=77, height=62, corner_radius=10,
                fg_color="#286C69" if not is_occupied else "#5A6874",
                hover_color="#2EA68E" if permitted else "#5A6874",
                text_color=WHITE,
                state="normal" if permitted else "disabled",
                font=ctk.CTkFont(size=12, weight="bold")
            )
            btn.grid(row=idx // 4, column=idx % 4, padx=5, pady=6)
            if permitted:
                btn.configure(command=lambda i=idx: choose(i))
            buttons.append(btn)

        info = ctk.CTkLabel(
            popup, text="Select a spot above.", text_color=MUTED,
            font=ctk.CTkFont(size=12)
        )
        info.pack(padx=20, pady=(0, 7))
        confirm = ctk.CTkButton(
            popup, text=f"Confirm {action}", state="disabled", height=42,
            fg_color=MINT, hover_color="#9DEACB", text_color=BG,
            font=ctk.CTkFont(size=14, weight="bold")
        )
        confirm.pack(fill="x", padx=35, pady=(0, 20))

        def choose(idx):
            selection.set(idx)
            for n, btn in enumerate(buttons):
                if btn.cget("state") == "normal":
                    btn.configure(border_width=3 if n == idx else 0,
                                  border_color=MINT)
            info.configure(text=f"Selected: {prefix}{idx + 1}")
            confirm.configure(state="normal")

        def do_action():
            idx = selection.get()
            if idx < 0:
                return
            ok, message = self.model.update(category, idx, action == "Check In")
            if ok:
                popup.destroy()
                self._popup = None
                self.refresh()
                self.status_message.configure(text=message, text_color=GREEN)
            else:
                info.configure(text=message, text_color=RED)

        confirm.configure(command=do_action)


if __name__ == "__main__":
    LibraryApp().mainloop()
