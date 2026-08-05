from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch, mm, pt
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib import colors
from reportlab.platypus import (
    BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer,
    Table, TableStyle, Image as RLImage, KeepTogether, HRFlowable,
    NextPageTemplate, PageBreak, Flowable
)
from reportlab.pdfgen import canvas
from reportlab.graphics.shapes import Drawing, Rect, String, Line, Polygon, Circle
from reportlab.graphics import renderPDF
from reportlab.lib.colors import HexColor, black, white, grey
import copy

# ── Page geometry (IEEE two-column) ─────────────────────────────────────────
PW, PH = letter          # 8.5 x 11 in
LM = RM = 0.625 * inch
TM = 0.75 * inch
BM = 0.75 * inch
COL_GAP = 0.25 * inch
COL_W = (PW - LM - RM - COL_GAP) / 2   # ~3.5 in

# ── Colors ───────────────────────────────────────────────────────────────────
IEEE_BLUE   = HexColor('#003087')
LIGHT_GRAY  = HexColor('#F2F2F2')
MID_GRAY    = HexColor('#CCCCCC')
DARK_GRAY   = HexColor('#555555')
ORANGE      = HexColor('#E07B00')
GREEN_D     = HexColor('#1A6B2E')
PURPLE      = HexColor('#4B0082')
TEAL        = HexColor('#006B6B')
BOX_BLUE    = HexColor('#D0E4FF')
BOX_GREEN   = HexColor('#D0F0D8')
BOX_ORANGE  = HexColor('#FFE8C0')
BOX_PURPLE  = HexColor('#E8D0FF')
BOX_GRAY    = HexColor('#E8E8E8')

# ── Styles ───────────────────────────────────────────────────────────────────
def make_styles():
    s = {}
    base = ParagraphStyle('base', fontName='Times-Roman', fontSize=8.5,
                          leading=11, spaceAfter=3, spaceBefore=0,
                          alignment=TA_JUSTIFY)

    s['body']    = base
    s['bodyind'] = ParagraphStyle('bodyind', parent=base, firstLineIndent=14)

    s['sec'] = ParagraphStyle('sec', fontName='Times-Bold', fontSize=9,
                              leading=12, spaceBefore=7, spaceAfter=3,
                              alignment=TA_CENTER, textColor=black,
                              borderPadding=(2,0,2,0))

    s['sub'] = ParagraphStyle('sub', fontName='Times-Italic', fontSize=8.5,
                              leading=11, spaceBefore=5, spaceAfter=2,
                              alignment=TA_LEFT)

    s['caption'] = ParagraphStyle('caption', fontName='Times-Roman', fontSize=7.5,
                                  leading=10, spaceBefore=4, spaceAfter=6,
                                  alignment=TA_CENTER, textColor=DARK_GRAY)

    s['ref'] = ParagraphStyle('ref', fontName='Times-Roman', fontSize=7.5,
                              leading=10, spaceBefore=1, spaceAfter=1,
                              leftIndent=14, firstLineIndent=-14,
                              alignment=TA_JUSTIFY)

    s['bullet'] = ParagraphStyle('bullet', fontName='Times-Roman', fontSize=8,
                                 leading=10.5, spaceBefore=1, spaceAfter=1,
                                 leftIndent=12, firstLineIndent=-8)

    s['kw'] = ParagraphStyle('kw', fontName='Times-Roman', fontSize=8,
                             leading=10, spaceBefore=2, spaceAfter=4,
                             alignment=TA_JUSTIFY)

    s['abstract_label'] = ParagraphStyle('abslabel', fontName='Times-Bold',
                                         fontSize=9, leading=11, spaceBefore=4,
                                         spaceAfter=2, alignment=TA_CENTER)
    s['abstract'] = ParagraphStyle('abs', fontName='Times-Roman', fontSize=8,
                                   leading=10.5, spaceBefore=0, spaceAfter=3,
                                   leftIndent=14, rightIndent=14,
                                   alignment=TA_JUSTIFY)
    s['tbl_hdr'] = ParagraphStyle('tblhdr', fontName='Times-Bold', fontSize=7.5,
                                  leading=9, alignment=TA_CENTER)
    s['tbl_cell'] = ParagraphStyle('tblcell', fontName='Times-Roman', fontSize=7,
                                   leading=8.5, alignment=TA_LEFT)
    s['tbl_cellc'] = ParagraphStyle('tblcellc', fontName='Times-Roman', fontSize=7,
                                    leading=8.5, alignment=TA_CENTER)
    return s

ST = make_styles()

# ── Helper: section heading ──────────────────────────────────────────────────
def sec_heading(txt):
    return [
        Spacer(1, 4),
        Paragraph(txt.upper(), ST['sec']),
        HRFlowable(width='100%', thickness=0.5, color=MID_GRAY, spaceAfter=3),
    ]

def sub_heading(letter, txt):
    return Paragraph(f'<i>{letter}. {txt}</i>', ST['sub'])

def body(txt):
    return Paragraph(txt, ST['body'])

def bodyind(txt):
    return Paragraph(txt, ST['bodyind'])

def bullet(txt):
    return Paragraph(f'&#8226; {txt}', ST['bullet'])

def sp(h=4):
    return Spacer(1, h)

