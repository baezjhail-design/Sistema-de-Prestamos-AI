# 🎨 GUÍA DE ESTILO PRESTAFAST

## 📐 Paleta de Colores

```
┌─────────────────────────────────────────┐
│ COLORES PRINCIPALES                     │
├─────────────────────────────────────────┤
│ 🔵 Primario      #2D7FF9 (Azul)         │
│    └─ Hover      #1a5fe1                │
│    └─ Active     #0d4bc4                │
├─────────────────────────────────────────┤
│ 🎨 BACKGROUNDS                          │
│ 🟩 Card          #ffffff (Blanco)       │
│ 🟪 Input         #f8fafc (Gris claro)   │
│ 🟦 Main          #f5f7fb (Gris light)   │
├─────────────────────────────────────────┤
│ 📝 TEXTO                                │
│ 🔤 Principal     #1e293b (Oscuro)       │
│ 🔤 Secundario    #64748b (Gris)        │
│ 🔤 Muted         #94a3b8                │
├─────────────────────────────────────────┤
│ ⚠️  ESTADOS                             │
│ ✅ Success       #10b981 (Verde)        │
│ ⚠️  Warning      #f59e0b (Naranja)      │
│ ❌ Danger       #ef4444 (Rojo)         │
│ ℹ️  Info         #3b82f6 (Azul claro)   │
└─────────────────────────────────────────┘
```

---

## 🎯 Componentes y Estilos

### 1️⃣ Segmented Control (Selector de Pestañas)

**Características:**
- Barra indicadora azul debajo del tab activo
- Transición suave de colores
- Tab inactivo: Texto gris (#64748b)
- Tab activo: Texto azul (#2D7FF9), bold
- Sin bordes, solo indicador

**Ejemplo Visual:**
```
┌────────────────────────────────────────┐
│ Iniciar sesión │ Registrarse │ Confirmar │
│ ════════════════                       │  ← Barra indicadora azul
└────────────────────────────────────────┘
```

### 2️⃣ Campo de Entrada (Entry Field)

**Características:**
- Radio de esquinas: 14px
- Fondo: #f8fafc (gris claro)
- Borde: 1.5px #e2e8f0 (gris)
- Altura: 40px (inputs estándar)
- Altura: 42px (botones)

**Estados:**
```
Normal:           Foco:
┌──────────────┐  ┌──────────────┐
│ Usuario      │  │ Usuario      │  ← Borde azul 2px
└──────────────┘  └──────────────┘
  Gris            Azul + Resplandor
```

### 3️⃣ Botón Primario

**Características:**
- Color: #2D7FF9 (Azul PrestaFast)
- Hover: #1a5fe1 (Azul oscuro)
- Esquinas: 14px
- Altura: 42px
- Texto: Blanco bold
- Efecto: Hover color change

**Ejemplo:**
```
Normal:              Hover:
┌────────────────┐  ┌────────────────┐
│ Iniciar sesión │  │ Iniciar sesión │  ← Color más oscuro
└────────────────┘  └────────────────┘
 Azul PrestaFast     Azul Oscuro
```

### 4️⃣ Enlace de Texto

**Características:**
- Fondo: Transparente
- Texto: #2D7FF9 (Azul PrestaFast)
- Sin borde
- Hover: Igual color (solo pointer change)
- Ejemplo: "¿Olvidaste tu contraseña?"

---

## 📏 Espaciado y Tamaños

```
PADDING (Interior):
  Pequeño  (SM)  = 8px
  Normal   (MD)  = 16px  ← Estándar
  Grande   (LG)  = 24px
  XGrande  (XL)  = 32px  ← Paneles

BORDER RADIUS (Esquinas):
  Pequeño  (SM)  = 8px
  Normal   (MD)  = 14px  ← Estándar
  Grande   (LG)  = 16px  ← Paneles

TIPOGRAFÍA:
  Title    = 28px, bold      ← "⚡ PrestaFast"
  H1       = 22px, normal    ← Subtítulos
  H2       = 16px            ← Encabezados
  Body     = 13px            ← Texto cuerpo
  Small    = 11px            ← Labels
  Tiny     = 10px            ← Metadata
```

---

## 🎭 Consistencia Visual

### Panel Izquierdo (Branding)
```
┌──────────────────────────┐
│ 🔵                       │  ← Fondo azul primario
│                          │
│ ⚡ PrestaFast            │  ← Logo 28px bold, blanco
│ Gestión rápida...        │  ← Subtítulo 22px, blanco
│                          │
│ Acceso seguro a tu...    │  ← Descripción 11px, gris claro
│                          │
└──────────────────────────┘
```

### Panel Derecho (Interfaz)
```
┌────────────────────────────────┐
│ ⚪ Fondo blanco                 │
│ Esquinas: 16px redondeadas     │
│                                │
│ [Tab 1] [Tab 2] [Tab 3]        │
│ ═════════                      │
│                                │
│ Usuario                        │
│ ┌──────────────────────────┐   │
│ │ Ingresa tu usuario      │   │ ← Input 40px, bordes 14px
│ └──────────────────────────┘   │
│                                │
│ Contraseña                     │
│ ┌──────────────────────────┐   │
│ │ ••••••••••••••••••      │   │
│ └──────────────────────────┘   │
│                                │
│ ☐ Mostrar contraseña          │
│ ☐ Recordar usuario             │
│                                │
│ ┌──────────────────────────┐   │
│ │ Iniciar sesión          │   │ ← Botón 42px
│ └──────────────────────────┘   │
│                                │
│ ¿Olvidaste contraseña? →       │ ← Enlace azul derecha
│                                │
└────────────────────────────────┘
```

---

## ✅ Checklist de Consistencia

- [ ] Todos los inputs usan `ModernEntry` (14px radius)
- [ ] Todos los botones primarios: #2D7FF9 con hover #1a5fe1
- [ ] Texto principal: #1e293b (oscuro)
- [ ] Texto secundario: #64748b (gris)
- [ ] Padding consistente: 16px estándar, 24px en contenedores
- [ ] Bordes: gris #e2e8f0 normalmente
- [ ] Bordes en foco: azul #2D7FF9
- [ ] Esquinas: 14px inputs, 16px paneles
- [ ] Tipografía: Segoe UI consistente
- [ ] Altura inputs: 40px, botones: 42px

---

## 🚀 Uso en Componentes

### ModernEntry (Campo de Entrada)
```python
entry = ModernEntry(
    parent_frame,
    placeholder_text="Ingresa tu usuario",
)
entry.pack(fill="x", padx=16, pady=8)
```

### ModernSegmentedControl (Pestañas)
```python
tabs = ModernSegmentedControl(
    parent_frame,
    values=["Opción 1", "Opción 2", "Opción 3"],
    command=lambda idx: print(f"Tab {idx} seleccionado")
)
tabs.pack(fill="x", padx=24, pady=20)
```

### Botón Primario
```python
button = ctk.CTkButton(
    parent_frame,
    text="Acción",
    fg_color=THEME["PRIMARY"],           # #2D7FF9
    hover_color=THEME["BUTTON_HOVER"],   # #1a5fe1
    text_color="white",
    font=ctk.CTkFont(size=13, weight="bold"),
    height=42,
    corner_radius=THEME["BORDER_RADIUS"],
)
button.pack(fill="x", padx=16, pady=8)
```

---

**Versión**: 1.0  
**Framework**: CustomTkinter  
**Paleta**: PrestaFast Modern UI  
**Fecha**: 2026-07-14
