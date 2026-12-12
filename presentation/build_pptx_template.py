from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

# Paths
ASSETS_DIR = Path(
    r"C:\Users\gitow\.gemini\antigravity\brain\1a29ef33-8547-4b36-9afc-5f47237ada18\scratch\iccc_assets"
)
OUT_PPTX = Path(
    r"c:\Users\gitow\Documents\mehaton\presentation\Railway_EMC_Fingerprint_szkielet.pptx"
)

# Palette matching ICCC_Adam_PL.pptx / AGH visual identity
AGH_RED = RGBColor(167, 25, 48)       # #A71930
AGH_BLACK = RGBColor(30, 30, 30)      # #1E1E1E
AGH_GREEN = RGBColor(0, 105, 60)      # #00693C
TEXT_DARK = RGBColor(30, 30, 30)      # #1E1E1E
TEXT_BODY = RGBColor(51, 65, 85)      # #334155
TEXT_MUTED = RGBColor(100, 116, 139)  # #64748B
TEXT_LIGHT = RGBColor(148, 163, 184)  # #94A3B8
BG_SOFT = RGBColor(248, 250, 252)     # #F8FAFC
BORDER_SOFT = RGBColor(203, 213, 225) # #CBD5E1
WHITE = RGBColor(255, 255, 255)

FONT_FAMILY = "Calibri"
SLIDE_W_IN = 13.333
SLIDE_H_IN = 7.5


def add_agh_top_stripe(slide):
    """Add crisp vector tri-color AGH top header stripe matching ICCC_Adam_PL.pptx."""
    stripe_h = Inches(0.104)
    segments = [
        (0.0, SLIDE_W_IN * 0.33, AGH_RED),
        (SLIDE_W_IN * 0.33, SLIDE_W_IN * 0.33, AGH_BLACK),
        (SLIDE_W_IN * 0.66, SLIDE_W_IN * 0.34, AGH_GREEN),
    ]
    for left_in, width_in, color in segments:
        rect = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE,
            Inches(left_in),
            Inches(0.0),
            Inches(width_in),
            stripe_h,
        )
        rect.fill.solid()
        rect.fill.fore_color.rgb = color
        rect.line.fill.background()


def add_footer(slide, slide_num=None, total_slides=8):
    """Add subtle bottom footer with slide number and AGH Mehaton tag."""
    if slide_num is not None:
        tb_left = slide.shapes.add_textbox(
            Inches(0.73), Inches(7.05), Inches(6.0), Inches(0.30)
        )
        tf_l = tb_left.text_frame
        tf_l.word_wrap = True
        p_l = tf_l.paragraphs[0]
        r_l = p_l.add_run()
        r_l.text = f"Railway EMC Fingerprint  •  Mehaton AGH (EC Engineering)  •  Slajd {slide_num} / {total_slides}"
        r_l.font.name = FONT_FAMILY
        r_l.font.size = Pt(10)
        r_l.font.color.rgb = TEXT_MUTED

    tb_right = slide.shapes.add_textbox(
        Inches(8.50), Inches(7.05), Inches(4.30), Inches(0.30)
    )
    tf_r = tb_right.text_frame
    tf_r.word_wrap = True
    p_r = tf_r.paragraphs[0]
    p_r.alignment = PP_ALIGN.RIGHT
    r_r = p_r.add_run()
    r_r.text = "AGH UNIVERSITY OF KRAKOW | MEHATON 2026"
    r_r.font.name = FONT_FAMILY
    r_r.font.size = Pt(9.5)
    r_r.font.color.rgb = TEXT_LIGHT