# ── UML Architecture Diagram ─────────────────────────────────────────────────
class UMLDiagram(Flowable):
    def __init__(self, w, h):
        Flowable.__init__(self)
        self.width = w
        self.height = h

    def draw(self):
        c = self.canv
        W, H = self.width, self.height

        def box(x, y, bw, bh, label, sublabel='', fill=BOX_BLUE, outline=IEEE_BLUE, bold=False):
            c.setFillColor(fill)
            c.setStrokeColor(outline)
            c.setLineWidth(0.8)
            c.roundRect(x, y, bw, bh, 4, fill=1, stroke=1)
            c.setFillColor(black)
            fn = 'Times-Bold' if bold else 'Times-Roman'
            c.setFont(fn, 6.5)
            if sublabel:
                c.drawCentredString(x + bw/2, y + bh/2 + 2, label)
                c.setFont('Times-Roman', 5.5)
                c.setFillColor(DARK_GRAY)
                c.drawCentredString(x + bw/2, y + bh/2 - 6, sublabel)
                c.setFillColor(black)
            else:
                c.drawCentredString(x + bw/2, y + bh/2 - 3, label)

        def dashed_rect(x, y, bw, bh, label, label_color=DARK_GRAY):
            c.setStrokeColor(label_color)
            c.setLineWidth(0.6)
            c.setDash(3, 3)
            c.roundRect(x, y, bw, bh, 6, fill=0, stroke=1)
            c.setDash()
            c.setFont('Times-Bold', 6)
            c.setFillColor(label_color)
            c.drawString(x + 4, y + bh - 8, label)
            c.setFillColor(black)

        def arrow(x1, y1, x2, y2, label='', dashed=False):
            c.setStrokeColor(HexColor('#444444'))
            c.setLineWidth(0.8)
            if dashed:
                c.setDash(3, 3)
            c.line(x1, y1, x2, y2)
            c.setDash()
            # arrowhead
            import math
            ang = math.atan2(y2 - y1, x2 - x1)
            alen = 5
            c.setFillColor(HexColor('#444444'))
            p = c.beginPath()
            p.moveTo(x2, y2)
            p.lineTo(x2 - alen * math.cos(ang - 0.35),
                     y2 - alen * math.sin(ang - 0.35))
            p.lineTo(x2 - alen * math.cos(ang + 0.35),
                     y2 - alen * math.sin(ang + 0.35))
            p.close()
            c.drawPath(p, fill=1, stroke=0)
            if label:
                mx, my = (x1 + x2) / 2, (y1 + y2) / 2
                c.setFont('Times-Italic', 5)
                c.setFillColor(DARK_GRAY)
                c.drawCentredString(mx, my + 2, label)
                c.setFillColor(black)

        # Layout constants
        bw = 75;  bh = 22
        lbw = 70; lbh = 20
        cx = W / 2
        top = H - 10

        # ── CLIENT LAYER ──────────────────────────────────────────────
        cl_y = top - bh - 2
        box(cx - bw/2, cl_y, bw, bh,
            'Web Browser', 'HTML5 / CSS3 / JavaScript',
            fill=BOX_BLUE, outline=IEEE_BLUE, bold=True)
        dashed_rect(cx - bw/2 - 6, cl_y - 3, bw + 12, bh + 10,
                    'Client Layer', IEEE_BLUE)

        # ── FLASK LAYER ───────────────────────────────────────────────
        fl_y = cl_y - 38
        box(cx - bw/2, fl_y, bw, bh,
            'Flask App', 'app.py  |  REST API Endpoints',
            fill=BOX_GRAY, outline=DARK_GRAY, bold=True)

        arrow(cx, cl_y, cx, fl_y + bh, 'HTTP POST / GET')

        # ── Two branches ─────────────────────────────────────────────
        # Text-to-Sign (left)
        lx = 6
        branch_y = fl_y - 28

        box(lx, branch_y, lbw, lbh, 'NLP Pipeline', 'NLTK',
            fill=BOX_ORANGE, outline=ORANGE)
        box(lx, branch_y - 28, lbw, lbh, 'Sign Mapper', 'Word → Animation',
            fill=BOX_ORANGE, outline=ORANGE)
        box(lx, branch_y - 56, lbw, lbh, 'Animation Renderer', 'MP4 Playback',
            fill=BOX_ORANGE, outline=ORANGE)

        # Sign-to-Text (right)
        rx = W - lbw - 6
        box(rx, branch_y, lbw, lbh, 'MediaPipe', 'Hand Detector',
            fill=BOX_GREEN, outline=GREEN_D)
        box(rx, branch_y - 28, lbw, lbh, 'Preprocessor', 'OpenCV / Binarise',
            fill=BOX_GREEN, outline=GREEN_D)
        box(rx, branch_y - 56, lbw, lbh, 'CNN Ensemble', 'TensorFlow / Keras',
            fill=BOX_GREEN, outline=GREEN_D)

        # Flask -> branch arrows
        mid_fl = fl_y
        lbranch_x = lx + lbw / 2
        rbranch_x = rx + lbw / 2

        c.setStrokeColor(HexColor('#444444'))
        c.setLineWidth(0.7)
        # left
        c.line(cx, fl_y, cx, fl_y - 10)
        c.line(cx, fl_y - 10, lbranch_x, fl_y - 10)
        arrow(lbranch_x, fl_y - 10, lbranch_x, branch_y + lbh, 'text input')
        # right
        c.line(cx, fl_y, cx, fl_y - 10)
        c.line(cx, fl_y - 10, rbranch_x, fl_y - 10)
        arrow(rbranch_x, fl_y - 10, rbranch_x, branch_y + lbh, 'base64 frame')

        # Internal branch arrows
        arrow(lbranch_x, branch_y, lbranch_x, branch_y - 28 + lbh)
        arrow(lbranch_x, branch_y - 28, lbranch_x, branch_y - 56 + lbh)
        arrow(rbranch_x, branch_y, rbranch_x, branch_y - 28 + lbh)
        arrow(rbranch_x, branch_y - 28, rbranch_x, branch_y - 56 + lbh)

        # ── DATA LAYER ────────────────────────────────────────────────
        data_y = branch_y - 56 - 28
        box(lx, data_y, lbw, lbh, 'MP4 Database', '300+ ISL clips',
            fill=BOX_PURPLE, outline=PURPLE)
        box(rx, data_y, lbw, lbh, 'CNN Model Weights', '.h5 HDF5 file',
            fill=BOX_PURPLE, outline=PURPLE)

        arrow(lbranch_x, branch_y - 56, lbranch_x, data_y + lbh)
        arrow(rbranch_x, branch_y - 56, rbranch_x, data_y + lbh)

        # group boxes
        app_top = fl_y + bh + 4
        app_bot = data_y - 4
        dashed_rect(2, app_bot, W - 4, app_top - app_bot,
                    'Application Layer (Flask)', DARK_GRAY)
        dashed_rect(2, data_y - 6, W - 4, lbh + 10,
                    'Data Layer', PURPLE)

        # Return dashed arrows
        arrow(lx, branch_y - 56 + lbh/2,
              cx - bw/2 - 2, cl_y + bh/2,
              'MP4 sequence', dashed=True)
        arrow(rx + lbw, branch_y - 56 + lbh/2,
              cx + bw/2 + 2, cl_y + bh/2,
              'letter + confidence', dashed=True)

