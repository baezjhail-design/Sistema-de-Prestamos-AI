import customtkinter as ctk
from styles.theme import THEME


class KpiCard(ctk.CTkFrame):
    def __init__(self, master, title, value, subtitle="", color=None, **kwargs):
        super().__init__(master, corner_radius=THEME["BORDER_RADIUS"], fg_color=THEME["CARD_BG"], **kwargs)
        self._title = title
        self._value = value
        self._subtitle = subtitle
        self._color = color or THEME["ACCENT"]
        self._build_ui()

    def _build_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        ctk.CTkLabel(
            self,
            text=self._title,
            font=ctk.CTkFont(size=THEME["FONT_SIZES"]["body"], weight="bold"),
            anchor="w",
        ).grid(row=0, column=0, padx=12, pady=(10, 4), sticky="w")

        ctk.CTkLabel(
            self,
            text=self._value,
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=self._color,
            anchor="w",
        ).grid(row=1, column=0, padx=12, pady=(0, 4), sticky="w")

        ctk.CTkLabel(
            self,
            text=self._subtitle,
            font=ctk.CTkFont(size=THEME["FONT_SIZES"]["small"]),
            text_color=THEME["MUTED"],
            anchor="w",
        ).grid(row=2, column=0, padx=12, pady=(0, 10), sticky="w")

        self.bind("<Enter>", lambda e: self.configure(fg_color=THEME["CARD_HOVER"]))
        self.bind("<Leave>", lambda e: self.configure(fg_color=THEME["CARD_BG"]))