def add_title_slide(prs, blank_layout):
    slide = prs.slides.add_slide(blank_layout)
    add_agh_top_stripe(slide)

    # Main Title
    tb_title = slide.shapes.add_textbox(
        Inches(1.10), Inches(1.85), Inches(11.13), Inches(1.15)
    )
    tf = tb_title.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = "Railway EMC Fingerprint"
    r.font.name = FONT_FAMILY
    r.font.size = Pt(46)
    r.font.bold = True
    r.font.color.rgb = TEXT_DARK

    # Subtitle
    tb_sub = slide.shapes.add_textbox(
        Inches(1.25), Inches(2.85), Inches(10.83), Inches(0.95)
    )
    tf_sub = tb_sub.text_frame
    tf_sub.word_wrap = True
    p_sub = tf_sub.paragraphs[0]
    p_sub.alignment = PP_ALIGN.CENTER
    r_sub = p_sub.add_run()
    r_sub.text = "Ciągły pokładowy monitoring emisji elektromagnetycznej pojazdów szynowych"
    r_sub.font.name = FONT_FAMILY
    r_sub.font.size = Pt(22)
    r_sub.font.bold = True
    r_sub.font.color.rgb = AGH_RED

    # Thin crimson divider
    div = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(5.90), Inches(4.02), Inches(1.53), Inches(0.05)
    )
    div.fill.solid()
    div.fill.fore_color.rgb = AGH_RED
    div.line.fill.background()

    # Authors
    tb_auth = slide.shapes.add_textbox(
        Inches(2.00), Inches(4.35), Inches(9.33), Inches(0.45)
    )
    tf_a = tb_auth.text_frame
    tf_a.word_wrap = True
    p_a = tf_a.paragraphs[0]
    p_a.alignment = PP_ALIGN.CENTER
    r_a = p_a.add_run()
    r_a.text = "Adam Szulęcki, Adrian [Nazwisko], Dawid [Nazwisko]"
    r_a.font.name = FONT_FAMILY
    r_a.font.size = Pt(17)
    r_a.font.bold = True
    r_a.font.color.rgb = TEXT_DARK

    # Affiliation
    tb_aff = slide.shapes.add_textbox(
        Inches(1.50), Inches(4.82), Inches(10.33), Inches(0.45)
    )
    tf_af = tb_aff.text_frame
    tf_af.word_wrap = True
    p_af = tf_af.paragraphs[0]
    p_af.alignment = PP_ALIGN.CENTER
    r_af = p_af.add_run()
    r_af.text = (
        "AGH University of Krakow | Wydział Inżynierii Mechanicznej i Robotyki | "
        "Mehaton AGH • Zadanie EC Engineering"
    )
    r_af.font.name = FONT_FAMILY
    r_af.font.size = Pt(13.5)
    r_af.font.color.rgb = TEXT_MUTED

    # Logos (AGH crest + KN SENSOR kept from ICCC_Adam_PL.pptx, no ICCC branding)
    logo_left = ASSETS_DIR / "logo_left.png"
    logo_right = ASSETS_DIR / "logo_right.png"
    if logo_left.exists():
        slide.shapes.add_picture(
            str(logo_left), Inches(0.48), Inches(5.68), Inches(1.15), Inches(1.40)
        )
    if logo_right.exists():
        slide.shapes.add_picture(
            str(logo_right), Inches(10.30), Inches(5.80), Inches(2.45), Inches(1.07)
        )

    add_footer(slide, slide_num=None)