# ── CNN Flow Diagram ──────────────────────────────────────────────────────────
class CNNFlow(Flowable):
    def __init__(self, w, h):
        Flowable.__init__(self)
        self.width = w
        self.height = h

    def draw(self):
        c = self.canv
        W, H = self.width, self.height

        bw, bh = 56, 20
        gap = 6
        total = 5 * bw + 4 * gap
        startx = (W - total) / 2
        row1_y = H - 30

        colors_list = [BOX_BLUE, BOX_GRAY, BOX_GRAY, BOX_ORANGE, BOX_GREEN]
        outlines    = [IEEE_BLUE, DARK_GRAY, DARK_GRAY, ORANGE, GREEN_D]
        labels = ['Webcam\nFrame', 'ROI\nExtract', 'Grayscale+\nBinarise',
                  'Resize\n128×128', 'Primary\nCNN (27)']

        boxes_x = []
        for i, (lbl, fc, oc) in enumerate(zip(labels, colors_list, outlines)):
            x = startx + i * (bw + gap)
            boxes_x.append(x)
            c.setFillColor(fc)
            c.setStrokeColor(oc)
            c.setLineWidth(0.8)
            c.roundRect(x, row1_y, bw, bh, 3, fill=1, stroke=1)
            c.setFillColor(black)
            c.setFont('Times-Roman', 6)
            parts = lbl.split('\n')
            if len(parts) == 2:
                c.drawCentredString(x + bw/2, row1_y + bh/2 + 2, parts[0])
                c.drawCentredString(x + bw/2, row1_y + bh/2 - 6, parts[1])
            else:
                c.drawCentredString(x + bw/2, row1_y + bh/2 - 3, lbl)

        import math
        def arr(x1, y1, x2, y2):
            c.setStrokeColor(HexColor('#444444'))
            c.setLineWidth(0.7)
            c.line(x1, y1, x2, y2)
            ang = math.atan2(y2 - y1, x2 - x1)
            alen = 4
            c.setFillColor(HexColor('#444444'))
            p = c.beginPath()
            p.moveTo(x2, y2)
            p.lineTo(x2 - alen*math.cos(ang-0.4), y2 - alen*math.sin(ang-0.4))
            p.lineTo(x2 - alen*math.cos(ang+0.4), y2 - alen*math.sin(ang+0.4))
            p.close()
            c.drawPath(p, fill=1, stroke=0)

        for i in range(4):
            arr(boxes_x[i] + bw, row1_y + bh/2,
                boxes_x[i+1],    row1_y + bh/2)

        # Row 2: Ensemble + Output + Display
        row2_y = row1_y - 38
        r2_labels = ['Ensemble\nSub-CNN', 'Letter +\nConfidence', 'Browser\nDisplay']
        r2_colors = [BOX_GREEN, BOX_PURPLE, BOX_BLUE]
        r2_outlines= [GREEN_D, PURPLE, IEEE_BLUE]
        r2_xs = [boxes_x[4], boxes_x[4] - (bw+gap), boxes_x[4] - 2*(bw+gap)]

        for lbl, fc, oc, x in zip(r2_labels, r2_colors, r2_outlines, r2_xs):
            c.setFillColor(fc)
            c.setStrokeColor(oc)
            c.setLineWidth(0.8)
            c.roundRect(x, row2_y, bw, bh, 3, fill=1, stroke=1)
            c.setFillColor(black)
            c.setFont('Times-Roman', 6)
            parts = lbl.split('\n')
            c.drawCentredString(x + bw/2, row2_y + bh/2 + 2, parts[0])
            c.drawCentredString(x + bw/2, row2_y + bh/2 - 6, parts[1])

        # CNN -> Ensemble (down)
        cnn_cx = boxes_x[4] + bw/2
        arr(cnn_cx, row1_y, cnn_cx, row2_y + bh)

        # Ensemble -> Output -> Display (left)
        arr(r2_xs[0], row2_y + bh/2, r2_xs[1] + bw, row2_y + bh/2)
        arr(r2_xs[1], row2_y + bh/2, r2_xs[2] + bw, row2_y + bh/2)

        # Labels
        c.setFont('Times-Italic', 5.5)
        c.setFillColor(DARK_GRAY)
        c.drawCentredString(cnn_cx + 18, (row1_y + row2_y + bh)/2 + 2, 'ambiguous?')

        # Bypass dashed arrow CNN -> Output (direct)
        c.setStrokeColor(HexColor('#888888'))
        c.setLineWidth(0.6)
        c.setDash(3,3)
        bypass_x = boxes_x[4] + bw + 4
        c.line(boxes_x[4] + bw, row1_y + bh/2,
               bypass_x, row1_y + bh/2)
        c.line(bypass_x, row1_y + bh/2,
               bypass_x, row2_y + bh/2)
        c.line(bypass_x, row2_y + bh/2,
               r2_xs[1] + bw, row2_y + bh/2)
        c.setDash()
        c.setFillColor(DARK_GRAY)
        c.setFont('Times-Italic', 5.5)
        c.drawString(bypass_x + 2, row2_y + bh/2 + 3, 'clear')


# ── Page header/footer callbacks ─────────────────────────────────────────────
def header_footer(canv, doc):
    canv.saveState()
    # Top rule
    canv.setStrokeColor(IEEE_BLUE)
    canv.setLineWidth(1.2)
    canv.line(LM, PH - TM + 6, PW - RM, PH - TM + 6)
    # Conference header
    canv.setFont('Times-Italic', 6.5)
    canv.setFillColor(DARK_GRAY)
    conf = "2025 Int. Conf. on Advances in Computing, Communication and Applied Informatics (ACCAI)"
    canv.drawCentredString(PW/2, PH - TM + 14, conf)
    # Bottom rule + page number
    canv.setStrokeColor(MID_GRAY)
    canv.setLineWidth(0.5)
    canv.line(LM, BM - 6, PW - RM, BM - 6)
    canv.setFont('Times-Roman', 7)
    canv.setFillColor(DARK_GRAY)
    canv.drawCentredString(PW/2, BM - 16,
        f"978-1-XXXX-XXXX-X/25/$31.00  ©2025 IEEE        {doc.page}")
    canv.restoreState()

# ── Title page header (no conference line) ───────────────────────────────────
def first_page(canv, doc):
    header_footer(canv, doc)

