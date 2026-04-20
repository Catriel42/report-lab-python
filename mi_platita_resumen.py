from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, KeepTogether, PageBreak
)
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus.flowables import Flowable
import os

# ── Register fonts ──────────────────────────────────────────────────────────
FONT_DIR = "./fonts/Plus_Jakarta_Sans/static"
pdfmetrics.registerFont(TTFont("PJS", f"{FONT_DIR}/PlusJakartaSans-Regular.ttf"))
pdfmetrics.registerFont(TTFont("PJS-Bold", f"{FONT_DIR}/PlusJakartaSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("PJS-SemiBold", f"{FONT_DIR}/PlusJakartaSans-Medium.ttf"))
pdfmetrics.registerFont(TTFont("PJS-Light", f"{FONT_DIR}/PlusJakartaSans-Light.ttf"))
pdfmetrics.registerFontFamily("PJS", normal="PJS", bold="PJS-Bold")

# ── Color palette ─────────────────────────────────────────────────────────
TEAL_DARK   = colors.HexColor("#115E59")
TEAL_MID    = colors.HexColor("#0D9488")
TEAL_LIGHT  = colors.HexColor("#14B8A6")
YELLOW      = colors.HexColor("#F59E0B")
ORANGE      = colors.HexColor("#F97316")
GREEN       = colors.HexColor("#16A34A")
RED         = colors.HexColor("#EF4444")
SLATE_DARK  = colors.HexColor("#0F172A")
SLATE_MID   = colors.HexColor("#94A3B8")
SLATE_LIGHT = colors.HexColor("#F1F5F9")
WHITE       = colors.white
BG_PAGE     = colors.HexColor("#F8FAFC")

W, H = A4

# ── Custom Flowables ─────────────────────────────────────────────────────

class ColorBar(Flowable):
    """Full-width accent bar."""
    def __init__(self, height=3, color=TEAL_MID, width_frac=1.0):
        super().__init__()
        self.bar_height = height
        self.bar_color = color
        self.width_frac = width_frac
        self.height = height + 2

    def draw(self):
        self.canv.setFillColor(self.bar_color)
        w = self.width_frac * self.canv._pagesize[0]
        self.canv.rect(0, 0, w, self.bar_height, fill=1, stroke=0)


class TagBadge(Flowable):
    """Pill-shaped colored badge."""
    def __init__(self, text, bg=TEAL_LIGHT, fg=WHITE, font_size=8):
        super().__init__()
        self.text = text
        self.bg = bg
        self.fg = fg
        self.font_size = font_size
        self.height = font_size + 10
        self.width = len(text) * font_size * 0.62 + 18

    def draw(self):
        r = self.height / 2
        self.canv.setFillColor(self.bg)
        self.canv.roundRect(0, 0, self.width, self.height, r, fill=1, stroke=0)
        self.canv.setFillColor(self.fg)
        self.canv.setFont("PJS-SemiBold", self.font_size)
        self.canv.drawCentredString(self.width / 2, (self.height - self.font_size) / 2 + 1, self.text)


class SectionHeader(Flowable):
    """Numbered section header with left accent bar."""
    def __init__(self, number, title, subtitle=""):
        super().__init__()
        self.number = number
        self.title = title
        self.subtitle = subtitle
        self.height = 52

    def draw(self):
        c = self.canv
        # Number bubble
        c.setFillColor(TEAL_MID)
        c.circle(18, 28, 16, fill=1, stroke=0)
        c.setFillColor(WHITE)
        c.setFont("PJS-Bold", 13)
        c.drawCentredString(18, 23, str(self.number))
        # Title
        c.setFillColor(SLATE_DARK)
        c.setFont("PJS-Bold", 18)
        c.drawString(42, 30, self.title)
        # Subtitle
        if self.subtitle:
            c.setFillColor(SLATE_MID)
            c.setFont("PJS", 10)
            c.drawString(42, 14, self.subtitle)
        # Underline
        c.setStrokeColor(TEAL_LIGHT)
        c.setLineWidth(1.5)
        c.line(0, 0, 480, 0)


class FeatureCard(Flowable):
    """Card for individual features."""
    def __init__(self, icon, title, body, accent=TEAL_MID, card_width=220, card_height=90):
        super().__init__()
        self.icon = icon
        self.title = title
        self.body = body
        self.accent = accent
        self.card_width = card_width
        self.card_height = card_height
        self.width = card_width
        self.height = card_height

    def draw(self):
        c = self.canv
        cw, ch = self.card_width, self.card_height
        # Background
        c.setFillColor(WHITE)
        c.roundRect(0, 0, cw, ch, 8, fill=1, stroke=0)
        # Left accent stripe
        c.setFillColor(self.accent)
        c.roundRect(0, 0, 5, ch, 3, fill=1, stroke=0)
        # Icon circle
        c.setFillColor(self.accent)
        c.setFillAlpha(0.12)
        c.circle(26, ch - 22, 12, fill=1, stroke=0)
        c.setFillAlpha(1)
        c.setFillColor(self.accent)
        c.setFont("PJS-Bold", 12)
        c.drawCentredString(26, ch - 26, self.icon)
        # Title
        c.setFillColor(SLATE_DARK)
        c.setFont("PJS-Bold", 10)
        c.drawString(44, ch - 20, self.title)
        # Body
        c.setFillColor(SLATE_MID)
        c.setFont("PJS", 8)
        # Wrap text manually
        words = self.body.split()
        line, lines = "", []
        for w in words:
            test = line + (" " if line else "") + w
            if c.stringWidth(test, "PJS", 8) < cw - 54:
                line = test
            else:
                lines.append(line)
                line = w
        if line:
            lines.append(line)
        y = ch - 36
        for l in lines[:4]:
            c.drawString(44, y, l)
            y -= 12


class CoverHeader(Flowable):
    """Full cover page header block."""
    def __init__(self, page_width, page_height):
        super().__init__()
        self.pw = page_width
        self.ph = page_height
        self.width = page_width
        self.height = page_height * 0.42

    def draw(self):
        c = self.canv
        h = self.height
        # Background gradient via layered rects
        c.setFillColor(TEAL_DARK)
        c.rect(-50, 0, self.pw + 100, h, fill=1, stroke=0)
        # Decorative circles
        c.setFillColor(TEAL_MID)
        c.setFillAlpha(0.35)
        c.circle(self.pw - 60, h - 30, 90, fill=1, stroke=0)
        c.setFillAlpha(0.2)
        c.circle(self.pw - 20, h + 30, 130, fill=1, stroke=0)
        c.setFillAlpha(0.15)
        c.circle(80, 10, 70, fill=1, stroke=0)
        c.setFillAlpha(1)
        # Tagline pill
        c.setFillColor(YELLOW)
        c.roundRect(25, h - 50, 110, 22, 11, fill=1, stroke=0)
        c.setFillColor(SLATE_DARK)
        c.setFont("PJS-SemiBold", 9)
        c.drawString(35, h - 43, "RESUMEN EJECUTIVO")
        # Title
        c.setFillColor(WHITE)
        c.setFont("PJS-Bold", 36)
        c.drawString(25, h - 100, "Mi Platita")
        c.setFont("PJS-Light", 18)
        c.drawString(25, h - 124, "Personal Finance App")
        # Divider
        c.setStrokeColor(TEAL_LIGHT)
        c.setLineWidth(1)
        c.line(25, h - 136, 300, h - 136)
        # Sub
        c.setFillColor(SLATE_LIGHT)
        c.setFont("PJS", 10)
        c.drawString(25, h - 154, "Gestión inteligente de finanzas personales")
        c.drawString(25, h - 168, "con IA conversacional y gamificación")
        # Version chip
        c.setFillColor(colors.HexColor("#0D9488"))
        c.setFillAlpha(0.5)
        c.roundRect(25, h - 198, 72, 18, 9, fill=1, stroke=0)
        c.setFillAlpha(1)
        c.setFillColor(WHITE)
        c.setFont("PJS-SemiBold", 8)
        c.drawString(34, h - 192, "v1.0 — 2026")


# ── Styles ────────────────────────────────────────────────────────────────

def make_styles():
    return {
        "h1": ParagraphStyle("h1", fontName="PJS-Bold", fontSize=22, textColor=SLATE_DARK,
                            spaceAfter=6, spaceBefore=14, leading=28),
        "h2": ParagraphStyle("h2", fontName="PJS-Bold", fontSize=15, textColor=TEAL_MID,
                            spaceAfter=4, spaceBefore=10, leading=20),
        "h3": ParagraphStyle("h3", fontName="PJS-SemiBold", fontSize=11, textColor=SLATE_DARK,
                            spaceAfter=3, spaceBefore=6, leading=15),
        "body": ParagraphStyle("body", fontName="PJS", fontSize=9.5, textColor=SLATE_DARK,
                            spaceAfter=4, leading=15),
        "body_light": ParagraphStyle("body_light", fontName="PJS-Light", fontSize=9.5,
                                    textColor=SLATE_DARK, spaceAfter=4, leading=15),
        "small": ParagraphStyle("small", fontName="PJS", fontSize=8, textColor=SLATE_MID,
                                spaceAfter=2, leading=12),
        "small_light": ParagraphStyle("small_light", fontName="PJS", fontSize=8, textColor=WHITE,
                                spaceAfter=2, leading=12),
        "quote": ParagraphStyle("quote", fontName="PJS", fontSize=10.5, textColor=WHITE,
                                spaceAfter=4, leading=16, leftIndent=16, rightIndent=16),
        "bullet": ParagraphStyle("bullet", fontName="PJS", fontSize=9.5, textColor=SLATE_DARK,
                                spaceAfter=3, leading=14, leftIndent=14,
                                bulletIndent=4, bulletFontName="PJS-Bold",
                                bulletFontSize=9.5, bulletColor=TEAL_MID),
        "label": ParagraphStyle("label", fontName="PJS-Bold", fontSize=8, textColor=TEAL_MID,
                                spaceAfter=1, leading=10, letterSpacing=0.5),
        "cover_problem": ParagraphStyle("cover_problem", fontName="PJS-Bold", fontSize=20,
                                        textColor=SLATE_DARK, leading=26, spaceAfter=6),
        "cover_body": ParagraphStyle("cover_body", fontName="PJS", fontSize=10,
                                    textColor=SLATE_DARK, leading=16, spaceAfter=4),
        "body_white": ParagraphStyle("body_white", fontName="PJS", fontSize=9.5, textColor=SLATE_LIGHT,
                            spaceAfter=4, leading=15),
    }

S = make_styles()

def bullet(text, accent=TEAL_MID):
    return Paragraph(f'<bullet bulletColor="#{accent.hexval()[1:]}" bulletIndent="4">•</bullet> {text}', S["bullet"])

def sp(n=6): return Spacer(1, n)
def rule(color=SLATE_LIGHT, thickness=1): return HRFlowable(width="100%", thickness=thickness, color=color, spaceAfter=6, spaceBefore=6)

# ── Page background ───────────────────────────────────────────────────────

def page_bg(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(BG_PAGE)
    canvas.rect(0, 0, W, H, fill=1, stroke=0)
    # Subtle top bar
    canvas.setFillColor(TEAL_DARK)
    canvas.rect(0, H - 6, W, 6, fill=1, stroke=0)
    # Footer
    canvas.setFillColor(SLATE_DARK)
    canvas.rect(0, 0, W, 28, fill=1, stroke=0)
    canvas.setFillColor(SLATE_MID)
    canvas.setFont("PJS", 7.5)
    canvas.drawString(25, 10, "Mi Platita — Resumen Ejecutivo")
    canvas.setFillColor(TEAL_LIGHT)
    canvas.drawRightString(W - 25, 10, f"Página {doc.page}")
    canvas.restoreState()

def cover_bg(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(BG_PAGE)
    canvas.rect(0, 0, W, H, fill=1, stroke=0)
    canvas.restoreState()

# ── Build content ─────────────────────────────────────────────────────────

def build():
    out = "./mi_platita_resumen.pdf"
    doc = SimpleDocTemplate(
        out, pagesize=A4,
        leftMargin=25*mm, rightMargin=25*mm,
        topMargin=18*mm, bottomMargin=22*mm,
        title="Mi Platita – Resumen Ejecutivo"
    )

    story = []

    # ══════════════════════════════════════════════════
    # COVER PAGE
    # ══════════════════════════════════════════════════
    story.append(CoverHeader(W, H))

    story.append(sp(80))

    team_names_data = [
        [Paragraph("EQUIPO", S["label"])],
        [Paragraph("Luciana Elizabeth Flores Torrico", S["body"])],
        [Paragraph("Gabriel Ayar Mendoza Escobar", S["body"])],
        [Paragraph("Pedro Catriel Pereira Torrez", S["body"])],
        [Paragraph("Fernando Pinto Villarroel", S["body"])],
    ]

    team_names_table = Table(team_names_data, colWidths=[155*mm])
    team_names_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), TEAL_DARK),
        ("TEXTCOLOR", (0, 0), (-1, 0), TEAL_LIGHT),
        ("TOPPADDING", (0, 0), (-1, 0), 8),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
        ("BACKGROUND", (0, 1), (-1, -1), WHITE),
        ("TOPPADDING", (0, 1), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 1), (-1, -1), 7),
        ("LEFTPADDING", (0, 0), (-1, -1), 14),
        ("RIGHTPADDING", (0, 0), (-1, -1), 14),
        ("LINEBEFORE", (0, 1), (0, -1), 3, TEAL_LIGHT),
        ("LINEBELOW", (0, 1), (-1, -1), 0.5, SLATE_LIGHT),
        ("ROUNDEDCORNERS", [8]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))

    details_data = [
        [Paragraph("DETALLES DEL PROYECTO", S["label"])],
        [Paragraph("<b>Categoría:</b> Fintech", S["body"])],
        [Paragraph("<b>Lugar:</b> Cochabamba, Bolivia", S["body"])],
        [Paragraph("<b>Año:</b> 2026", S["body"])],
    ]

    details_table = Table(details_data, colWidths=[155*mm])
    details_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), TEAL_DARK),
        ("TEXTCOLOR", (0, 0), (-1, 0), TEAL_LIGHT),
        ("TOPPADDING", (0, 0), (-1, 0), 8),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
        ("BACKGROUND", (0, 1), (-1, -1), WHITE),
        ("TOPPADDING", (0, 1), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 1), (-1, -1), 7),
        ("LEFTPADDING", (0, 0), (-1, -1), 14),
        ("RIGHTPADDING", (0, 0), (-1, -1), 14),
        ("LINEBEFORE", (0, 1), (0, -1), 3, YELLOW),
        ("LINEBELOW", (0, 1), (-1, -1), 0.5, SLATE_LIGHT),
        ("ROUNDEDCORNERS", [8]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))

    story.append(team_names_table)
    story.append(sp(16))
    story.append(details_table)

    story.append(PageBreak())

    # Problem statement card
    problem_data = [
        [Paragraph('<b>"El dinero existe, pero no se gestiona"</b>', S["cover_problem"])],
        [Paragraph(
            "Muchas personas generan ingresos, realizan pagos y toman decisiones financieras constantemente, "
            "pero lo hacen <b>sin herramientas claras</b> para entender, planificar o mejorar su situación económica. "
            "Aunque existen servicios financieros formales, su uso no siempre responde a confianza, comprensión o utilidad percibida.",
            S["cover_body"])],
    ]
    prob_table = Table(problem_data, colWidths=[155*mm])
    prob_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), WHITE),
        ("ROUNDEDCORNERS", [10]),
        ("TOPPADDING", (0, 0), (-1, -1), 14),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 14),
        ("LEFTPADDING", (0, 0), (-1, -1), 18),
        ("RIGHTPADDING", (0, 0), (-1, -1), 18),
        ("LINEABOVE", (0, 0), (-1, 0), 4, YELLOW),
    ]))
    story.append(prob_table)
    story.append(sp(14))

    # Constraint pills row
    constraints_data = [[
        Paragraph("  Sin asumir falta de acceso", S["small_light"]),
        Paragraph("  Considera factores emocionales", S["small_light"]),
        Paragraph("  Útil sin conocimientos previos", S["small_light"]),
        Paragraph("  Más que una billetera digital", S["small_light"]),
    ]]
    ct = Table(constraints_data, colWidths=[38*mm]*4)
    ct.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), TEAL_DARK),
        ("TEXTCOLOR", (0, 0), (-1, -1), WHITE),
        ("FONTNAME", (0, 0), (-1, -1), "PJS"),
        ("FONTSIZE", (0, 0), (-1, -1), 7.5),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("ROUNDEDCORNERS", [6]),
    ]))
    story.append(ct)
    story.append(sp(20))

    # ══════════════════════════════════════════════════
    # SECCIÓN 1 — PROBLEMA INTERPRETADO
    # ══════════════════════════════════════════════════
    story.append(SectionHeader(1, "Problema Interpretado",
                                "Cómo entendemos el reto"))
    story.append(sp(12))

    story.append(Paragraph(
        "El verdadero problema no es la falta de dinero ni de acceso a servicios bancarios. "
        "Es la <b>falta de relación consciente con el dinero</b>: la gente gasta, recibe, y paga, "
        "pero pocas veces conecta esas acciones con su bienestar financiero o emocional.",
        S["body"]))
    story.append(sp(6))

    # Three column insight cards
    insights = [
        ("", "Gasto invisible", "Las pequeñas compras diarias se acumulan sin ser percibidas como un patrón.", TEAL_MID),
        ("", "Dimensión emocional", "El gasto está ligado al estado emocional: estrés, aburrimiento, celebración.", ORANGE),
        ("", "Sin referencia", "Sin datos históricos, el usuario no sabe si está mejorando o empeorando.", YELLOW),
    ]
    cards_data = [[
    FeatureCard(insights[0][0], insights[0][1], insights[0][2], accent=insights[0][3], card_width=150, card_height=90),
    FeatureCard(insights[1][0], insights[1][1], insights[1][2], accent=insights[1][3], card_width=160, card_height=90),
    FeatureCard(insights[2][0], insights[2][1], insights[2][2], accent=insights[2][3], card_width=150, card_height=90),
    ]]

    card_table = Table(cards_data, colWidths=[56*mm, 62*mm, 56*mm])
    card_table.setStyle(TableStyle([
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 3),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3),
    ]))
    # Wrapper con offset a la derecha
    wrapper = Table([[card_table]], colWidths=[162*mm])
    wrapper.setStyle(TableStyle([
        ("LEFTPADDING", (0, 0), (-1, -1), 5),  # <-- ajusta este número
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
    ]))
    story.append(wrapper)

    story.append(Paragraph(
        "Adicionalmente, las soluciones actuales asumen un ingreso fijo, una cuenta bancaria y un nivel de "
        "educación financiera que <b>la mayoría de los usuarios bolivianos y latinoamericanos no tienen como punto de partida</b>. "
        "El desafío es crear una herramienta que funcione desde cero, con ingresos irregulares y sin jerga financiera.",
        S["body"]))

    story.append(sp(8))
    story.append(rule(TEAL_LIGHT, 0.5))

    # ══════════════════════════════════════════════════
    # SECCIÓN 2 — SOLUCIÓN PROPUESTA
    # ══════════════════════════════════════════════════
    story.append(sp(8))
    story.append(SectionHeader(2, "Solución Propuesta",
                                "Qué es Mi Platita y cómo funciona"))
    story.append(sp(12))

    # Hero definition box
    hero_data = [[
        Paragraph(
            "<b>Mi Platita</b> es una aplicación móvil de finanzas personales que combina "
            "registro de transacciones, análisis de comportamiento financiero, interacción conversacional con IA, "
            "y gamificación social — todo pensado para usuarios con ingresos variables en contextos latinoamericanos.",
            S["body"])
    ]]
    hero_t = Table(hero_data, colWidths=[155*mm])
    hero_t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), TEAL_MID),
        ("TEXTCOLOR", (0, 0), (-1, -1), WHITE),
        ("TOPPADDING", (0, 0), (-1, -1), 16),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 16),
        ("LEFTPADDING", (0, 0), (-1, -1), 20),
        ("RIGHTPADDING", (0, 0), (-1, -1), 20),
        ("ROUNDEDCORNERS", [10]),
        ("FONTNAME", (0, 0), (-1, -1), "PJS"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("LEADING", (0, 0), (-1, -1), 16),
    ]))
    story.append(hero_t)
    story.append(sp(12))

    story.append(Paragraph("Pilares funcionales", S["h2"]))
    story.append(sp(4))

    pillars = [
        ("", "Dashboard Centralizado",
            "Panel principal con balance total, transacciones recientes, resumen diario y métricas de comportamiento en tiempo real.",
            TEAL_MID),
        ("", "IA Conversacional",
            "Asistente integrado que analiza patrones, responde consultas en lenguaje natural y sugiere mejoras personalizadas.",
            TEAL_MID),
        ("", "Calendario Financiero",
            "Vista mensual con días codificados por colores según tipo de movimiento: deudas, ingresos, fines de semana, fechas importantes.",
            TEAL_LIGHT),
        ("", "Sistema de Gamificación",
            "XP y logros por hábitos positivos: ahorrar, pagar a tiempo, aumentar ingresos. Rankings y comparaciones con amigos.",
            YELLOW),
        ("", "Comunidad y Social",
            "Red de conexiones para comparar progreso, compartir tips y acceder a contenido comunitario motivacional.",
            ORANGE),
        ("", "Micro-educación Financiera",
            "Tips contextuales, lecciones breves y sugerencias sutiles integradas en el flujo natural de uso de la app.",
            GREEN),
        ]