def add_content_skeleton_slide(prs, blank_layout, slide_num, title_text, bullets):
    slide = prs.slides.add_slide(blank_layout)
    add_agh_top_stripe(slide)

    # Vertical AGH crimson accent bar (same coordinates as ICCC_Adam_PL.pptx Slide 2)
    bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.73), Inches(0.52), Inches(0.08), Inches(0.53)
    )
    bar.fill.solid()
    bar.fill.fore_color.rgb = AGH_RED
    bar.line.fill.background()

    # Slide Title
    tb_title = slide.shapes.add_textbox(
        Inches(0.94), Inches(0.48), Inches(11.80), Inches(0.62)
    )
    tf_t = tb_title.text_frame
    tf_t.word_wrap = True
    p_t = tf_t.paragraphs[0]
    r_t = p_t.add_run()
    r_t.text = title_text
    r_t.font.name = FONT_FAMILY
    r_t.font.size = Pt(28)
    r_t.font.bold = True
    r_t.font.color.rgb = TEXT_DARK

    # Placeholder content card for middle skeleton
    card = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(0.73),
        Inches(1.35),
        Inches(11.87),
        Inches(5.45),
    )
    card.adjustments[0] = 0.02
    card.fill.solid()
    card.fill.fore_color.rgb = BG_SOFT
    card.line.color.rgb = BORDER_SOFT
    card.line.width = Pt(1.5)
    card.line.dash_style = MSO_LINE_DASH_STYLE.DASH

    tf_c = card.text_frame
    tf_c.word_wrap = True
    tf_c.vertical_anchor = MSO_ANCHOR.TOP
    tf_c.margin_left = Inches(0.40)
    tf_c.margin_right = Inches(0.40)
    tf_c.margin_top = Inches(0.32)
    tf_c.margin_bottom = Inches(0.25)

    p_hdr = tf_c.paragraphs[0]
    p_hdr.space_after = Pt(14)
    r_hdr = p_hdr.add_run()
    r_hdr.text = "[Szkielet roboczy — do wypełnienia treścią i grafikami zespołu]"
    r_hdr.font.name = FONT_FAMILY
    r_hdr.font.size = Pt(14)
    r_hdr.font.bold = True
    r_hdr.font.color.rgb = AGH_RED

    for idx, (lead, detail) in enumerate(bullets):
        p = tf_c.add_paragraph()
        p.space_after = Pt(12)
        p.line_spacing = 1.25
        r_lead = p.add_run()
        r_lead.text = f"•  {lead}: "
        r_lead.font.name = FONT_FAMILY
        r_lead.font.size = Pt(16.5)
        r_lead.font.bold = True
        r_lead.font.color.rgb = TEXT_DARK

        r_det = p.add_run()
        r_det.text = detail
        r_det.font.name = FONT_FAMILY
        r_det.font.size = Pt(16)
        r_det.font.color.rgb = TEXT_BODY

    add_footer(slide, slide_num=slide_num, total_slides=8)