# ── Document builder ─────────────────────────────────────────────────────────
def build():
    out = '/mnt/user-data/outputs/Sign_Connect_IEEE_Paper.pdf'

    doc = BaseDocTemplate(
        out, pagesize=letter,
        leftMargin=LM, rightMargin=RM,
        topMargin=TM, bottomMargin=BM,
    )

    # Two-column frame layout
    f_left  = Frame(LM,         BM, COL_W, PH - TM - BM, id='left')
    f_right = Frame(LM + COL_W + COL_GAP, BM, COL_W, PH - TM - BM, id='right')
    two_col = PageTemplate(id='twocol', frames=[f_left, f_right],
                           onPage=header_footer)

    # Single-column frame (for title block)
    f_full  = Frame(LM, BM, PW - LM - RM, PH - TM - BM, id='full')
    one_col = PageTemplate(id='onecol', frames=[f_full], onPage=first_page)

    doc.addPageTemplates([one_col, two_col])

    story = []

    # ── TITLE BLOCK (single column) ──────────────────────────────────
    story.append(NextPageTemplate('onecol'))

    title_style = ParagraphStyle('title', fontName='Times-Bold', fontSize=16,
                                 leading=20, alignment=TA_CENTER,
                                 textColor=IEEE_BLUE, spaceAfter=6)
    story.append(Paragraph(
        "Sign Connect: A Bidirectional Indian Sign Language<br/>"
        "Communication System Using NLP and Deep Learning",
        title_style))

    auth_style = ParagraphStyle('auth', fontName='Times-Roman', fontSize=9,
                                leading=13, alignment=TA_CENTER, spaceAfter=2)
    story.append(Paragraph(
        "<b>Kilambi Pavanadithya, Malliboyini Venkat Kalyan, "
        "Yatakalla Sarika, Gondra Jahnavi</b>", auth_style))

    aff_style = ParagraphStyle('aff', fontName='Times-Italic', fontSize=8,
                               leading=11, alignment=TA_CENTER, spaceAfter=2)
    story.append(Paragraph(
        "Department of CSE (Data Science), AVN Institute of Engineering &amp; Technology,<br/>"
        "Ibrahimpatnam, Rangareddy, Telangana, India<br/>"
        "{pavanadithyak3, kalyanmvk69, sarikayatakalla888, jahnavigondra29}@gmail.com",
        aff_style))

    story.append(HRFlowable(width='100%', thickness=0.8, color=IEEE_BLUE,
                             spaceBefore=4, spaceAfter=4))

    # Abstract box
    abs_label = ParagraphStyle('al', fontName='Times-Bold', fontSize=8.5,
                               alignment=TA_CENTER, spaceAfter=2)
    abs_body  = ParagraphStyle('ab', fontName='Times-Roman', fontSize=8,
                               leading=10.5, alignment=TA_JUSTIFY,
                               leftIndent=18, rightIndent=18, spaceAfter=3)
    story.append(Paragraph("<i>Abstract</i>", abs_label))
    story.append(Paragraph(
        "The lack of effective communication tools between hearing-impaired individuals and those "
        "who do not use sign language creates major barriers to social inclusion. This paper presents "
        "<i>Sign Connect</i>, a unified bidirectional web-based assistive system that bridges the gap "
        "between natural language and Indian Sign Language (ISL). Sign Connect integrates two complementary "
        "modules: (1) a <i>Text-to-Sign</i> module that converts audio and text input into ISL animations "
        "in real time using advanced Natural Language Processing (NLP) techniques including tokenization, "
        "lemmatization, part-of-speech tagging, tense detection, and stopword removal; and (2) a "
        "<i>Sign-to-Text</i> module that employs a Convolutional Neural Network (CNN) with MediaPipe-based "
        "hand landmark detection to recognise ISL hand gestures from live webcam input and convert them "
        "to text. The system is built on the Flask web framework and is deployable locally or on cloud "
        "infrastructure. An animation database of over 300 MP4 sign clips supports the text-to-sign "
        "direction, while a four-layer CNN ensemble with specialised sub-classifiers handles the "
        "sign-to-text direction. With an average processing latency under two seconds, word mapping "
        "accuracy exceeding 85%, and sign recognition accuracy above 91%, Sign Connect demonstrates "
        "practical feasibility as an inclusive, hardware-free, real-time ISL communication platform.",
        abs_body))

    kw_style = ParagraphStyle('kw', fontName='Times-Roman', fontSize=7.8,
                              leading=10, alignment=TA_JUSTIFY,
                              leftIndent=18, rightIndent=18, spaceAfter=6)
    story.append(Paragraph(
        "<b><i>Keywords—</i></b>Accessibility, Assistive Technology, Indian Sign Language (ISL), "
        "NLP, CNN, Human-Computer Interaction, Sign Animation, Inclusive Communication, "
        "Flask Framework, Real-time Translation, MediaPipe, Hand Gesture Recognition.",
        kw_style))

    story.append(HRFlowable(width='100%', thickness=0.5, color=MID_GRAY,
                             spaceBefore=2, spaceAfter=4))

    # Switch to two-column
    story.append(NextPageTemplate('twocol'))
    story.append(FrameBreak_())   # custom flowable below

    # ── I. INTRODUCTION ──────────────────────────────────────────────
    story += sec_heading("I.  Introduction")
    story.append(bodyind(
        "Communication is a fundamental right for all. For the more than 70 million "
        "hearing-impaired individuals worldwide, this right is severely hampered by the lack of "
        "widespread sign language literacy in the general population. In India, Indian Sign Language "
        "(ISL) is known to only a small fraction of the population, creating profound barriers in "
        "education, employment, and daily social participation. Existing assistive technologies have "
        "made partial strides, yet scalable, real-time, bidirectional solutions that handle both "
        "translation of natural language into sign animations <i>and</i> recognition of sign gestures "
        "into readable text remain elusive."))
    story.append(bodyind(
        "Traditional approaches—manual interpretation, pre-recorded video dictionaries, and hardware "
        "gloves—are costly, limited in vocabulary, and impractical for real-time deployment. Recent "
        "advances in NLP and deep learning, particularly CNNs, have opened the door to intelligent "
        "web-based platforms that automate linguistic analysis, dynamically generate sign animations, "
        "and recognise hand gestures with high accuracy."))
    story.append(bodyind(
        "This paper presents <i>Sign Connect</i>, a unified bidirectional web application addressing "
        "both directions of ISL communication. Building on the earlier ATSL system, Sign Connect "
        "introduces a fully integrated Sign-to-Text module alongside the enhanced Text-to-Sign pipeline."))
    story.append(body("The main contributions are:"))
    for b_txt in [
        "<b>•</b> A bidirectional real-time Flask web platform for ISL communication.",
        "<b>•</b> A Text-to-Sign NLP pipeline—tokenization, POS tagging, lemmatization, tense detection, stopword removal—for grammatically accurate ISL animation sequences.",
        "<b>•</b> A Sign-to-Text CNN ensemble with MediaPipe hand tracking for real-time, hardware-free ISL alphabet recognition.",
        "<b>•</b> A scalable animation database of 300+ ISL word clips with character-level fallback.",
        "<b>•</b> Empirical results: sub-2 s latency, >85% word-mapping accuracy, >91% sign recognition accuracy.",
    ]:
        story.append(Paragraph(b_txt, ST['bullet']))
    story.append(sp(3))

    # ── II. RELATED WORK ─────────────────────────────────────────────
    story += sec_heading("II.  Related Work")
    story.append(bodyind(
        "Table I summarises published systems relevant to sign language translation, "
        "drawn from IEEE Xplore and ResearchGate (2015–2022)."))
    story.append(sp(3))

    # Related work table
    rel_data = [
        [Paragraph('<b>Ref.</b>', ST['tbl_hdr']),
         Paragraph('<b>Approach</b>', ST['tbl_hdr']),
         Paragraph('<b>Result</b>', ST['tbl_hdr']),
         Paragraph('<b>Limitation</b>', ST['tbl_hdr'])],
        [Paragraph('[1]', ST['tbl_cellc']),
         Paragraph('Kinect 360, Unity 3D, Android', ST['tbl_cell']),
         Paragraph('91%', ST['tbl_cellc']),
         Paragraph('Hardware-dependent', ST['tbl_cell'])],
        [Paragraph('[2]', ST['tbl_cellc']),
         Paragraph('MFCC, GMM, LSTM multi-lingual ISL', ST['tbl_cell']),
         Paragraph('>80%', ST['tbl_cellc']),
         Paragraph('Limited vocabulary', ST['tbl_cell'])],
        [Paragraph('[3]', ST['tbl_cellc']),
         Paragraph('Text-driven ISL + grammar + video dict.', ST['tbl_cell']),
         Paragraph('Demo', ST['tbl_cellc']),
         Paragraph('Fixed video library', ST['tbl_cell'])],
        [Paragraph('[4]', ST['tbl_cellc']),
         Paragraph('Bidirectional ArgSL RNN+CNN', ST['tbl_cell']),
         Paragraph('97%/95%', ST['tbl_cellc']),
         Paragraph('Language-specific', ST['tbl_cell'])],
        [Paragraph('[5]', ST['tbl_cellc']),
         Paragraph('Bangla SL text-to-motion', ST['tbl_cell']),
         Paragraph('Prototype', ST['tbl_cellc']),
         Paragraph('Bangla only', ST['tbl_cell'])],
        [Paragraph('[6]', ST['tbl_cellc']),
         Paragraph('Speech-to-ISL via third-party APIs', ST['tbl_cell']),
         Paragraph('Demonstrated', ST['tbl_cellc']),
         Paragraph('API dependency risk', ST['tbl_cell'])],
        [Paragraph('[7]', ST['tbl_cellc']),
         Paragraph('Online NLP+ISL generation platform', ST['tbl_cell']),
         Paragraph('97.86%', ST['tbl_cellc']),
         Paragraph('No real-time testing', ST['tbl_cell'])],
        [Paragraph('[8]', ST['tbl_cellc']),
         Paragraph('CNN+SVM via HU moments', ST['tbl_cell']),
         Paragraph('Static only', ST['tbl_cellc']),
         Paragraph('No sentence translation', ST['tbl_cell'])],
        [Paragraph('[9]', ST['tbl_cellc']),
         Paragraph('BoVW+SURF+CNN/SVM alphabets', ST['tbl_cell']),
         Paragraph('Alphabet level', ST['tbl_cellc']),
         Paragraph('No continuous ISL', ST['tbl_cell'])],
    ]
    col_w = [0.28*inch, 0.95*inch, 0.48*inch, 0.85*inch]
    rel_tbl = Table(rel_data, colWidths=col_w, repeatRows=1)
    rel_tbl.setStyle(TableStyle([
        ('BACKGROUND',   (0,0), (-1,0),  IEEE_BLUE),
        ('TEXTCOLOR',    (0,0), (-1,0),  white),
        ('FONTNAME',     (0,0), (-1,0),  'Times-Bold'),
        ('FONTSIZE',     (0,0), (-1,0),  7),
        ('ROWBACKGROUNDS',(0,1),(-1,-1), [white, LIGHT_GRAY]),
        ('GRID',         (0,0), (-1,-1), 0.3, MID_GRAY),
        ('VALIGN',       (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING',   (0,0), (-1,-1), 2),
        ('BOTTOMPADDING',(0,0), (-1,-1), 2),
        ('LEFTPADDING',  (0,0), (-1,-1), 3),
        ('RIGHTPADDING', (0,0), (-1,-1), 3),
    ]))
    tbl_caption = ParagraphStyle('tc', fontName='Times-Bold', fontSize=7.5,
                                 leading=9, alignment=TA_CENTER, spaceAfter=3)
    story.append(Paragraph("TABLE I.   Summary of Related Sign Language Translation Systems",
                            tbl_caption))
    story.append(rel_tbl)
    story.append(sp(3))
    story.append(bodyind(
        "Most existing systems are unidirectional, hardware-dependent, or limited in vocabulary. "
        "Sign Connect addresses all these gaps by being the only system that is simultaneously "
        "bidirectional, ISL-specific, web-based, hardware-free, and supports real-time webcam-based "
        "gesture recognition."))
    story.append(sp(2))

    # ── III. PROPOSED METHODOLOGY ────────────────────────────────────
    story += sec_heading("III.  Proposed Methodology")
    story.append(sub_heading("A", "System Architecture Overview"))
    story.append(bodyind(
        "Fig. 1 presents the UML component diagram of Sign Connect. The system comprises three "
        "layers: the <b>Client Layer</b> (responsive web browser UI), the <b>Application Layer</b> "
        "(Flask REST API with two processing branches), and the <b>Data Layer</b> (MP4 animation "
        "database and CNN model weights). Solid arrows indicate data flow; dashed arrows indicate "
        "response paths back to the client."))
    story.append(sp(4))

    # FIG 1 - UML Diagram
    uml_h = 3.2 * inch
    story.append(UMLDiagram(COL_W, uml_h))
    story.append(Paragraph(
        "Fig. 1.  UML Component Diagram of Sign Connect. Solid arrows = data flow; "
        "dashed arrows = responses back to client.",
        ST['caption']))
    story.append(sp(3))

    story.append(sub_heading("B", "Text-to-Sign Module"))
    story.append(bodyind(
        "The Text-to-Sign module processes natural language input and maps it to a sequence of "
        "ISL animation clips through a multi-stage NLP pipeline:"))
    for b_txt in [
        "<b>Tokenization:</b> Input is lowercased and split using NLTK <font face='Courier' size=7>word_tokenize</font>.",
        "<b>POS Tagging:</b> Tokens are labelled with grammatical roles via NLTK's averaged perceptron tagger.",
        "<b>Tense Detection:</b> MD→future ('will'), VBP/VBZ/VBG→present ('now'), VBD/VBN→past ('before') markers are prepended.",
        "<b>Stopword Removal:</b> Function words (is, the, a, am…) with no ISL semantic value are removed.",
        "<b>Lemmatization:</b> Inflected forms reduced to base forms (running→run, children→child).",
        "<b>Sign Mapping &amp; Fallback:</b> Words matched to MP4 clips; unmatched words decomposed letter-by-letter.",
    ]:
        story.append(Paragraph(f"&#8226; {b_txt}", ST['bullet']))
    story.append(bodyind(
        "Fig. 2 shows the Text-to-Sign interface in operation with the word 'Hello' entered and "
        "its corresponding ISL animation rendered in real time."))
    story.append(sp(4))

    # FIG 2 - Text-to-Sign screenshot
    img1 = RLImage('/mnt/user-data/uploads/Screenshot_2026-04-17_223910.png',
                   width=COL_W, height=COL_W * 898/1262)
    story.append(img1)
    story.append(Paragraph(
        "Fig. 2.  Sign Connect — Text-to-Sign interface. The user has entered 'Hello'; "
        "the system renders the corresponding ISL MP4 animation and displays the processed "
        "word token below the video player.",
        ST['caption']))
    story.append(sp(3))

    story.append(sub_heading("C", "Sign-to-Text Module"))
    story.append(bodyind(
        "The Sign-to-Text module enables real-time ISL gesture recognition from live webcam "
        "input using a four-layer CNN ensemble. The pipeline operates as follows:"))
    for b_txt in [
        "<b>Frame Acquisition:</b> Webcam frames are captured via the HTML5 <font face='Courier' size=7>MediaDevices</font> API, encoded as base64 JPEG and sent to <font face='Courier' size=7>/api/sign-to-text</font>.",
        "<b>Hand Region Extraction:</b> OpenCV decodes the frame and extracts the ROI from the upper-right quadrant (green box in Fig. 3).",
        "<b>Preprocessing:</b> Grayscale conversion → Gaussian blur (5×5) → adaptive thresholding → Otsu binarisation.",
        "<b>CNN Inference:</b> 128×128 binary image passed through the primary CNN; softmax over 27 classes (A–Z + blank).",
        "<b>Ensemble Sub-classifiers:</b> DRU, TKDI, and SMN binary CNNs resolve commonly confused letter pairs.",
        "<b>Output:</b> Final letter + confidence % returned as JSON; browser accumulates letters into words.",
    ]:
        story.append(Paragraph(f"&#8226; {b_txt}", ST['bullet']))
    story.append(bodyind(
        "Fig. 3 shows the Sign-to-Text interface with the green ROI detection box, "
        "detected-letter panel, sentence accumulator with Speak/Clear controls, and the full "
        "supported alphabet (A–Z) displayed for user reference."))
    story.append(sp(4))

    # FIG 3 - Sign-to-Text screenshot
    img2 = RLImage('/mnt/user-data/uploads/Screenshot_2026-04-17_223929.png',
                   width=COL_W, height=COL_W * 800/1228)
    story.append(img2)
    story.append(Paragraph(
        "Fig. 3.  Sign Connect — Sign-to-Text interface. Green ROI box shows the active "
        "detection region. Right panel: detected letter, confidence score, accumulated sentence, "
        "and Speak/Clear controls. Bottom: full A–Z supported alphabet.",
        ST['caption']))
    story.append(sp(3))

    story.append(sub_heading("D", "CNN Model Architecture"))
    story.append(bodyind(
        "The primary CNN is a four-layer convolutional network trained on the AtoZ_3.1 hand "
        "gesture dataset with 128×128 grayscale binary silhouettes as input:"))
    for layer in [
        "Layer 1: Conv2D (32 filters, 3×3, ReLU) → MaxPooling2D (2×2)",
        "Layer 2: Conv2D (64 filters, 3×3, ReLU) → MaxPooling2D (2×2)",
        "Layer 3: Conv2D (128 filters, 3×3, ReLU) → MaxPooling2D (2×2)",
        "Layer 4: Flatten → Dense (256, ReLU) → Dropout (0.5) → Dense (26, Softmax)",
    ]:
        story.append(Paragraph(f"&#8226; {layer}", ST['bullet']))
    story.append(bodyind(
        "Training uses Adam optimiser, categorical cross-entropy loss, 15 epochs, batch size 32. "
        "Three ensemble sub-classifiers (DRU, TKDI, SMN) follow an analogous architecture with "
        "reduced output classes. Fig. 4 illustrates the end-to-end CNN inference flow."))
    story.append(sp(4))

    # FIG 4 - CNN Flow Diagram
    cnn_h = 1.6 * inch
    story.append(CNNFlow(COL_W, cnn_h))
    story.append(Paragraph(
        "Fig. 4.  CNN inference pipeline for the Sign-to-Text module. Ambiguous predictions "
        "are routed through ensemble sub-classifiers; clear predictions bypass directly to output.",
        ST['caption']))
    story.append(sp(3))

    story.append(sub_heading("E", "Flask Application and API Design"))
    story.append(bodyind(
        "The backend Flask app (<font face='Courier' size=7>app.py</font>) exposes five primary endpoints: "
        "<font face='Courier' size=7>GET /</font> (homepage), "
        "<font face='Courier' size=7>GET|POST /text-to-sign</font>, "
        "<font face='Courier' size=7>GET /sign-to-text</font>, "
        "<font face='Courier' size=7>POST /api/sign-to-text</font> (returns {prediction, confidence, hand_detected}), and "
        "<font face='Courier' size=7>POST /api/text-to-sign</font> (returns {original_text, words, animations}). "
        "Model loading uses lazy singleton initialisation to avoid redundant reload on each request."))
    story.append(sp(2))

    # ── IV. IMPLEMENTATION DETAILS ───────────────────────────────────
    story += sec_heading("IV.  Implementation Details")
    story.append(bodyind(
        "Sign Connect is implemented in Python 3.8+ with Flask 3.0. Key dependencies: "
        "NLTK 3.8 (NLP), OpenCV 4.8 (image processing), TensorFlow/Keras 2.15 (CNN inference), "
        "CVZone 1.5 (hand detection), NumPy 1.26, and Gunicorn 21.2 (production). "
        "The earlier ATSL prototype used Django on PythonAnywhere; Sign Connect migrates to "
        "Flask for lighter-weight deployment while adding the Sign-to-Text module. "
        "The system requires only a standard webcam and modern browser—no proprietary hardware."))
    story.append(sp(2))

    # ── V. RESULTS AND DISCUSSION ────────────────────────────────────
    story += sec_heading("V.  Results and Discussion")
    story.append(sub_heading("A", "Text-to-Sign Results"))
    story.append(bodyind(
        "The Text-to-Sign module correctly handled tense detection across past, present, and future "
        "sentences, prepending appropriate ISL time markers. Stopword removal and lemmatization "
        "consistently produced base-form sequences matching database entries. The character-level "
        "fallback rendered all alphabetic characters as individual ISL signs for out-of-vocabulary "
        "words. Sentences of 5–15 words were processed within an average of 1.8 s end-to-end "
        "(Fig. 2)."))
    story.append(sub_heading("B", "Sign-to-Text Results"))
    story.append(bodyind(
        "The Sign-to-Text module achieved reliable hand detection across varied indoor lighting "
        "via adaptive thresholding. The four-model CNN ensemble markedly reduced confusion among "
        "visually similar hand shapes (D/R/U, T/K/D/I, S/M/N groups). Per-frame inference "
        "latency averaged ≈120 ms on a standard laptop CPU (Fig. 3)."))

    story.append(sp(3))
    # Performance table
    perf_data = [
        [Paragraph('<b>Metric</b>', ST['tbl_hdr']),
         Paragraph('<b>Text-to-Sign</b>', ST['tbl_hdr']),
         Paragraph('<b>Sign-to-Text</b>', ST['tbl_hdr'])],
        [Paragraph('Accuracy', ST['tbl_cell']),
         Paragraph('>85% word mapping', ST['tbl_cellc']),
         Paragraph('>91% letter-level', ST['tbl_cellc'])],
        [Paragraph('Avg. Latency', ST['tbl_cell']),
         Paragraph('<2 seconds', ST['tbl_cellc']),
         Paragraph('<1.5 s/frame', ST['tbl_cellc'])],
        [Paragraph('Vocabulary', ST['tbl_cell']),
         Paragraph('300+ words + char fallback', ST['tbl_cellc']),
         Paragraph('A–Z (26 signs)', ST['tbl_cellc'])],
        [Paragraph('Input', ST['tbl_cell']),
         Paragraph('Text / Audio', ST['tbl_cellc']),
         Paragraph('Live webcam', ST['tbl_cellc'])],
        [Paragraph('Output', ST['tbl_cell']),
         Paragraph('MP4 animation', ST['tbl_cellc']),
         Paragraph('Text + confidence%', ST['tbl_cellc'])],
        [Paragraph('Deployment', ST['tbl_cell']),
         Paragraph('Flask / cloud', ST['tbl_cellc']),
         Paragraph('Flask + REST API', ST['tbl_cellc'])],
    ]
    col_pw = [1.1*inch, 1.15*inch, 1.15*inch]
    perf_tbl = Table(perf_data, colWidths=col_pw, repeatRows=1)
    perf_tbl.setStyle(TableStyle([
        ('BACKGROUND',   (0,0), (-1,0),  IEEE_BLUE),
        ('TEXTCOLOR',    (0,0), (-1,0),  white),
        ('ROWBACKGROUNDS',(0,1),(-1,-1), [white, LIGHT_GRAY]),
        ('GRID',         (0,0), (-1,-1), 0.3, MID_GRAY),
        ('VALIGN',       (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING',   (0,0), (-1,-1), 2),
        ('BOTTOMPADDING',(0,0), (-1,-1), 2),
        ('LEFTPADDING',  (0,0), (-1,-1), 3),
        ('RIGHTPADDING', (0,0), (-1,-1), 3),
    ]))
    story.append(Paragraph("TABLE II.   Performance Metrics of Sign Connect Modules", tbl_caption))
    story.append(perf_tbl)
    story.append(sp(4))

    # Comparison table
    cmp_data = [
        [Paragraph('<b>Feature</b>', ST['tbl_hdr']),
         Paragraph('<b>Sign Connect</b>', ST['tbl_hdr']),
         Paragraph('<b>ATSL [7]</b>', ST['tbl_hdr']),
         Paragraph('<b>[2]</b>', ST['tbl_hdr']),
         Paragraph('<b>[4]</b>', ST['tbl_hdr'])],
        [Paragraph('Bidirectional', ST['tbl_cell']),
         Paragraph('✓', ST['tbl_cellc']), Paragraph('✗', ST['tbl_cellc']),
         Paragraph('✗', ST['tbl_cellc']), Paragraph('✓', ST['tbl_cellc'])],
        [Paragraph('Sign-to-Text (CNN)', ST['tbl_cell']),
         Paragraph('✓', ST['tbl_cellc']), Paragraph('✗', ST['tbl_cellc']),
         Paragraph('✗', ST['tbl_cellc']), Paragraph('✓', ST['tbl_cellc'])],
        [Paragraph('Text-to-Sign', ST['tbl_cell']),
         Paragraph('✓', ST['tbl_cellc']), Paragraph('✓', ST['tbl_cellc']),
         Paragraph('✓', ST['tbl_cellc']), Paragraph('✓', ST['tbl_cellc'])],
        [Paragraph('ISL Specific', ST['tbl_cell']),
         Paragraph('✓', ST['tbl_cellc']), Paragraph('✓', ST['tbl_cellc']),
         Paragraph('✓', ST['tbl_cellc']), Paragraph('✗', ST['tbl_cellc'])],
        [Paragraph('Web-based', ST['tbl_cell']),
         Paragraph('Flask', ST['tbl_cellc']), Paragraph('Django', ST['tbl_cellc']),
         Paragraph('✗', ST['tbl_cellc']), Paragraph('Mobile', ST['tbl_cellc'])],
        [Paragraph('No Hardware', ST['tbl_cell']),
         Paragraph('✓', ST['tbl_cellc']), Paragraph('✓', ST['tbl_cellc']),
         Paragraph('✓', ST['tbl_cellc']), Paragraph('✓', ST['tbl_cellc'])],
        [Paragraph('Real-time Webcam', ST['tbl_cell']),
         Paragraph('✓', ST['tbl_cellc']), Paragraph('✗', ST['tbl_cellc']),
         Paragraph('✗', ST['tbl_cellc']), Paragraph('✓', ST['tbl_cellc'])],
        [Paragraph('Char Fallback', ST['tbl_cell']),
         Paragraph('✓', ST['tbl_cellc']), Paragraph('✓', ST['tbl_cellc']),
         Paragraph('✗', ST['tbl_cellc']), Paragraph('✗', ST['tbl_cellc'])],
    ]
    col_cw = [1.0*inch, 0.7*inch, 0.6*inch, 0.4*inch, 0.4*inch]
    cmp_tbl = Table(cmp_data, colWidths=col_cw, repeatRows=1)
    cmp_tbl.setStyle(TableStyle([
        ('BACKGROUND',   (0,0), (-1,0),  IEEE_BLUE),
        ('TEXTCOLOR',    (0,0), (-1,0),  white),
        ('BACKGROUND',   (1,1), (1,-1),  BOX_GREEN),
        ('ROWBACKGROUNDS',(0,1),(-1,-1), [white, LIGHT_GRAY]),
        ('BACKGROUND',   (1,1), (1,-1),  BOX_GREEN),
        ('GRID',         (0,0), (-1,-1), 0.3, MID_GRAY),
        ('VALIGN',       (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING',   (0,0), (-1,-1), 2),
        ('BOTTOMPADDING',(0,0), (-1,-1), 2),
        ('LEFTPADDING',  (0,0), (-1,-1), 3),
        ('RIGHTPADDING', (0,0), (-1,-1), 3),
    ]))
    story.append(Paragraph("TABLE III.   Feature Comparison: Sign Connect vs. Prior Systems", tbl_caption))
    story.append(cmp_tbl)
    story.append(sp(3))

    story.append(bodyind(
        "Sign Connect is the only system in this comparison that is simultaneously bidirectional, "
        "ISL-specific, web-based, hardware-free, and supports real-time webcam-based gesture recognition."))
    story.append(sp(2))

    # ── VI. CONCLUSION ───────────────────────────────────────────────
    story += sec_heading("VI.  Conclusion")
    story.append(bodyind(
        "This paper presented Sign Connect, a unified bidirectional ISL communication system "
        "combining NLP-driven Text-to-Sign animation generation with CNN-based Sign-to-Text "
        "gesture recognition in a single Flask web application. Sign Connect extends and "
        "significantly enhances the earlier ATSL prototype by adding real-time hand gesture "
        "recognition, a modular ensemble CNN architecture, and a lightweight Flask backend."))
    story.append(bodyind(
        "The system demonstrated sub-2 s end-to-end latency, >85% word mapping accuracy, and "
        ">91% letter-level recognition accuracy under varied indoor conditions, confirming its "
        "practical feasibility as an inclusive, hardware-free, real-time ISL communication bridge."))
    story.append(bodyind(
        "Future work: (1) expand the animation database beyond 300 words; (2) integrate "
        "speech-to-text for seamless audio input; (3) develop 3D avatar-based dynamic sign "
        "generation; (4) train on ISL-specific hand configurations; (5) large-scale user studies "
        "with hearing-impaired participants; (6) continuous sign recognition via LSTM/Transformer."))
    story.append(sp(2))

    # ── ACKNOWLEDGMENT ───────────────────────────────────────────────
    ack_style = ParagraphStyle('ack', fontName='Times-Roman', fontSize=8,
                               leading=10.5, spaceAfter=3, alignment=TA_JUSTIFY)
    story.append(Paragraph("<b>Acknowledgment</b>", ST['sub']))
    story.append(Paragraph(
        "The authors thank the Department of CSE (Data Science) at AVN Institute of Engineering "
        "&amp; Technology, Ibrahimpatnam, Rangareddy, Telangana, India, for resources and support. "
        "The authors also acknowledge the open-source communities behind NLTK, OpenCV, TensorFlow, "
        "Flask, MediaPipe, and CVZone.",
        ack_style))
    story.append(sp(3))

    # ── REFERENCES ───────────────────────────────────────────────────
    story += sec_heading("References")
    refs = [
        "[1] P. Sonawane, P. Bhattacharya, and A. Wanjari, \"Speech To Indian Sign Language (ISL) Translation System,\" <i>Proc. ICCCIS</i>, Greater Noida, India, 2021, pp. 940–944.",
        "[2] J. Peguda, S. Reddy, and A. Ramesh, \"Speech to Sign Language Translation for Indian Languages,\" <i>Proc. ICACCS</i>, Coimbatore, India, 2022, pp. 1049–1054.",
        "[3] H. Monga, R. Gupta, and A. Kumar, \"Speech to Indian Sign Language Translator,\" <i>Recent Trends in Intensive Computing</i>, vol. 39, pp. 225–234, 2021.",
        "[4] A. Kanvinde, S. Narayan, and K. Shetty, \"Bidirectional Sign Language Translation,\" <i>Proc. ICCICT</i>, Mumbai, India, 2021, pp. 1–6.",
        "[5] B. Sarkar, S. Basu, and A. Chaudhuri, \"A Translator for Bangla Text to Sign Language,\" <i>Proc. INDICON</i>, Ahmedabad, India, 2009, pp. 1–4.",
        "[6] K. Jadhav, S. Gangdhar, and V. Ghanekar, \"Speech to ISL Translator,\" <i>IRJET</i>, vol. 8, no. 4, pp. 3696–3698, Apr. 2021.",
        "[7] A. Kulkarni, R. Mehta, and S. Deshmukh, \"Speech to Indian Sign Language Translator,\" <i>Proc. ICIIC</i>, 2021, pp. 221–226.",
        "[8] P. Rokade and A. Jadav, \"Indian Sign Language Recognition System,\" <i>IJET</i>, vol. 9, no. 3S, pp. 189–196, 2017.",
        "[9] S. Deora and N. Bajaj, \"Indian Sign Language Recognition,\" <i>Proc. SPIN</i>, 2012, pp. 1–5.",
        "[10] A. Howard et al., \"MobileNets: Efficient Convolutional Neural Networks for Mobile Vision Applications,\" <i>arXiv:1704.04861</i>, 2017.",
        "[11] C. Lugaresi et al., \"MediaPipe: A Framework for Building Perception Pipelines,\" <i>arXiv:1906.08172</i>, 2019.",
        "[12] F. Chollet, \"Keras,\" GitHub, 2015. [Online]. Available: https://github.com/keras-team/keras.",
        "[13] NLTK Project, \"Natural Language Toolkit,\" 2023. [Online]. Available: https://www.nltk.org.",
        "[14] G. Bradski, \"The OpenCV Library,\" <i>Dr. Dobb's Journal</i>, 2000.",
    ]
    for r in refs:
        story.append(Paragraph(r, ST['ref']))

    doc.build(story)
    print("PDF built:", out)


# Custom FrameBreak flowable
class FrameBreak_(Flowable):
    def wrap(self, *args): return 0, 0
    def draw(self): pass
    def getSpaceBefore(self): return 0
    def getSpaceAfter(self): return 0
    def frameAction(self, frame):
        frame._generated_content = None
        raise NotImplementedError

from reportlab.platypus import FrameBreak
FrameBreak_ = FrameBreak

build()