import customtkinter as ctk
from styles.theme import THEME


class PrimaryButton(ctk.CTkButton):
    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            fg_color=THEME["BUTTON_BG"],
            hover_color=THEME["BUTTON_HOVER"],
            text_color="#ffffff",
            corner_radius=THEME["BORDER_RADIUS"],
            **kwargs,
        )


class SecondaryButton(ctk.CTkButton):
    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            fg_color=THEME["CARD_BG"],
            hover_color=THEME["CARD_HOVER"],
            text_color=THEME["PRIMARY"],
            border_color=THEME["ACCENT"],
            border_width=1,
            corner_radius=THEME["BORDER_RADIUS"],
            **kwargs,
        )


class DangerButton(ctk.CTkButton):
    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            fg_color=THEME["DANGER"],
            hover_color="#dc2626",
            text_color="#ffffff",
            corner_radius=THEME["BORDER_RADIUS"],
            **kwargs,
        )
