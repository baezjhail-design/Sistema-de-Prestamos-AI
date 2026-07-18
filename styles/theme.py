import customtkinter as ctk


# ============================================================================
# TEMA MODERNIZADO PARA PrestaFast
# ============================================================================
# Paleta de colores coherente con identidad visual:
# - Azul principal: #2D7FF9 (moderno y profesional)
# - Acentos y gradientes para efectos visuales
# - Grises neutros para jerarquía de contenido
# ============================================================================

THEME = {
    # ========== COLORES PRINCIPALES ==========
    # Color primario "PrestaFast" - azul moderno
    "PRIMARY": "#2D7FF9",
    
    # Acentos para énfasis
    "ACCENT": "#2D7FF9",
    "ACCENT_LIGHT": "#E0F0FF",
    
    # Estados de operación
    "SUCCESS": "#10b981",
    "WARNING": "#f59e0b",
    "DANGER": "#ef4444",
    "INFO": "#3b82f6",
    
    # ========== FONDOS Y SUPERFICIES ==========
    "BG_LIGHT": "#f5f7fb",        # Fondo principal ligero
    "BG_DARK": "#0f172a",         # Para modo oscuro (futuro)
    "CARD_BG": "#ffffff",         # Tarjetas blancas
    "CARD_HOVER": "#f8fafc",      # Estado hover suave
    "CARD_SHADOW": "#e2e8f0",     # Sombra suave (gris claro)
    
    # ========== BOTONES ==========
    "BUTTON_BG": "#2D7FF9",        # Botón primario azul PrestaFast
    "BUTTON_HOVER": "#1a5fe1",    # Hover más oscuro
    "BUTTON_ACTIVE": "#0d4bc4",   # Click/presión
    "BUTTON_TEXT": "#ffffff",     # Texto blanco en botones
    
    # ========== ENTRADA Y BORDES ==========
    "INPUT_BG": "#f8fafc",        # Fondo gris claro para inputs
    "INPUT_BORDER": "#e2e8f0",    # Borde gris neutral
    "INPUT_BORDER_FOCUS": "#2D7FF9",  # Borde azul al enfocarse
    "INPUT_FOCUS_GLOW": "#e0f0ff",    # Resplandor azul claro suave
    
    # ========== TEXTO ==========
    "TEXT_PRIMARY": "#1e293b",    # Texto principal oscuro
    "TEXT_SECONDARY": "#64748b",  # Texto secundario gris
    "TEXT_MUTED": "#94a3b8",      # Texto deshabilitado
    
    "MUTED": "#64748b",           # Alias para compatibilidad
    
    # ========== ESPACIADO Y BORDES ==========
    "PADDING": 16,                 # Padding aumentado (16px)
    "PADDING_SM": 8,              # Padding pequeño
    "PADDING_LG": 24,             # Padding grande
    "BORDER_RADIUS": 14,          # Radio de esquinas (14px)
    "BORDER_RADIUS_LG": 16,       # Esquinas grandes (16px)
    "BORDER_RADIUS_SM": 8,        # Esquinas pequeñas (8px)
    
    # ========== TIPOGRAFÍA ==========
    "FONT_FAMILY": "Segoe UI",
    "FONT_SIZES": {
        "title": 28,               # Títulos grandes (PrestaFast)
        "h1": 22,                  # Subtítulos principales
        "h2": 16,                  # Encabezados secundarios
        "body": 13,                # Texto de cuerpo
        "small": 11,               # Texto pequeño
        "tiny": 10,                # Ícono/étiqueta muy pequeña
    },
    
    # ========== PESOS DE FUENTE ==========
    "FONT_WEIGHTS": {
        "normal": "normal",
        "semibold": "bold",
        "bold": "bold",
    },
}

# ============================================================================
# PALETA DE GRADIENTES (para botones y efectos)
# ============================================================================
GRADIENTS = {
    "PRIMARY_GRADIENT": ("#2D7FF9", "#1a5fe1"),  # Azul principal → Azul oscuro
    "SUCCESS_GRADIENT": ("#10b981", "#059669"),  # Verde
    "WARNING_GRADIENT": ("#f59e0b", "#d97706"),  # Naranja
    "DANGER_GRADIENT": ("#ef4444", "#dc2626"),   # Rojo
}



def apply_theme(root: ctk.CTk):
    ctk.set_appearance_mode("light")
    try:
        ctk.set_default_color_theme({
            "primary_color": THEME["PRIMARY"],
            "accent_color": THEME["ACCENT"],
        })
    except Exception:
        pass