# 2-col grid
    for i in range(0, len(pillars), 2):
        row_items = []
        for icon, title, body, accent in pillars[i:i+2]:
            row_items.append(FeatureCard(icon, title, body, accent=accent, card_width=218, card_height=90))
        if len(row_items) == 1:
            row_items.append(Spacer(228, 90))
        t = Table([row_items], colWidths=[82*mm, 82*mm])
        t.setStyle(TableStyle([
            ("LEFTPADDING", (0, 0), (-1, -1), 1),
            ("RIGHTPADDING", (0, 0), (-1, -1), 1),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ]))
        wrapper = Table([[t]], colWidths=[155*mm])
        wrapper.setStyle(TableStyle([
            ("LEFTPADDING", (0, 0), (-1, -1), 0),  # <-- offset izquierdo de toda la grid
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ("TOPPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ]))
        story.append(wrapper)
        story.append(sp(12))
    story.append(rule(TEAL_LIGHT, 0.5))

    # ══════════════════════════════════════════════════
    # SECCIÓN 3 — USUARIO OBJETIVO
    # ══════════════════════════════════════════════════
    story.append(SectionHeader(3, "Usuario Objetivo",
                                "Quién lo usaría realmente"))
    story.append(sp(12))

    personas_data = [
        ["Perfil", "Situación Financiera", "Necesidad Principal"],
        ["Profesional independiente\n18–35 años", "Ingresos variables por\nproyectos o freelance", "Entender cuánto ganó\ny cuánto puede gastar"],
        ["Vendedor/comerciante\n25–45 años", "Caja diaria irregular,\nmezcla negocio/personal", "Separar finanzas y\nver tendencias reales"],
        ["Estudiante universitario\n18–24 años", "Mesada o trabajo parcial,\ngastos impredecibles", "Controlar impulsos y\naprender a ahorrar"],
        ["Familia joven\n28–40 años", "Ingreso fijo + extras\nesporádicos", "Planificar pagos y\nreducir gastos hormiga"],
    ]

    col_widths = [42*mm, 52*mm, 54*mm]
    pt = Table(personas_data, colWidths=col_widths)
    pt.setStyle(TableStyle([
        # Header
        ("BACKGROUND", (0, 0), (-1, 0), TEAL_MID),
        ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
        ("FONTNAME", (0, 0), (-1, 0), "PJS-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 9),
        ("ALIGN", (0, 0), (-1, 0), "CENTER"),
        # Body rows
        ("FONTNAME", (0, 1), (-1, -1), "PJS"),
        ("FONTSIZE", (0, 1), (-1, -1), 8.5),
        ("TEXTCOLOR", (0, 1), (-1, -1), SLATE_DARK),
        ("ALIGN", (0, 0), (0, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, SLATE_LIGHT]),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
        ("ROUNDEDCORNERS", [6]),
    ]))
    story.append(pt)
    story.append(sp(10))

    story.append(Paragraph(
        "El denominador común es que <b>ninguno necesita saber de finanzas para empezar</b>. "
        "Mi Platita se adapta al nivel de conocimiento del usuario y le enseña mientras lo usa.",
        S["body"]))

    story.append(PageBreak())

    # ══════════════════════════════════════════════════
    # SECCIÓN 4 — CÓMO FUNCIONA EN LA PRÁCTICA
    # ══════════════════════════════════════════════════
    story.append(sp(8))
    story.append(SectionHeader(4, "Cómo Funciona en la Práctica",
                                "Flujo paso a paso del usuario"))
    story.append(sp(12))

    steps = [
        ("01", TEAL_MID, "Registro de Transacción",
            "El usuario anota un ingreso o gasto con monto, categoría y fecha. "
            "Opcionalmente agrega contexto emocional ('me sentí culpable gastando eso')."),
        ("02", TEAL_LIGHT, "Dashboard Daily Status",
            "Al final del día, la app muestra un resumen: total gastado, categorías, hábitos positivos detectados "
            "(pagué la renta) y negativos (compra impulsiva que pudo evitarse)."),
        ("03", YELLOW, "Análisis por IA",
            "El asistente conversacional analiza el patrón de los últimos días y hace una observación: "
            "'Gastas 40% más los viernes. ¿Quieres que te avise los jueves?'"),
        ("04", ORANGE, "Gamificación Activa",
            "Completar una semana de registro seguido, ahorrar el 10% de ingresos, o pagar una deuda a tiempo "
            "genera XP, desbloquea logros y sube el ranking entre amigos."),
        ("05", GREEN, "Visualización en Calendario",
            "La vista mensual muestra días codificados por colores según el tipo de movimiento. "
            "El usuario puede identificar patrones visualmente sin necesidad de leer números."),
        ("06", TEAL_MID, "Comunidad y Tips",
            "En momentos clave (antes de un gasto grande, al recibir un ingreso), la app sugiere un micro-tip "
            "financiero contextual. La comunidad comparte logros y estrategias."),
    ]

    accent_map = {
        TEAL_MID: "#0D9488",
        TEAL_LIGHT: "#14B8A6",
        YELLOW: "#F59E0B",
        ORANGE: "#F97316",
        GREEN: "#16A34A",
    }

    for num, accent, title, desc in steps:
        hex_str = accent_map.get(accent, "#0D9488")
        step_data = [[
            Paragraph(f'<font color="{hex_str}" size="16"><b>{num}</b></font>', S["h1"]),
            [Paragraph(title, S["h3"]), Paragraph(desc, S["body_light"])]
        ]]
        st = Table(step_data, colWidths=[18*mm, 140*mm])
        st.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (0, 0), 0),
            ("RIGHTPADDING", (0, 0), (0, 0), 8),
            ("TOPPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ]))
        story.append(st)
        story.append(sp(8))

    story.append(PageBreak())

    # ══════════════════════════════════════════════════
    # SECCIÓN 5 — DIFERENCIACIÓN
    # ══════════════════════════════════════════════════
    story.append(SectionHeader(5, "Diferenciación",
                                "Por qué no es lo mismo de siempre"))
    story.append(sp(12))

    diff_data = [
        ["Aspecto", "Soluciones Tradicionales", "Mi Platita"],
        ["Ingreso", "Asume ingreso fijo mensual", "Diseñado para ingresos irregulares"],
        ["Conocimiento", "Requiere educación financiera previa", "Enseña mientras se usa (micro-tips)"],
        ["Interacción", "Formularios y tablas", "Conversación natural + IA"],
        ["Motivación", "Sin incentivos para mantener el hábito", "XP, logros, ranking social"],
        ["Emociones", "Solo datos numéricos", "Registra el contexto emocional del gasto"],
        ["Comunidad", "Solo el usuario vs sus números", "Red social de finanzas personales"],
        ["Visualización", "Gráficas estáticas", "Calendario dinámico con color-coding"],
    ]

    dt = Table(diff_data, colWidths=[35*mm, 60*mm, 65*mm])
    dt.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), TEAL_DARK),
        ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
        ("FONTNAME", (0, 0), (-1, 0), "PJS-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 9),
        ("ALIGN", (0, 0), (-1, 0), "CENTER"),
        ("FONTNAME", (0, 1), (-1, -1), "PJS"),
        ("FONTSIZE", (0, 1), (-1, -1), 8.5),
        ("TEXTCOLOR", (0, 1), (-1, -1), SLATE_DARK),
        ("FONTNAME", (0, 1), (0, -1), "PJS-Bold"),
        ("TEXTCOLOR", (0, 1), (0, -1), TEAL_MID),
        # Highlight FinTrack column
        ("BACKGROUND", (2, 1), (2, -1), colors.HexColor("#F0FDFA")),
        ("TEXTCOLOR", (2, 1), (2, -1), TEAL_DARK),
        ("FONTNAME", (2, 1), (2, -1), "PJS-SemiBold"),
        ("ROWBACKGROUNDS", (0, 1), (1, -1), [WHITE, SLATE_LIGHT]),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
    ]))
    story.append(dt)
    story.append(sp(12))

    # Highlight quote
    quote_data = [[
        Paragraph(
            "<b>Mi Platita</b> no es una app de contabilidad. Es un <b>compañero financiero</b> que entiende "
            "que el dinero es emocional, que los ingresos son impredecibles, y que la mejor "
            "educación financiera ocurre en el momento de la decisión, no en un curso.",
            S["quote"])
    ]]
    qt = Table(quote_data, colWidths=[155*mm])
    qt.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), TEAL_MID),
        ("TOPPADDING", (0, 0), (-1, -1), 16),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 16),
        ("LEFTPADDING", (0, 0), (-1, -1), 20),
        ("RIGHTPADDING", (0, 0), (-1, -1), 20),
        ("ROUNDEDCORNERS", [10]),
        ("LINEABOVE", (0, 0), (-1, 0), 3, SLATE_DARK),
    ]))
    story.append(qt)

    story.append(sp(10))
    story.append(PageBreak())

    # ══════════════════════════════════════════════════
    # SECCIÓN 6 — VIABILIDAD EN BOLIVIA
    # ══════════════════════════════════════════════════
    story.append(sp(8))
    story.append(SectionHeader(6, "Viabilidad",
                                "Por qué sí podría funcionar en Bolivia"))
    story.append(sp(12))

    story.append(Paragraph(
        "Bolivia presenta condiciones específicas que hacen de Mi Platita una solución especialmente relevante:",
        S["body"]))
    story.append(sp(8))

    viab_factors = [
        ("Alta penetración móvil",
            "Más del 90% de bolivianos accede a internet principalmente desde el celular. "
            "El diseño mobile-first de FinTrack está alineado con este comportamiento."),
        ("Economía informal predominante",
            "Gran parte de la población trabaja en el sector informal con ingresos variables. "
            "FinTrack está diseñado explícitamente para este escenario, sin asumir nómina fija."),
        ("Baja bancarización como oportunidad",
            "No requiere cuenta bancaria ni tarjeta de crédito para funcionar. "
            "Opera como herramienta de gestión independiente del sistema financiero formal."),
        ("Cultura de comunidad y grupos",
            "WhatsApp, grupos familiares y redes comunitarias son el tejido social boliviano. "
            "Las funciones sociales de FinTrack se alinean con esta cultura de compartir y apoyarse."),
            ("Mercado sin solución equivalente",
            "No existe en el mercado local una app que combine IA conversacional, gamificación "
            "y registro financiero con sensibilidad cultural latinoamericana."),
        ("Necesidad educativa real",
            "La educación financiera formal es escasa. Los micro-tips integrados en el flujo "
            "diario son más efectivos que cursos o talleres fuera del contexto de uso."),
    ]

    for i in range(0, len(viab_factors), 2):
        row = []
        for title, desc in viab_factors[i:i+2]:
            cell_data = [[Paragraph(title, S["h3"]), Paragraph(desc, S["body_light"])]]
            ct2 = Table([[Paragraph(title, S["h3"])], [Paragraph(desc, S["body_light"])]], colWidths=[70*mm], rowHeights=[50, 100])
            ct2.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), WHITE),
                ("TOPPADDING", (0, 0), (-1, -1), 10),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
                ("LEFTPADDING", (0, 0), (-1, -1), 12),
                ("RIGHTPADDING", (0, 0), (-1, -1), 12),
                ("LINEABOVE", (0, 0), (-1, 0), 3, TEAL_LIGHT),
                ("ROUNDEDCORNERS", [6]),
            ]))
            row.append(ct2)
        if len(row) == 1:
            row.append(Spacer(70*mm, 10))
        row_table = Table([row], colWidths=[80*mm, 80*mm])
        row_table.setStyle(TableStyle([
            ("LEFTPADDING", (0, 0), (-1, -1), 2),
            ("RIGHTPADDING", (0, 0), (-1, -1), 2),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ]))
        story.append(row_table)
        story.append(sp(6))

    story.append(sp(10))

    # Final closing statement
    closing_data = [[
        Paragraph(
            "Mi Platita no es una apuesta a futuro — es una respuesta a una necesidad "
            "<b>presente y masiva</b> en Bolivia y Latinoamérica. La tecnología existe, "
            "el problema existe, y el mercado está esperando una solución que hable su idioma.",
            S["body_white"],)
    ]]
    cl_t = Table(closing_data, colWidths=[155*mm])
    cl_t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), SLATE_DARK),
        ("TEXTCOLOR", (0, 0), (-1, -1), WHITE),
        ("FONTNAME", (0, 0), (-1, -1), "PJS"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("LEADING", (0, 0), (-1, -1), 16),
        ("TOPPADDING", (0, 0), (-1, -1), 16),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 16),
        ("LEFTPADDING", (0, 0), (-1, -1), 20),
        ("RIGHTPADDING", (0, 0), (-1, -1), 20),
        ("ROUNDEDCORNERS", [10]),
        ("LINEABOVE", (0, 0), (-1, 0), 4, TEAL_LIGHT),
    ]))
    story.append(cl_t)

