import customtkinter as ctk
from styles.theme import THEME


class Sidebar(ctk.CTkFrame):
    def __init__(self, master, sections=None, active_index=0, command=None, **kwargs):
        super().__init__(master, corner_radius=0, fg_color=THEME["PRIMARY"], **kwargs)
        self.sections = sections or []
        self.command = command
        self.active_index = active_index
        self._buttons = []
        self._build_ui()

    def _build_ui(self):
        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, fg_color=None)
        header.grid(row=0, column=0, sticky="ew", padx=12, pady=12)
        title = ctk.CTkLabel(
            header,
            text="⚡ PrestaFast",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="#ffffff",
        )
        title.pack(anchor="w")

        menu = ctk.CTkFrame(self, fg_color=None)
        menu.grid(row=1, column=0, sticky="nsew", padx=6, pady=6)
        menu.grid_columnconfigure(0, weight=1)

        for idx, item in enumerate(self.sections):
            label = item.get("text", "") if isinstance(item, dict) else str(item)
            btn = ctk.CTkButton(
                menu,
                text=label,
                fg_color=THEME["PRIMARY"],
                hover_color=THEME["ACCENT"],
                text_color="#ffffff",
                anchor="w",
                command=lambda _idx=idx: self._on_click(_idx),
            )
            btn.grid(row=idx, column=0, sticky="ew", pady=6, padx=6)
            self._buttons.append(btn)

        self._update_active()

    def _on_click(self, index):
        self.active_index = index
        self._update_active()
        if self.command:
            item = self.sections[index]
            payload = item.get("id") if isinstance(item, dict) else item
            self.command(payload)

    def _update_active(self):
        for idx, btn in enumerate(self._buttons):
            if idx == self.active_index:
                btn.configure(fg_color=THEME["ACCENT"], text_color="#011627")
            else:
                btn.configure(fg_color=THEME["PRIMARY"], text_color="#ffffff")
