import customtkinter as ctk
from styles.theme import THEME


class Navbar(ctk.CTkFrame):
    def __init__(self, master, title, actions=None):
        super().__init__(master, corner_radius=0, fg_color=THEME["CARD_BG"])
        self.title = title
        self.actions = actions or []
        self._build_ui()

    def _build_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=0)

        title_label = ctk.CTkLabel(
            self,
            text=self.title,
            font=ctk.CTkFont(size=THEME["FONT_SIZES"]["h1"], weight="bold"),
            anchor="w",
            text_color=THEME["PRIMARY"],
        )
        title_label.grid(row=0, column=0, sticky="w", padx=20, pady=10)

        for index, action in enumerate(self.actions):
            button = ctk.CTkButton(
                self,
                text=action.get("text", ""),
                command=action.get("command"),
                width=140,
                fg_color=THEME["ACCENT"],
                hover_color=THEME["BUTTON_HOVER"],
                corner_radius=THEME["BORDER_RADIUS"],
            )
            button.grid(row=0, column=index + 1, sticky="e", padx=(8, 20), pady=10)