def add_closing_slide(prs, blank_layout):
    slide = prs.slides.add_slide(blank_layout)
    add_agh_top_stripe(slide)

    # Main thank-you heading (styled like ICCC_Adam_PL.pptx Slide 11)
    tb_thanks = slide.shapes.add_textbox(
        Inches(1.50), Inches(1.85), Inches(10.33), Inches(0.95)
    )
    tf = tb_thanks.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = "Dziękujemy za uwagę!"
    r.font.name = FONT_FAMILY
    r.font.size = Pt(44)
    r.font.bold = True
    r.font.color.rgb = AGH_RED

    # Subtitle
    tb_q = slide.shapes.add_textbox(
        Inches(2.50), Inches(2.85), Inches(8.33), Inches(0.55)
    )
    tf_q = tb_q.text_frame
    tf_q.word_wrap = True
    p_q = tf_q.paragraphs[0]
    p_q.alignment = PP_ALIGN.CENTER
    r_q = p_q.add_run()
    r_q.text = "Pytania i dyskusja"
    r_q.font.name = FONT_FAMILY
    r_q.font.size = Pt(20)
    r_q.font.color.rgb = TEXT_MUTED

    # Sources & inference boundary card
    src_card = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(0.73),
        Inches(4.35),
        Inches(11.87),
        Inches(2.45),
    )
    src_card.adjustments[0] = 0.02
    src_card.fill.solid()
    src_card.fill.fore_color.rgb = BG_SOFT
    src_card.line.color.rgb = BORDER_SOFT
    src_card.line.width = Pt(1.0)

    # Left crimson accent inside sources box
    src_bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.73), Inches(4.35), Inches(0.08), Inches(2.45)
    )
    src_bar.fill.solid()
    src_bar.fill.fore_color.rgb = AGH_RED
    src_bar.line.fill.background()

    tf_s = src_card.text_frame
    tf_s.word_wrap = True
    tf_s.margin_left = Inches(0.30)
    tf_s.margin_right = Inches(0.28)
    tf_s.margin_top = Inches(0.18)
    tf_s.margin_bottom = Inches(0.15)

    p_sh = tf_s.paragraphs[0]
    p_sh.space_after = Pt(6)
    r_sh = p_sh.add_run()
    r_sh.text = "Źródła referencyjne, kontekst normatywny i granice wnioskowania"
    r_sh.font.name = FONT_FAMILY
    r_sh.font.size = Pt(12.5)
    r_sh.font.bold = True
    r_sh.font.color.rgb = TEXT_DARK

    sources_lines = [
        ("[R1] ", "A. Mariscotti (2021), Critical Review of EMC Standards for the Measurement of Radiated Electromagnetic Emissions from Transit Line and Rolling Stock, Energies 14(3), 759 (doi:10.3390/en14030759)."),
        ("[R2] ", "Ž. Lingė, R. Pomarnacki (2026), Antenna and Spectrum Sensing Techniques for Fault Detection in Electrical and Electronic Equipment: A Structured Review, Electronics 15(15), 3358 (doi:10.3390/electronics15153358)."),
        ("Rodziny norm (kontekst rozpoznania): ", "EN 50121 / IEC 62236 (cz. 2, 3-1, 3-2) • EN 50238 • CISPR 16 / EN 55016 • EN 50155 / IEC 61373."),
        ("Granice wnioskowania: ", "Dane syntetyczne służą wyłącznie ilustracji zasady działania. Brak wykrytej anomalii nie dowodzi zgodności z normami EMC; system nie zastępuje wymaganych badań homologacyjnych."),
    ]
    for bold_prefix, body in sources_lines:
        p_line = tf_s.add_paragraph()
        p_line.space_after = Pt(4)
        p_line.line_spacing = 1.15
        rb = p_line.add_run()
        rb.text = bold_prefix
        rb.font.name = FONT_FAMILY
        rb.font.size = Pt(10)
        rb.font.bold = True
        rb.font.color.rgb = AGH_RED if "Granice" in bold_prefix else TEXT_DARK
        rt = p_line.add_run()
        rt.text = body
        rt.font.name = FONT_FAMILY
        rt.font.size = Pt(10)
        rt.font.color.rgb = TEXT_BODY

    add_footer(slide, slide_num=8, total_slides=8)