# ══════════════════════════════════════════════════
# BONUS — Si tuviéramos una semana más
# ══════════════════════════════════════════════════
    story.append(SectionHeader("★", "Si tuviéramos una semana más",
                                "Lo que agregaríamos"))
    story.append(sp(12))

    story.append(Paragraph(
        "Con una semana adicional, el foco estaría en validar y profundizar — "
        "no en agregar más features, sino en asegurarnos de que los correctos estén bien definidos.",
        S["body"]))
    story.append(sp(10))

    bonus_items = [
    (
        YELLOW,
        "Investigación de Mercado",
        "Enfoque mercadotécnico",
        [
            "Diseñar y distribuir encuestas dirigidas a usuarios reales en Bolivia sobre su relación con el dinero.",
            "Preguntas clave: ¿Cuánto saben sobre sus propios gastos? ¿Usan alguna herramienta hoy? ¿Qué les frena?",
            "Con esos datos, ajustar los alcances del MVP — priorizar los features que resuelven el dolor más frecuente, no los más interesantes técnicamente.",
        ]
    ),
    (
        TEAL_MID,
        "Perfiles Financieros por Comportamiento",
        "Enfoque técnico / UX con IA",
        [
            "Desarrollar perfiles financieros dinámicos basados en el comportamiento real del usuario, no en datos demográficos.",
            "El asistente de IA identificaría patrones: ¿es un gastador impulsivo? ¿ahorra pero no invierte? ¿ingresos muy irregulares?",
            "Cada perfil desbloquea una experiencia personalizada: tono del asistente, tipo de tips, metas sugeridas y alertas.",
        ]
    ),
]

    for accent, title, subtitle, points in bonus_items:
        # Header row
        header_data = [[
            Paragraph(f'<font color="white"><b>{title}</b></font>', S["h3"]),
            Paragraph(f'<font color="white">{subtitle}</font>', S["small"]),
        ]]
        header_t = Table(header_data, colWidths=[95*mm, 60*mm])
        header_t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), accent),
            ("TOPPADDING", (0, 0), (-1, -1), 10),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
            ("LEFTPADDING", (0, 0), (-1, -1), 16),
            ("RIGHTPADDING", (0, 0), (-1, -1), 16),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ]))

        # Points — dentro del for
        points_content = [[header_t]]
        for p in points:
            points_content.append([Paragraph(f"→  {p}", S["body_light"])])

        card = Table(points_content, colWidths=[155*mm])
        card.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), accent),
            ("BACKGROUND", (0, 1), (-1, -1), WHITE),
            ("TOPPADDING", (0, 1), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 1), (-1, -1), 7),
            ("LEFTPADDING", (0, 1), (-1, -1), 16),
            ("RIGHTPADDING", (0, 1), (-1, -1), 16),
            ("TOPPADDING", (0, 0), (-1, 0), 0),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 0),
            ("LEFTPADDING", (0, 0), (-1, 0), 0),
            ("RIGHTPADDING", (0, 0), (-1, 0), 0),
            ("ROUNDEDCORNERS", [8]),
            ("LINEBELOW", (0, -1), (-1, -1), 3, accent),
        ]))
        story.append(card)
        story.append(sp(25))

    # ── Build ─────────────────────────────────────────
    doc.build(story, onFirstPage=cover_bg, onLaterPages=page_bg)
    print(f"PDF generado: {out}")
    return out


if __name__ == "__main__":
    build()