def main():
    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W_IN)
    prs.slide_height = Inches(SLIDE_H_IN)
    blank_layout = prs.slide_layouts[6]  # Blank layout in default python-pptx

    # Slide 1: Title
    add_title_slide(prs, blank_layout)

    # Slides 2-7: Signed & structured skeleton
    middle_slides = [
        (
            2,
            "1. Rozpoznanie problemu, fizyka EMC i poziomy L1–L3",
            [
                ("Łańcuch fizyczny EMC", "Źródło zakłóceń (falowniki IGBT/SiC, HVAC, silniki, pantograf) → drogi sprzężenia (przewody CM/DM, bonding, pole bliskie) → czujniki → decyzja."),
                ("Mechanizmy degradacji", "Starzenie kondensatorów/dławików filtra, korozja ekranów i połączeń wyrównawczych, zmiany PWM/SW vs normalna zmiana obciążenia."),
                ("Granice fizyczne i poziomy docelowe", "Emisje przewodzone vs promieniowane; pole bliskie ≠ pole dalekie; zakres L1 (monitoring), L2 (diagnostyka), L3 (predykcja)."),
            ],
        ),
        (
            3,
            "2. Porównanie technologii (T01–T06) i wybór koncepcji",
            [
                ("Katalog metod (min. 3 metody)", "T01 lokalne pola E/H • T02 prądy zakłóceniowe HFCT • T03 pokładowy RF/SDR • T04 soft sensors / TCMS • T05 model fizyczny."),
                ("Kryteria porównania", "Mierzone wielkości, obserwowalność (promieniowana/przewodzona), wymagania sprzętowe, ograniczenia, koszty, montaż i skalowanie."),
                ("Uzasadnienie wyboru (T06 Fuzja)", "Komplementarne połączenie split-core HFCT + lokalnej sondy H + kontekstu TCMS (RO) — bezinwazyjne i modułowe dla różnych pojazdów."),
            ],
        ),
        (
            4,
            "3. Architektura systemu i budowa pasywnej sondy H",
            [
                ("Architektura pokładowa na EZT", "Rozmieszczenie węzłów przy przekształtniku i HVAC, pasma, filtracja antyaliasingowa, izolacja i redukcja budżetu danych (57,6 GB/h → wektory cech)."),
                ("Pasywna sonda pola bliskiego H (CAD)", "Wstawić rendery: presentation/img_h_probe_yz_section_yz_iso.png oraz img_h_probe_exploded_iso.png (71,94 g, PEEK, szczelina 1,0 mm, trzpień Ø32 H7 D-flat 28,5 mm, TNC)."),
                ("Integracja z pojazdem i EN 50155", "Pasywny odczyt TCMS (zero zakłócania pojazdu), montaż pod pudłem (IP67, −40..+70 °C) i powtarzalność geometrii poka-yoke."),
            ],
        ),
        (
            5,
            "4. Algorytm L1, dane syntetyczne i analiza wykonalności",
            [
                ("Algorytm monitoringu L1", "Warunkowa baza referencyjna indeksowana stanem TCMS, detekcja skoków (Mahalanobis) i powolnej degradacji (EWMA/CUSUM vs zamrożona wersjonowana baza)."),
                ("Wykresy syntetyczne (6 scenariuszy)", "Wstawić wykresy Dawida z sim/ — obowiązkowo oznaczyć jako DANE SYNTETYCZNE (nie dowód skuteczności w eksploatacji)."),
                ("Analiza S01–S10 i wykonalność L2/L3", "Przypadki niewykrywalne/nierozróżnialne (kontrprzykład y = a·s, z = b·s; emisje poza pasmem/strefą) oraz ocena przejścia do L2 i L3."),
            ],
        ),
        (
            6,
            "5. Kalibracja, 4-etapowa walidacja, ryzyko i granice",
            [
                ("Ścieżka dowodowa (4 etapy)", "1) Model i analiza wrażliwości → 2) Laboratorium (kontrolowana degradacja + ref.) → 3) Pojazd + EN 50121/CISPR 16 → 4) Flota."),
                ("Miary skuteczności", "Czułość, odsetek niewykrytych anomalii (FN), fałszywe alarmy (FA/h), czas detekcji, pokrycie stanów TCMS, odsetek wyników niejednoznacznych."),
                ("Ryzyka i granice wnioskowania", "Brak anomalii ≠ zgodność z EN 50121; niepewność korelacji pole bliskie–dalekie; awarie czujników (dryft, nasycenie, odłączenie)."),
            ],
        ),
        (
            7,
            "6. Informacja dla utrzymania, ekonomia i plan pilotażu",
            [
                ("Komunikat utrzymaniowy (4 stany)", "Brak anomalii / Podejrzenie anomalii / Wynik niejednoznaczny / Awaria monitoringu (alarm nie wycofuje pojazdu z ruchu; akcja na przeglądzie P1/P2)."),
                ("Model ekonomiczny (bez zmyślonego ROI)", "Struktura CAPEX (sprzęt + montaż + walidacja typu) i roczna korzyść netto + 3-wariantowa analiza wrażliwości dla floty."),
                ("Ścieżka do pilotażu", "Harmonogram wdrożenia od prototypu na jednym pojeździe referencyjnym EZT do testów flotowych."),
            ],
        ),
    ]

    for num, title_text, bullets in middle_slides:
        add_content_skeleton_slide(prs, blank_layout, num, title_text, bullets)

    # Slide 8: Closing + Sources
    add_closing_slide(prs, blank_layout)

    OUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PPTX))
    print(f"Saved: {OUT_PPTX} ({OUT_PPTX.stat().st_size} bytes, {len(prs.slides)} slides)")


if __name__ == "__main__":
    main()
