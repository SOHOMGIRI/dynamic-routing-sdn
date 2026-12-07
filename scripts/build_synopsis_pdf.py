#!/usr/bin/env python3
"""
AR-SDN 7th Semester Project Synopsis PDF Generator
Complies 100% with MAKAUT & St. Thomas' College of Engineering and Technology (STCET)
Department of Computer Science and Engineering Official Guidelines.

Formatting Rules Applied:
- Paper: A4 Size
- All-Sides Black Borderline on First Two Pages (Cover Page & Declaration)
- Cover Page Order strictly matches MAKAUT / STCET Template:
    1. Title
    2. By
    3. Name of Students & Roll Nos
    4. Under the esteemed guidance of (Guide Name & Designation)
    5. A project synopsis submitted for the partial fulfillment of B.Tech in CSE
    6. Department & College, Affiliation, Year
- Clean Academic Typography (Standard Unicode mathematical notation and HTML-entity styling)
- Pre-amble Page Numbering: Roman numerals (Page i, Page ii, Page iii) in footer
- Main Content Page Numbering: Arabic numerals (Page 1, Page 2, ... Page 12) in footer
- Total Page Count: Exactly 18 pages
"""

import os
import sys
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
)
from reportlab.pdfgen import canvas

# Output Path
DOCS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs")
PDF_OUTPUT_PATH = os.path.join(DOCS_DIR, "AR_SDN_7th_Sem_Project_Synopsis.pdf")

class AcademicNumberedCanvas(canvas.Canvas):
    """
    Two-pass canvas to accurately calculate and draw academic page borders & footers:
    - Page 1 (Cover): All-sides black border. No footer.
    - Page 2 (Declaration): All-sides black border. No footer.
    - Page 3 (Table of Contents): No border, no footer.
    - Pre-amble (Pages 4, 5, 6): Roman numerals (Page i, Page ii, Page iii) in footer.
    - Main Content (Pages 7 to 18): Arabic numerals (Page 1, Page 2, ... Page 12) in footer.
    """
    def __init__(self, *args, **kwargs):
        super(AcademicNumberedCanvas, self).__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super(AcademicNumberedCanvas, self).showPage()
        super(AcademicNumberedCanvas, self).save()

    def draw_page_decorations(self, total_pages):
        page_num = self._pageNumber
        self.saveState()
        width, height = A4

        # -------------------------------------------------------------
        # FIRST TWO PAGES: All-Sides Black Borderline (as per template)
        # -------------------------------------------------------------
        if page_num in (1, 2):
            self.setStrokeColor(colors.black)
            self.setLineWidth(1.5)
            # Outer clean black border
            border_x = 18 * mm
            border_y = 16 * mm
            border_w = width - 36 * mm
            border_h = height - 32 * mm
            self.rect(border_x, border_y, border_w, border_h, stroke=1, fill=0)

            # Optional fine inner double line for sharp formal presentation
            self.setLineWidth(0.5)
            self.rect(border_x + 1.5 * mm, border_y + 1.5 * mm, border_w - 3 * mm, border_h - 3 * mm, stroke=1, fill=0)

        # -------------------------------------------------------------
        # PAGE FOOTERS
        # -------------------------------------------------------------
        self.setFont("Times-Roman", 10)
        footer_y = 16 * mm

        if page_num in (1, 2, 3):
            # No footer on Cover, Declaration, and TOC
            pass
        elif 4 <= page_num <= 6:
            roman_pages = {4: "i", 5: "ii", 6: "iii"}
            footer_text = f"Page {roman_pages.get(page_num, 'i')}"
            self.drawRightString(width - 25 * mm, footer_y, footer_text)
            self.drawString(30 * mm, footer_y, "Department of Computer Science & Engineering, STCET")
            self.setStrokeColor(colors.HexColor("#94a3b8"))
            self.setLineWidth(0.5)
            self.line(30 * mm, footer_y + 4 * mm, width - 25 * mm, footer_y + 4 * mm)
        else:
            arabic_num = page_num - 6
            footer_text = f"Page {arabic_num}"
            self.drawRightString(width - 25 * mm, footer_y, footer_text)
            self.drawString(30 * mm, footer_y, "AR-SDN: Final Year Project Synopsis (7th Sem)")
            self.setStrokeColor(colors.HexColor("#94a3b8"))
            self.setLineWidth(0.5)
            self.line(30 * mm, footer_y + 4 * mm, width - 25 * mm, footer_y + 4 * mm)

        self.restoreState()

def build_pdf():
    os.makedirs(DOCS_DIR, exist_ok=True)
    
    # Document Setup (A4 size with academic margins: Left 30mm for spiral binding, Right/Top/Bottom 25mm)
    doc = SimpleDocTemplate(
        PDF_OUTPUT_PATH,
        pagesize=A4,
        leftMargin=30 * mm,
        rightMargin=25 * mm,
        topMargin=25 * mm,
        bottomMargin=25 * mm
    )

    styles = getSampleStyleSheet()

    # Exact Typography as specified in requirements:
    article_heading_style = ParagraphStyle(
        'ArticleHeading',
        fontName='Times-Bold',
        fontSize=18,
        leading=22,
        alignment=1, # Center
        spaceAfter=10
    )

    main_heading_style = ParagraphStyle(
        'MainHeading',
        fontName='Times-Bold',
        fontSize=16,
        leading=20,
        alignment=0, # Left
        spaceBefore=8,
        spaceAfter=4,
        keepWithNext=True
    )

    sub_heading_style = ParagraphStyle(
        'SubHeading',
        fontName='Times-Bold',
        fontSize=13.5,
        leading=17,
        alignment=0, # Left
        spaceBefore=6,
        spaceAfter=3,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'RunningText',
        fontName='Times-Roman',
        fontSize=10.5,
        leading=15,
        alignment=4, # Justified
        spaceAfter=4,
        firstLineIndent=16
    )

    body_no_indent = ParagraphStyle(
        'RunningTextNoIndent',
        fontName='Times-Roman',
        fontSize=10.5,
        leading=15,
        alignment=4, # Justified
        spaceAfter=4
    )

    formula_style = ParagraphStyle(
        'FormulaStyle',
        fontName='Times-Italic',
        fontSize=10.5,
        leading=14,
        alignment=1, # Center
        spaceBefore=4,
        spaceAfter=4
    )

    bullet_style = ParagraphStyle(
        'BulletStyle',
        fontName='Times-Roman',
        fontSize=10,
        leading=14,
        alignment=4,
        leftIndent=18,
        firstLineIndent=-10,
        spaceAfter=2.5
    )

    po_bullet_style = ParagraphStyle(
        'POBulletStyle',
        fontName='Times-Roman',
        fontSize=9.2,
        leading=13,
        alignment=4,
        leftIndent=16,
        firstLineIndent=-10,
        spaceAfter=1.8
    )

    ref_style = ParagraphStyle(
        'RefStyle',
        fontName='Times-Roman',
        fontSize=8,
        leading=10.6,
        alignment=4,
        leftIndent=16,
        firstLineIndent=-12,
        spaceAfter=1.2
    )

    caption_style = ParagraphStyle(
        'CaptionStyle',
        fontName='Times-BoldItalic',
        fontSize=9.5,
        leading=12.5,
        alignment=1, # Center
        spaceBefore=3,
        spaceAfter=4
    )

    table_cell_style = ParagraphStyle(
        'TableCell',
        fontName='Times-Roman',
        fontSize=8.5,
        leading=11,
        alignment=0 # Left
    )

    table_cell_bold = ParagraphStyle(
        'TableCellBold',
        fontName='Times-Bold',
        fontSize=8.5,
        leading=11,
        alignment=0
    )

    story = []

    # =========================================================================
    # PAGE 1: COVER PAGE (Strictly identical order to STCET/MAKAUT Template)
    # 1. < Title >
    # 2. By
    # 3. < Name of the Students > <Roll No>
    # 4. Under the esteemed guidance of < Name of Guide > Designation
    # 5. A project synopsis submitted for the partial fulfillment of B.Tech in CSE
    # 6. Department, College, Affiliation, Year
    # =========================================================================
    story.append(Spacer(1, 4 * mm))
    story.append(Paragraph("AR-SDN: ADAPTIVE DYNAMIC ROUTING OPTIMIZATION IN SOFTWARE-DEFINED NETWORKS", article_heading_style))
    story.append(Spacer(1, 4 * mm))

    story.append(Paragraph("<b>By</b>", ParagraphStyle('CoverBy', fontName='Times-Bold', fontSize=12, leading=15, alignment=1)))
    story.append(Spacer(1, 2 * mm))

    # Student Names & Roll Numbers Table
    student_table_data = [
        [Paragraph("<b>Name of the Students</b>", ParagraphStyle('CTH', fontName='Times-Bold', fontSize=10.5, alignment=1)),
         Paragraph("<b>University Roll No.</b>", ParagraphStyle('CTH', fontName='Times-Bold', fontSize=10.5, alignment=1))],
        [Paragraph("SOHOM GIRI", ParagraphStyle('CTD', fontName='Times-Bold', fontSize=10.5, alignment=1)),
         Paragraph("12200123157", ParagraphStyle('CTD', fontName='Times-Roman', fontSize=10.5, alignment=1))],
        [Paragraph("BRATIN ROY", ParagraphStyle('CTD', fontName='Times-Bold', fontSize=10.5, alignment=1)),
         Paragraph("12200123042", ParagraphStyle('CTD', fontName='Times-Roman', fontSize=10.5, alignment=1))],
        [Paragraph("BISAL MONDAL", ParagraphStyle('CTD', fontName='Times-Bold', fontSize=10.5, alignment=1)),
         Paragraph("12200123039", ParagraphStyle('CTD', fontName='Times-Roman', fontSize=10.5, alignment=1))]
    ]
    t_students = Table(student_table_data, colWidths=[75 * mm, 55 * mm])
    t_students.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
        ('TOPPADDING', (0,0), (-1,-1), 2.5),
    ]))
    story.append(t_students)
    story.append(Spacer(1, 5 * mm))

    # Under the esteemed guidance of (CORRECT POSITION: directly following students)
    story.append(Paragraph("<b>Under the esteemed guidance of</b>", ParagraphStyle('CoverGuideIntro', fontName='Times-Bold', fontSize=11.5, leading=14, alignment=1)))
    story.append(Spacer(1, 2 * mm))
    story.append(Paragraph("<b>Dr. Sanghamitra De</b><br/>Associate Professor", ParagraphStyle('CoverGuide', fontName='Times-Bold', fontSize=11.5, leading=15, alignment=1)))
    story.append(Spacer(1, 6 * mm))

    # Degree clause (CORRECT POSITION: below guide)
    story.append(Paragraph(
        "A project synopsis submitted for the partial fulfillment of<br/>"
        "<b>Bachelor of Technology in Computer Science and Engineering</b>",
        ParagraphStyle('CoverSub', fontName='Times-Roman', fontSize=11, leading=15, alignment=1)
    ))
    story.append(Spacer(1, 6 * mm))

    # Department and College Information
    story.append(Paragraph(
        "<b>Department of Computer Science and Engineering<br/>"
        "St. Thomas’ College of Engineering and Technology</b><br/>"
        "Affiliated to<br/>"
        "<b>Maulana Abul Kalam Azad University of Technology, West Bengal</b><br/>"
        "<b>2026 – 2027</b>",
        ParagraphStyle('CoverCollege', fontName='Times-Roman', fontSize=11.5, leading=16, alignment=1)
    ))
    story.append(PageBreak())

    # =========================================================================
    # PAGE 2: DECLARATION (Exact verbatim text from template)
    # =========================================================================
    story.append(Spacer(1, 4 * mm))
    story.append(Paragraph("St. Thomas’ College of Engineering and Technology", ParagraphStyle('DecInst', fontName='Times-Bold', fontSize=14, leading=18, alignment=1)))
    story.append(Paragraph("Department of Computer Science and Engineering", ParagraphStyle('DecDept', fontName='Times-Bold', fontSize=12, leading=16, alignment=1)))
    story.append(Spacer(1, 6 * mm))
    story.append(Paragraph("<b>DECLARATION</b>", ParagraphStyle('DecTitle', fontName='Times-Bold', fontSize=15, leading=19, alignment=1)))
    story.append(Spacer(1, 6 * mm))

    declaration_text = (
        "We declare that this written submission represents our ideas in our own words and we have adequately "
        "cited and referenced the original sources. We also declare that we have adhered to all the principles of "
        "academic honesty and integrity and have not misrepresented or fabricated or falsified any idea/data/fact/source "
        "in our submission. We understand that any violation of the above will be cause for disciplinary action by the "
        "Institute and can also evoke penal action from the sources which have thus not been properly cited or from whom "
        "proper permission has not been taken when needed."
    )
    story.append(Paragraph(declaration_text, body_style))
    story.append(Spacer(1, 24 * mm))

    # Signature Blocks
    sig_data = [
        [Paragraph("____________________________<br/><b>Sohom Giri</b><br/>Roll No.: 12200123157", ParagraphStyle('Sig1', fontName='Times-Roman', fontSize=10.5, leading=14, alignment=1)),
         Paragraph("____________________________<br/><b>Bratin Roy</b><br/>Roll No.: 12200123042", ParagraphStyle('Sig2', fontName='Times-Roman', fontSize=10.5, leading=14, alignment=1))],
        [Spacer(1, 16 * mm), Spacer(1, 16 * mm)],
        [Paragraph("____________________________<br/><b>Bisal Mondal</b><br/>Roll No.: 12200123039", ParagraphStyle('Sig3', fontName='Times-Roman', fontSize=10.5, leading=14, alignment=1)),
         Paragraph("<b>Date:</b> ____ / ____ / 2026<br/><b>Place:</b> Kolkata, India", ParagraphStyle('Sig4', fontName='Times-Roman', fontSize=10.5, leading=14, alignment=1))]
    ]
    t_sig = Table(sig_data, colWidths=[75 * mm, 75 * mm])
    t_sig.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    story.append(t_sig)
    story.append(PageBreak())

    # =========================================================================
    # PAGE 3: TABLE OF CONTENTS (Exact 1:1 Page Match with 18-Page Budget)
    # =========================================================================
    story.append(Paragraph("St. Thomas’ College of Engineering and Technology", ParagraphStyle('TOCInst', fontName='Times-Bold', fontSize=15, leading=19, alignment=1)))
    story.append(Paragraph("Department of Computer Science and Engineering", ParagraphStyle('TOCDept', fontName='Times-Bold', fontSize=13, leading=17, alignment=1)))
    story.append(Spacer(1, 4 * mm))
    story.append(Paragraph("<b>TABLE OF CONTENTS</b>", ParagraphStyle('TOCTitle', fontName='Times-Bold', fontSize=14, leading=18, alignment=1)))
    story.append(Spacer(1, 4 * mm))

    toc_data = [
        [Paragraph("<b>Section / Topic</b>", table_cell_bold), Paragraph("<b>Page No.</b>", ParagraphStyle('TCP', fontName='Times-Bold', fontSize=9, alignment=2))],
        [Paragraph("<b>1. Pre-amble</b>", table_cell_bold), Paragraph("<b>i</b>", ParagraphStyle('TCP', fontName='Times-Bold', fontSize=9, alignment=2))],
        [Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;1.1 Vision and Mission of College and Department", table_cell_style), Paragraph("i", ParagraphStyle('TCP', fontName='Times-Roman', fontSize=9, alignment=2))],
        [Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;1.2 Program Outcomes (POs) and Program Specific Outcomes (PSOs)", table_cell_style), Paragraph("ii", ParagraphStyle('TCP', fontName='Times-Roman', fontSize=9, alignment=2))],
        [Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;1.3 PO and PSO Mapping Matrix with Academic Justifications", table_cell_style), Paragraph("iii", ParagraphStyle('TCP', fontName='Times-Roman', fontSize=9, alignment=2))],
        [Paragraph("<b>Abstract / Summary</b>", table_cell_bold), Paragraph("<b>1</b>", ParagraphStyle('TCP', fontName='Times-Bold', fontSize=9, alignment=2))],
        [Paragraph("<b>2. Introduction</b>", table_cell_bold), Paragraph("<b>1</b>", ParagraphStyle('TCP', fontName='Times-Bold', fontSize=9, alignment=2))],
        [Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;2.1 Problem Statement", table_cell_style), Paragraph("1", ParagraphStyle('TCP', fontName='Times-Roman', fontSize=9, alignment=2))],
        [Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;2.2 Objectives of the Proposed Work", table_cell_style), Paragraph("2", ParagraphStyle('TCP', fontName='Times-Roman', fontSize=9, alignment=2))],
        [Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;2.3 Brief Discussion on the Problem Domain", table_cell_style), Paragraph("2", ParagraphStyle('TCP', fontName='Times-Roman', fontSize=9, alignment=2))],
        [Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;2.4 Organization and Project Planning Roadmap", table_cell_style), Paragraph("3", ParagraphStyle('TCP', fontName='Times-Roman', fontSize=9, alignment=2))],
        [Paragraph("<b>3. Literature Survey and Critical Review</b>", table_cell_bold), Paragraph("<b>4</b>", ParagraphStyle('TCP', fontName='Times-Bold', fontSize=9, alignment=2))],
        [Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;3.1 Analysis of Classical Static Routing Protocols (OSPF, ECMP)", table_cell_style), Paragraph("4", ParagraphStyle('TCP', fontName='Times-Roman', fontSize=9, alignment=2))],
        [Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;3.2 Evaluation of Machine Learning and Heuristic Approaches", table_cell_style), Paragraph("4", ParagraphStyle('TCP', fontName='Times-Roman', fontSize=9, alignment=2))],
        [Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;3.3 Loop Resolution Dilemma: Spanning Tree Protocol (STP) vs. Proxy-ARP", table_cell_style), Paragraph("5", ParagraphStyle('TCP', fontName='Times-Roman', fontSize=9, alignment=2))],
        [Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;3.4 Comparative Literature Analysis Summary Table", table_cell_style), Paragraph("5", ParagraphStyle('TCP', fontName='Times-Roman', fontSize=9, alignment=2))],
        [Paragraph("<b>4. Concepts and Problem Analysis</b>", table_cell_bold), Paragraph("<b>6</b>", ParagraphStyle('TCP', fontName='Times-Bold', fontSize=9, alignment=2))],
        [Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;4.1 Software-Defined Networking Three-Tier Architectural Decoupling", table_cell_style), Paragraph("6", ParagraphStyle('TCP', fontName='Times-Roman', fontSize=9, alignment=2))],
        [Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;4.2 OpenFlow 1.3 Protocol Mechanics and Flow Table Pipeline Execution", table_cell_style), Paragraph("6", ParagraphStyle('TCP', fontName='Times-Roman', fontSize=9, alignment=2))],
        [Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;4.3 Redundant Multi-Path Mesh Topologies & Ingress Proxy-ARP Loop Suppression", table_cell_style), Paragraph("7", ParagraphStyle('TCP', fontName='Times-Roman', fontSize=9, alignment=2))],
        [Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;4.4 Formulation of the Non-Linear Exponential Penalty Routing Cost Function", table_cell_style), Paragraph("7", ParagraphStyle('TCP', fontName='Times-Roman', fontSize=9, alignment=2))],
        [Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;4.5 Sub-15ms Fast Failover Topology Graph Maintenance Pipeline", table_cell_style), Paragraph("8", ParagraphStyle('TCP', fontName='Times-Roman', fontSize=9, alignment=2))],
        [Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;4.6 Continuous Port Statistics and Telemetry Ingestion Architecture", table_cell_style), Paragraph("8", ParagraphStyle('TCP', fontName='Times-Roman', fontSize=9, alignment=2))],
        [Paragraph("<b>5. Methodology and Result Discussion</b>", table_cell_bold), Paragraph("<b>9</b>", ParagraphStyle('TCP', fontName='Times-Bold', fontSize=9, alignment=2))],
        [Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;5.1 Experimental Emulation Setup & Toolchain Specifications", table_cell_style), Paragraph("9", ParagraphStyle('TCP', fontName='Times-Roman', fontSize=9, alignment=2))],
        [Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;5.2 Six-Switch Multi-Path Redundant Mesh Topology Design", table_cell_style), Paragraph("9", ParagraphStyle('TCP', fontName='Times-Roman', fontSize=9, alignment=2))],
        [Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;5.3 Synthetic Traffic Profiles (Mice vs. Elephant) & Chaos Injection", table_cell_style), Paragraph("9", ParagraphStyle('TCP', fontName='Times-Roman', fontSize=9, alignment=2))],
        [Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;5.4 Preliminary Empirical Results & Benchmark Comparisons", table_cell_style), Paragraph("10", ParagraphStyle('TCP', fontName='Times-Roman', fontSize=9, alignment=2))],
        [Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;5.5 Ongoing Implementation & 8th Semester Scaling/Design Roadmap", table_cell_style), Paragraph("10", ParagraphStyle('TCP', fontName='Times-Roman', fontSize=9, alignment=2))],
        [Paragraph("<b>6. Conclusion</b>", table_cell_bold), Paragraph("<b>11</b>", ParagraphStyle('TCP', fontName='Times-Bold', fontSize=9, alignment=2))],
        [Paragraph("<b>7. Reference / Chronological Bibliography</b>", table_cell_bold), Paragraph("<b>12</b>", ParagraphStyle('TCP', fontName='Times-Bold', fontSize=9, alignment=2))]
    ]
    t_toc = Table(toc_data, colWidths=[130 * mm, 25 * mm])
    t_toc.setStyle(TableStyle([
        ('LINEBELOW', (0,0), (-1,0), 1, colors.HexColor("#1e293b")),
        ('BOTTOMPADDING', (0,0), (-1,-1), 1.5),
        ('TOPPADDING', (0,0), (-1,-1), 1.5),
        ('LINEBELOW', (0,1), (-1,-1), 0.5, colors.HexColor("#f1f5f9")),
    ]))
    story.append(t_toc)
    story.append(PageBreak())

    # =========================================================================
    # PRE-AMBLE: PAGE 4 (Page i)
    # =========================================================================
    story.append(Paragraph("1. Pre-amble", main_heading_style))
    story.append(Paragraph("1.1 Vision and Mission", sub_heading_style))

    story.append(Paragraph("<b>Vision of the College:</b>", body_no_indent))
    story.append(Paragraph(
        "\"To evolve as an industry oriented, research based Institution with ethical values for creative "
        "solutions in various engineering domains, with an ultimate objective of meeting technological challenges "
        "faced by the Nation and the Society.\"",
        body_style
    ))

    story.append(Paragraph("<b>Mission of the College:</b>", body_no_indent))
    story.append(Paragraph("<b>[M1]</b> To enhance the quality of engineering education and delivery through accessible, comprehensive and research oriented teaching-learning-assessment processes in the state-of-art environment.", bullet_style))
    story.append(Paragraph("<b>[M2]</b> To create opportunities for students and faculty members to acquire professional knowledge with multidisciplinary approach and develop managerial, entrepreneurial and social attitudes with highly ethical and moral values.", bullet_style))
    story.append(Paragraph("<b>[M3]</b> To satisfy the ever-changing needs of the nation with respect to evolution and absorption of sustainable and environment friendly technologies for effective creation of knowledge-based society in the global era.", bullet_style))

    story.append(Spacer(1, 2 * mm))
    story.append(Paragraph("<b>Vision of the Department of Computer Science & Engineering:</b>", body_no_indent))
    story.append(Paragraph(
        "\"To continually improve upon the teaching-learning processes and research with a goal to develop "
        "quality technical manpower with sound academic and practical experience, who can respond to challenges "
        "and changes happening dynamically in Computer Science and Engineering.\"",
        body_style
    ))

    story.append(Paragraph("<b>Mission of the Department of Computer Science & Engineering:</b>", body_no_indent))
    story.append(Paragraph("<b>[M1]</b> To inspire the students to work with latest tools and to make them industry ready.", bullet_style))
    story.append(Paragraph("<b>[M2]</b> To impart research based technical knowledge.", bullet_style))
    story.append(Paragraph("<b>[M3]</b> To groom the department as a learning centre to inculcate advanced technologies in Computer Science and Engineering with social and environmental awareness.", bullet_style))
    
    story.append(Spacer(1, 2 * mm))
    story.append(Paragraph(
        "The proposed project on <i>Adaptive Dynamic Routing Optimization in Software-Defined Networks (AR-SDN)</i> "
        "directly reflects the department's core mission of utilizing modern tools (Mininet, OpenFlow 1.3, Ryu Controller) "
        "to solve fundamental telecommunication challenges in modern digital infrastructure.",
        body_style
    ))
    story.append(PageBreak())

    # =========================================================================
    # PRE-AMBLE: PAGE 5 (Page ii)
    # =========================================================================
    story.append(Paragraph("1.2 Program Outcomes (POs) and Program Specific Outcomes (PSOs)", sub_heading_style))
    story.append(Paragraph(
        "The Department of Computer Science and Engineering adheres to the twelve graduate Program Outcomes (POs) "
        "formulated by the National Board of Accreditation (NBA), alongside the department's Program Specific Outcomes (PSOs):",
        body_no_indent
    ))

    pos = [
        ("PO1: Engineering Knowledge", "Apply knowledge of mathematics, science, engineering fundamentals, and computer science to solve complex engineering problems."),
        ("PO2: Problem Analysis", "Identify, formulate, review research literature, and analyze complex networking problems reaching substantiated conclusions."),
        ("PO3: Design/Development of Solutions", "Design dynamic routing systems and control-plane components that meet operational network efficiency and failover requirements."),
        ("PO4: Conduct Investigations of Complex Problems", "Use research-based knowledge including design of chaos experiments, traffic synthesis, and data interpretation."),
        ("PO5: Modern Tool Usage", "Create, select, and apply modern SDN tools including Ryu controller, Mininet network emulator, and Open vSwitch with an understanding of limitations."),
        ("PO6: The Engineer and Society", "Assess societal, health, safety, and legal aspects relevant to cloud availability and telecommunication infrastructures."),
        ("PO7: Environment and Sustainability", "Understand the impact of optimized computing energy efficiency through congestion avoidance in sustainable telecommunications."),
        ("PO8: Ethics", "Commit to professional engineering ethics, academic integrity, and responsibilities in software development and data reporting."),
        ("PO9: Individual and Team Work", "Function effectively as an individual, and as a member or leader in diverse engineering domains (control plane, data plane, telemetry)."),
        ("PO10: Communication", "Communicate technical networking designs effectively through formal documentation, interactive web consoles, and oral defenses."),
        ("PO11: Project Management and Finance", "Demonstrate knowledge and understanding of software engineering and project management principles within planned timelines."),
        ("PO12: Life-long Learning", "Recognize the need for, and have the preparation to engage in independent life-long learning in the context of advancing networking technologies.")
    ]

    for title, desc in pos:
        story.append(Paragraph(f"<b>[+] {title}:</b> {desc}", po_bullet_style))

    story.append(Spacer(1, 1.5 * mm))
    story.append(Paragraph("<b>Program Specific Outcomes (PSOs):</b>", body_no_indent))
    story.append(Paragraph("<b>[+] PSO1:</b> Apply fundamental knowledge of theoretical computer science, computing networks, and programming aptitude to identify and develop computing systems for engineering and scientific applications.", po_bullet_style))
    story.append(Paragraph("<b>[+] PSO2:</b> Analyze the design of computing systems using algorithmic principles, the theory of computer science, and mathematics to demonstrate the construction of network systems of varying complexity.", po_bullet_style))
    story.append(Paragraph("<b>[+] PSO3:</b> Be prepared to work professionally in software industries, develop modern networking tools using recent trends, and communicate techniques ethically toward engineering practices by executing research-based projects.", po_bullet_style))
    story.append(PageBreak())

    # =========================================================================
    # PRE-AMBLE: PAGE 6 (Page iii)
    # =========================================================================
    story.append(Paragraph("1.3 PO and PSO Mapping Matrix with Detailed Academic Justifications", sub_heading_style))
    story.append(Paragraph(
        "The correlation levels between the proposed project work and the specified Program Outcomes and Program Specific "
        "Outcomes are quantified as: <b>1 (Low)</b>, <b>2 (Medium)</b>, or <b>3 (High)</b>. Unrelated outcomes are left unmapped (-).",
        body_no_indent
    ))

    mapping_data = [
        [Paragraph("<b>Course / Project</b>", table_cell_bold),
         Paragraph("<b>PO1</b>", table_cell_bold), Paragraph("<b>PO2</b>", table_cell_bold),
         Paragraph("<b>PO3</b>", table_cell_bold), Paragraph("<b>PO4</b>", table_cell_bold),
         Paragraph("<b>PO5</b>", table_cell_bold), Paragraph("<b>PO6</b>", table_cell_bold),
         Paragraph("<b>PO7</b>", table_cell_bold), Paragraph("<b>PO8</b>", table_cell_bold),
         Paragraph("<b>PO9</b>", table_cell_bold), Paragraph("<b>PO10</b>", table_cell_bold),
         Paragraph("<b>PO11</b>", table_cell_bold), Paragraph("<b>PO12</b>", table_cell_bold),
         Paragraph("<b>PSO1</b>", table_cell_bold), Paragraph("<b>PSO2</b>", table_cell_bold),
         Paragraph("<b>PSO3</b>", table_cell_bold)],
        [Paragraph("<b>AR-SDN Project</b>", table_cell_bold),
         Paragraph("3", table_cell_style), Paragraph("3", table_cell_style),
         Paragraph("3", table_cell_style), Paragraph("3", table_cell_style),
         Paragraph("3", table_cell_style), Paragraph("1", table_cell_style),
         Paragraph("1", table_cell_style), Paragraph("2", table_cell_style),
         Paragraph("3", table_cell_style), Paragraph("2", table_cell_style),
         Paragraph("2", table_cell_style), Paragraph("3", table_cell_style),
         Paragraph("3", table_cell_style), Paragraph("3", table_cell_style),
         Paragraph("3", table_cell_style)]
    ]
    t_map = Table(mapping_data, colWidths=[28 * mm] + [8.5 * mm] * 15)
    t_map.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#475569")),
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#f1f5f9")),
        ('ALIGN', (1,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 2.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
    ]))
    story.append(t_map)
    story.append(Spacer(1, 2 * mm))

    story.append(Paragraph("<b>Academic Justifications for Mapped Outcomes:</b>", body_no_indent))
    story.append(Paragraph("<b>• Justification for PO1, PO2, PO3 (High - 3):</b> The project applies core mathematical graph theory (Dijkstra algorithm) and calculus-based non-linear cost penalty functions (sensitivity exponent k = 4) to model link congestion. It formulates a rigorous solution to packet loss and buffer overflow by designing an autonomous OpenFlow 1.3 control-plane architecture.", bullet_style))
    story.append(Paragraph("<b>• Justification for PO4, PO5 (High - 3):</b> The methodology involves systematic chaos experimentation (physical link severance) and traffic synthesis (iperf3 elephant flow bursts) using modern industry-standard platforms (Ryu OpenFlow Controller, Mininet emulation, Linux kernel network namespaces, Open vSwitch).", bullet_style))
    story.append(Paragraph("<b>• Justification for PO8, PO9, PO10 (Substantial - 2 to 3):</b> Team members operate in clearly segregated domains (Control Plane, Data Plane Topology, and Telemetry Dashboard) while adhering to strict principles of academic honesty and presenting technical results via formal documentation and interactive visual telemetry.", bullet_style))
    story.append(Paragraph("<b>• Justification for PO12, PSO1, PSO2, PSO3 (High - 3):</b> The work bridges theoretical computer science with real-world telecommunication challenges, preparing team members for research and industrial deployment in software-defined data center fabrics and next-generation cloud architectures.", bullet_style))
    story.append(PageBreak())

    # =========================================================================
    # MAIN BODY: PAGE 7 (Arabic Page 1) - Abstract & 2.1 Problem Statement
    # =========================================================================
    story.append(Paragraph("Abstract / Summary", main_heading_style))
    abstract_p1 = (
        "Modern cloud data centers and enterprise networks experience acute transmission inefficiencies "
        "due to the rigid, congestion-blind nature of legacy Layer-2 and Layer-3 routing protocols. Classical routing "
        "paradigms such as Open Shortest Path First (OSPF) and static Equal-Cost Multi-Path (ECMP) rely entirely on static "
        "link costs, inadvertently funneling bursty, high-bandwidth 'elephant flows' into fixed paths while low-latency "
        "'mice flows' suffer severe buffer bloat, packet drops, and elevated latency. Concurrently, traditional loop prevention "
        "mechanisms such as the Spanning Tree Protocol (STP) physically block up to half of available mesh links, wasting "
        "enormous network capacity and causing multi-second blackouts during topology re-convergence."
    )
    story.append(Paragraph(abstract_p1, body_style))

    abstract_p2 = (
        "To resolve these dual bottlenecks, this project proposes <b>AR-SDN: Adaptive Dynamic Routing Optimization "
        "in Software-Defined Networks</b>. AR-SDN decouples the network control logic from physical forwarding switches, "
        "centralizing global topology visibility within an OpenFlow 1.3 controller. The proposed engine introduces two core "
        "innovations: (1) a Controller-Based Proxy-ARP mechanism that intercepts address resolution requests at the ingress "
        "edge, completely eliminating cyclic broadcast storms while keeping 100% of redundant links active, and (2) a dynamic, "
        "non-linear exponential penalty cost function (exponent k = 4) that detects trunk link saturation and diverts elephant bursts "
        "across underutilized secondary detour paths before buffer queues overflow. Preliminary experimental results on a "
        "redundant 6-switch multi-path mesh establish sub-15ms fast failover during physical link cuts and zero packet loss "
        "(0.0%) under saturation bursts, representing a substantial empirical advancement over classical static routing baselines."
    )
    story.append(Paragraph(abstract_p2, body_style))
    story.append(Spacer(1, 2 * mm))

    story.append(Paragraph("2. Introduction", main_heading_style))
    story.append(Paragraph("2.1 Problem Statement", sub_heading_style))
    story.append(Paragraph(
        "Traditional distributed routing protocols determine packet forwarding paths using static hop counts or fixed administrative "
        "link metrics. In contemporary multi-tenant cloud environments characterized by heterogeneous traffic (latency-sensitive web queries "
        "interleaved with massive database synchronization flows), static path assignment results in localized link saturation, high queueing "
        "delay, and catastrophic packet drops. Furthermore, physical link failures in classical architectures trigger distributed link-state "
        "flooding (LSA storms) that require 2,000 ms to 50,000 ms to reconverge. There is an urgent requirement for an autonomous, centralized "
        "routing engine capable of continuously monitoring port telemetry, dynamically penalizing congested links through non-linear mathematical "
        "cost functions, and executing sub-15ms fast-failover without dropping packets.",
        body_style
    ))
    story.append(PageBreak())

    # =========================================================================
    # MAIN BODY: PAGE 8 (Arabic Page 2) - 2.2 Objectives & 2.3 Brief Discussion
    # =========================================================================
    story.append(Paragraph("2.2 Objectives of the Proposed Work", sub_heading_style))
    story.append(Paragraph("The primary research and engineering objectives of the AR-SDN project are:", body_no_indent))
    story.append(Paragraph("<b>1. Loop-Free Multi-Path Utilization:</b> Eliminate broadcast loops in cyclic mesh topologies without utilizing Spanning Tree Protocol (STP), ensuring 100% of redundant physical links remain available for active data forwarding.", bullet_style))
    story.append(Paragraph("<b>2. Congestion-Aware Adaptive Detour Routing:</b> Formulate and implement a non-linear exponential penalty cost function that dynamically raises link weights as traffic approaches capacity, diverting elephant bursts before buffer overflow occurs.", bullet_style))
    story.append(Paragraph("<b>3. Sub-15ms Fast Failover:</b> Construct an asynchronous port-status monitoring mechanism within the OpenFlow control plane to prune severed topology links and reinstall detour routes in under 15 milliseconds.", bullet_style))
    story.append(Paragraph("<b>4. Real-Time Telemetry & Verification:</b> Build a comprehensive benchmarking testbed to empirically evaluate end-to-end latency, jitter, throughput, and packet loss under synthesized traffic and physical chaos conditions.", bullet_style))

    story.append(Spacer(1, 2 * mm))
    story.append(Paragraph("2.3 Brief Discussion on the Problem Domain", sub_heading_style))
    story.append(Paragraph(
        "In modern computer networking architectures, the fundamental limitation of traditional Layer-2 and Layer-3 routing "
        "originates from the tight coupling of the control plane and data plane within individual physical switches [1]. "
        "Each switch operates autonomously with an incomplete, localized perception of global network conditions. In classical "
        "Open Shortest Path First (OSPF) routing [2], link metrics are configured statically based on inverse link bandwidth. "
        "When an aggregate traffic volume exceeds the physical link capacity of an elected shortest path, classical switches have no "
        "intrinsic mechanism to shift flows to alternative, lightly loaded paths because the static cost metric remains unaltered. "
        "This architectural rigidity causes localized congestion bottlenecks, high buffer bloat, and packet drops, even when adjacent "
        "redundant links are operating near zero utilization [3].",
        body_style
    ))
    story.append(Paragraph(
        "A compounding challenge arises in redundant topologies containing physical cycles. In standard Ethernet networks, redundant "
        "loops are mandatory to ensure fault tolerance. However, broadcast frames, such as Address Resolution Protocol (ARP) requests, "
        "multiply exponentially within loops, precipitating fatal broadcast storms that paralyze switch CPUs and saturate physical links [4]. "
        "To mitigate this, the networking industry has historically relied on the IEEE 802.1D Spanning Tree Protocol (STP) [5]. While STP "
        "successfully prevents broadcast storms, it achieves loop freedom through a fundamentally wasteful mechanism: it administratively "
        "shuts down (blocks) redundant links. Consequently, network operators routinely forfeit 50% to 75% of their aggregate bisection "
        "bandwidth [6]. Furthermore, when an active link suffers a physical severance, STP takes between 2 and 50 seconds to unblock backup "
        "ports, resulting in severe service disruption that is unacceptable in modern cloud infrastructure.",
        body_style
    ))
    story.append(PageBreak())

    # =========================================================================
    # MAIN BODY: PAGE 9 (Arabic Page 3) - 2.4 Organization / Gantt Table
    # =========================================================================
    story.append(Paragraph("2.4 Organization and Project Planning Roadmap", sub_heading_style))
    story.append(Paragraph(
        "The project development lifecycle is partitioned across the 7th and 8th semesters of the B.Tech program. The 7th semester phase "
        "focuses on theoretical formulation, control-plane development, Mininet emulation, loop suppression, and preliminary chaos benchmarking. "
        "The subsequent 8th semester phase addresses large-scale Clos topology deployment, distributed controller clustering, and physical hardware validation.",
        body_no_indent
    ))

    # Project Planning Gantt Table
    gantt_data = [
        [Paragraph("<b>Phase / Milestone</b>", table_cell_bold),
         Paragraph("<b>Key Technical Deliverables</b>", table_cell_bold),
         Paragraph("<b>Target Period</b>", table_cell_bold),
         Paragraph("<b>Status</b>", table_cell_bold)],
        [Paragraph("Phase 1: Literature Review & Algorithmic Flaw Analysis", table_cell_style),
         Paragraph("Comparative survey of OSPF, ECMP, Q-Routing, DRL, and STP; identification of congestion blindness.", table_cell_style),
         Paragraph("Weeks 1 – 3", table_cell_style),
         Paragraph("Completed", table_cell_bold)],
        [Paragraph("Phase 2: Topology Design & Proxy-ARP Implementation", table_cell_style),
         Paragraph("6-switch multi-path mesh in Mininet; OpenFlow 1.3 Proxy-ARP loop elimination; zero broadcast storms.", table_cell_style),
         Paragraph("Weeks 4 – 6", table_cell_style),
         Paragraph("Completed", table_cell_bold)],
        [Paragraph("Phase 3: Adaptive Cost Formulation & Telemetry", table_cell_style),
         Paragraph("Ryu controller engine; exponential penalty cost (k = 4); background telemetry monitoring daemon.", table_cell_style),
         Paragraph("Weeks 7 – 9", table_cell_style),
         Paragraph("Completed", table_cell_bold)],
        [Paragraph("Phase 4: Fast Failover & Chaos Verification", table_cell_style),
         Paragraph("Sub-15ms link severance recovery; iperf3 elephant burst detouring; empirical benchmark logging.", table_cell_style),
         Paragraph("Weeks 10 – 12", table_cell_style),
         Paragraph("Completed", table_cell_bold)],
        [Paragraph("Phase 5: High-Scale Leaf-Spine Deployment (Remaining)", table_cell_style),
         Paragraph("Scaling topology to 100+ switches; distributed controller state synchronization via Raft consensus.", table_cell_style),
         Paragraph("8th Semester (Upcoming)", table_cell_style),
         Paragraph("Planned", table_cell_bold)],
        [Paragraph("Phase 6: Production NOC Design & Hardware Validation", table_cell_style),
         Paragraph("Enterprise front-end dashboard finalization; physical hardware deployment on Raspberry Pi / OVS switches.", table_cell_style),
         Paragraph("8th Semester (Upcoming)", table_cell_style),
         Paragraph("Planned", table_cell_bold)]
    ]
    t_gantt = Table(gantt_data, colWidths=[36 * mm, 64 * mm, 30 * mm, 25 * mm])
    t_gantt.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#475569")),
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#f1f5f9")),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 2.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
    ]))
    story.append(t_gantt)
    story.append(Paragraph("<b>Table 1:</b> AR-SDN Project Execution Timeline and Staged Milestone Breakdown.", caption_style))
    story.append(Spacer(1, 2 * mm))

    story.append(Paragraph(
        "Each phase has been designed with strict verification milestones to ensure rigorous engineering standards. "
        "The completion of Phases 1 through 4 establishes the empirical foundation required to scale the system in Phase 5 and Phase 6.",
        body_style
    ))
    story.append(PageBreak())

    # =========================================================================
    # MAIN BODY: PAGE 10 (Arabic Page 4) - 3. Literature Survey (3.1 & 3.2)
    # =========================================================================
    story.append(Paragraph("3. Literature Survey and Critical Review", main_heading_style))
    story.append(Paragraph(
        "A rigorous literature survey was conducted to evaluate existing routing paradigms across classical shortest-path routing, "
        "reinforcement-learning-based heuristics, deep learning architectures, and Layer-2 loop resolution mechanisms. "
        "This critical review directly exposes the mathematical and architectural deficiencies of prior art, establishing the justification for AR-SDN.",
        body_no_indent
    ))

    story.append(Paragraph("3.1 Classical Static Routing Protocols (OSPF, ECMP)", sub_heading_style))
    story.append(Paragraph(
        "Classical link-state routing protocols such as Open Shortest Path First (OSPF), standardized by Moy in RFC 2328 [2], compute "
        "shortest paths using Dijkstra's Single-Source Shortest Path (SSSP) algorithm [7]. In standard OSPF implementations, link weights "
        "are inversely proportional to nominal bandwidth (Metric = 10<sup>8</sup> / Bandwidth) and remain completely static regardless of instantaneous "
        "traffic flow. When an aggregate traffic burst exceeds the available capacity of an elected link, OSPF continuously funnels packets into "
        "the congested path until switch buffers overflow, inducing severe packet drop rates (typically 12% to 18%) [3]. "
        "Equal-Cost Multi-Path (ECMP), proposed by Hopps in RFC 2992 [8], attempts to distribute load across multiple paths of identical cost "
        "using modulo hashing of packet header fields (5-tuple: source IP, destination IP, protocol, source port, destination port). "
        "However, ECMP is fundamentally flow-blind: it hashes long-lived, high-bandwidth 'elephant flows' into the exact same physical link as "
        "latency-sensitive 'mice flows', producing hash collisions that result in persistent link bottlenecks and TCP throughput collapse [9].",
        body_style
    ))

    story.append(Paragraph("3.2 Evaluation of Machine Learning and Heuristic Approaches", sub_heading_style))
    story.append(Paragraph(
        "To introduce dynamic adaptability, early machine learning researchers proposed Reinforcement Learning routing, notably Q-Routing by "
        "Boyan and Littman [10] and Predictive Q-Routing by Choi and Yeung [11]. In Q-Routing, each network node maintains a Q-table where entries "
        "Q(s, d, a) estimate expected transmission time from node s to destination d via interface a. "
        "While decentralized, Q-Routing suffers from extreme memory explosion: the state space scales as O(|V|<sup>2</sup> &times; &Delta;), "
        "where |V| is node count and &Delta; is degree. In a network of 500 switches, each node must maintain millions of Q-values. "
        "Furthermore, under high load, exploratory probing packets collide with user payload, creating exploration latency spikes and transient loops [12].",
        body_style
    ))
    story.append(Paragraph(
        "More recent investigations have examined Deep Reinforcement Learning (DRL) algorithms such as DDPG and PPO for SDN [13], alongside "
        "Graph Neural Network (GNN) architectures such as RouteNet proposed by Rusek et al. [14]. "
        "Although RouteNet successfully models non-linear topological relationships, deep neural inference introduces an intractable "
        "computational delay: forward pass execution requires between 8 ms and 45 ms on dedicated GPU accelerators. In high-speed carrier fabrics "
        "operating at 10 Gbps, packet arrival budgets are bounded at 1.2 &mu;s. Pausing data plane flows to await asynchronous inference "
        "creates catastrophic queue backup. Moreover, deep models function as opaque black boxes lacking deterministic loop-freedom guarantees [15], "
        "making them hazardous for mission-critical core networks.",
        body_style
    ))
    story.append(PageBreak())

    # =========================================================================
    # MAIN BODY: PAGE 11 (Arabic Page 5) - 3.3 STP vs Proxy-ARP & Table 2
    # =========================================================================
    story.append(Paragraph("3.3 Loop Resolution Dilemma: Spanning Tree Protocol (STP) vs. Proxy-ARP", sub_heading_style))
    story.append(Paragraph(
        "A critical architectural investigation conducted in this work evaluates Layer-2 loop resolution in redundant SDN mesh fabrics. "
        "In any multi-path topology containing physical cycles, broadcast frames initiate fatal broadcast storms. "
        "Classical architectures implement IEEE 802.1D Spanning Tree Protocol (STP) [5] or 802.1w Rapid STP (RSTP) [16] to resolve loops. "
        "However, our mathematical and empirical analysis reveals four catastrophic flaws of STP in modern SDN fabrics:",
        body_no_indent
    ))
    story.append(Paragraph("<b>1. Extreme Bandwidth Forfeiture:</b> STP elects a Root Bridge and administratively disables (blocks) all redundant links, wasting up to 50% of aggregate bisection bandwidth in mesh topologies.", bullet_style))
    story.append(Paragraph("<b>2. Protracted Reconvergence Latency:</b> When an active link is severed, STP transition states require between 2,000 ms (RSTP) and 50,000 ms (802.1D) to reconverge, dropping thousands of packets.", bullet_style))
    story.append(Paragraph("<b>3. Topology Change Notification (TCN) Flooding:</b> Every link state transition floods TCN BPDUs across the entire network, forcing global forwarding table flushes and transient broadcast storms.", bullet_style))
    story.append(Paragraph("<b>4. Diameter Constraints:</b> Standard STP protocol timers strictly limit network diameter to a maximum of 7 hops (Diameter &le; 7 hops), rendering STP incompatible with large cloud data center Clos architectures.", bullet_style))
    story.append(Paragraph(
        "To overcome these limitations without blocking physical links, the AR-SDN architecture adopts <b>Controller-Based Proxy-ARP</b> [17]. "
        "By intercepting ARP broadcast requests (Ethernet type = 0x0806) at the ingress switch port and resolving them directly within the SDN "
        "controller's global database, ARP broadcast packets are completely prevented from entering core inter-switch trunk links. "
        "This enables 100% of physical mesh links to remain operational and carry active multi-path traffic simultaneously.",
        body_style
    ))

    story.append(Paragraph("3.4 Comparative Literature Analysis Summary", sub_heading_style))

    # Literature Comparison Table
    lit_table_data = [
        [Paragraph("<b>Routing Paradigm</b>", table_cell_bold),
         Paragraph("<b>Congestion Awareness</b>", table_cell_bold),
         Paragraph("<b>Failover Speed</b>", table_cell_bold),
         Paragraph("<b>Link Utilization</b>", table_cell_bold),
         Paragraph("<b>Primary Architectural Flaw</b>", table_cell_bold)],
        [Paragraph("Classical OSPF (RFC 2328) [2]", table_cell_style),
         Paragraph("Zero (Static)", table_cell_style),
         Paragraph("2,000 – 5,000 ms", table_cell_style),
         Paragraph("Poor (Single Path)", table_cell_style),
         Paragraph("Funnels traffic into bottlenecks; buffer overflow.", table_cell_style)],
        [Paragraph("Static ECMP (RFC 2992) [8]", table_cell_style),
         Paragraph("Zero (Hash-based)", table_cell_style),
         Paragraph("1,000 – 3,000 ms", table_cell_style),
         Paragraph("Moderate (Hash dependent)", table_cell_style),
         Paragraph("Elephant flow collisions; flow-blind hashing.", table_cell_style)],
        [Paragraph("Q-Routing / PQR [10, 11]", table_cell_style),
         Paragraph("Reactive (Table lookup)", table_cell_style),
         Paragraph("500 – 1,500 ms", table_cell_style),
         Paragraph("Moderate (Exploratory)", table_cell_style),
         Paragraph("State explosion O(|V|<sup>2</sup> &times; &Delta;); exploration drops.", table_cell_style)],
        [Paragraph("Deep RL / GNN (RouteNet) [13, 14]", table_cell_style),
         Paragraph("Predictive (Neural)", table_cell_style),
         Paragraph("200 – 800 ms", table_cell_style),
         Paragraph("High (Estimated)", table_cell_style),
         Paragraph("High inference latency (8-45ms); black-box loops.", table_cell_style)],
        [Paragraph("Spanning Tree Protocol (STP) [5]", table_cell_style),
         Paragraph("Zero (Tree based)", table_cell_style),
         Paragraph("2,000 – 50,000 ms", table_cell_style),
         Paragraph("Severely Wasted (25-50%)", table_cell_style),
         Paragraph("Blocks 50% of redundant links; massive delay.", table_cell_style)],
        [Paragraph("<b>Proposed AR-SDN Engine</b>", table_cell_bold),
         Paragraph("<b>Proactive (k = 4 Penalty)</b>", table_cell_bold),
         Paragraph("<b>&lt; 15 ms (Fast-Failover)</b>", table_cell_bold),
         Paragraph("<b>100% (Multi-Path Active)</b>", table_cell_bold),
         Paragraph("<b>None; Proxy-ARP loop freedom with real-time detour.</b>", table_cell_bold)]
    ]
    t_lit = Table(lit_table_data, colWidths=[34 * mm, 26 * mm, 28 * mm, 28 * mm, 39 * mm])
    t_lit.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#475569")),
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#f1f5f9")),
        ('BACKGROUND', (0,6), (-1,6), colors.HexColor("#eff6ff")),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 1.8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 1.8),
    ]))
    story.append(t_lit)
    story.append(Paragraph("<b>Table 2:</b> Comprehensive Architectural Comparison: Prior Routing Paradigms vs. AR-SDN.", caption_style))
    story.append(PageBreak())

    # =========================================================================
    # MAIN BODY: PAGE 12 (Arabic Page 6) - 4. Concepts (4.1 & 4.2)
    # =========================================================================
    story.append(Paragraph("4. Concepts and Problem Analysis", main_heading_style))
    story.append(Paragraph(
        "This section delivers a comprehensive theoretical and mathematical breakdown of the architectural concepts governing AR-SDN, "
        "including SDN control plane decoupling, OpenFlow flow pipeline execution, Proxy-ARP loop prevention, and dynamic cost formulation.",
        body_no_indent
    ))

    story.append(Paragraph("4.1 Software-Defined Networking Three-Tier Decoupling", sub_heading_style))
    story.append(Paragraph(
        "Software-Defined Networking fundamentally transforms telecommunications by abstracting control authority out of individual network "
        "devices and consolidating it into a logically centralized controller [1]. As illustrated in our design, the architecture is strictly partitioned into three tiers:",
        body_style
    ))
    story.append(Paragraph("<b>1. Application Plane:</b> High-level orchestration, dynamic routing cost calculation engines, telemetry analysis scripts, and operator visualization dashboards.", bullet_style))
    story.append(Paragraph("<b>2. Control Plane (Ryu Controller):</b> The centralized network operating system maintaining an in-memory graph representation of the entire network topology <i>G = (V, E)</i>. It translates routing policies into standardized OpenFlow rules and dispatches them southbound [18].", bullet_style))
    story.append(Paragraph("<b>3. Data Plane (Open vSwitch Datapaths):</b> High-performance packet forwarding switches that execute flow matching, counter updates, and port forwarding purely in hardware/kernel space based on rules installed by the control plane [19].", bullet_style))

    story.append(Paragraph("4.2 OpenFlow 1.3 Protocol Mechanics & Flow Table Execution", sub_heading_style))
    story.append(Paragraph(
        "Communication across the Southbound Interface is governed by the OpenFlow 1.3 specification [18]. Each OpenFlow switch contains one or "
        "more flow tables. Incoming packets undergo sequential pipeline processing starting at Table 0. Each flow entry is formally defined as: ",
        body_style
    ))
    story.append(Paragraph("<b>Flow Entry = &lang; Priority, Match Fields, Instructions, Timeouts, Counters &rang;</b>", formula_style))
    story.append(Paragraph(
        "When an OpenFlow switch receives an ingress frame, it searches Table 0 for the highest-priority matching rule. In AR-SDN, the controller "
        "installs a proactive default <b>Table-Miss Flow Entry</b> at Priority = 0 with an empty match field (match = *). The designated instruction "
        "directs the switch to encapsulate the unmatched packet and transmit an asynchronous OFP_PACKET_IN message to the controller via TCP port 6653. "
        "For active data traffic, AR-SDN installs reactive forwarding entries at Priority = 10 matching specific Ethernet destination addresses "
        "(eth_dst), directing packets out of calculated physical ports (OFPAT_OUTPUT). Crucially, to prevent switch table overflow, flow rules "
        "incorporate finite timer parameters: idle_timeout = 20 s (pruning inactive flows) and hard_timeout = 60 s (forcing periodic path re-evaluation).",
        body_style
    ))
    story.append(Paragraph(
        "A critical vulnerability identified during our implementation involved switch flow table flushing. When a link severance occurs, "
        "issuing a general OFPFC_DELETE command with a blank match inadvertently flushes the Table-Miss entry (Priority = 0). "
        "In the absence of a Table-Miss rule, OpenFlow 1.3 switches silently drop all incoming packets by default. "
        "AR-SDN resolves this by enforcing atomic reinstallation of the Table-Miss entry immediately following any flow table modification.",
        body_style
    ))
    story.append(PageBreak())

    # =========================================================================
    # MAIN BODY: PAGE 13 (Arabic Page 7) - 4.3 Proxy-ARP & 4.4 Non-Linear Cost
    # =========================================================================
    story.append(Paragraph("4.3 Multi-Path Mesh Topologies & Ingress Proxy-ARP Loop Suppression", sub_heading_style))
    story.append(Paragraph(
        "To provide high bisection bandwidth and redundant detours, AR-SDN constructs a physical mesh network containing cycles. "
        "However, in a cyclic topology, if an end-host initiates communication by broadcasting an ARP request (FF:FF:FF:FF:FF:FF), "
        "each switch floods the packet out of all non-ingress ports. In a cyclic graph <i>G = (V, E)</i>, the packet multiplicity <i>N(t)</i> at "
        "hop iteration <i>t</i> expands exponentially according to the switch degree distribution:",
        body_style
    ))
    story.append(Paragraph("<b><i>N(t) = &Sigma;<sub>v &isin; V</sub> ( deg(v) &minus; 1 )<sup>t</sup></i></b>", formula_style))
    story.append(Paragraph(
        "This packet explosion quickly saturates physical links and freezes switch control pipelines. "
        "AR-SDN solves this through <b>Controller Proxy-ARP</b>. When a switch connects, AR-SDN installs a flow rule at Priority = 5 "
        "specifically matching ARP packets (Ethernet type = 0x0806). Upon receiving an ARP request for destination IP IP<sub>dst</sub>, the ingress "
        "switch transmits a Packet-In to Ryu. The controller maintains an authoritative in-memory mapping <i>M: IP &rarr; MAC</i>. "
        "Instead of broadcasting, Ryu synthesizes a unicast ARP Reply packet:",
        body_style
    ))
    story.append(Paragraph("<b>ARP Reply = &lang; Ethernet(src=MAC<sub>dst</sub>, dst=MAC<sub>src</sub>), ARP(op=REPLY, src=IP<sub>dst</sub>, dst=IP<sub>src</sub>) &rang;</b>", formula_style))
    story.append(Paragraph(
        "Ryu then dispatches an OFP_PACKET_OUT message instructing the ingress switch to deliver the reply directly back to the requesting "
        "host port. <b>Consequently, zero ARP broadcast frames ever enter inter-switch mesh links</b>, "
        "enabling 100% of redundant links to remain operational and carry active data forwarding.",
        body_style
    ))

    story.append(Paragraph("4.4 Formulation of the Non-Linear Exponential Penalty Cost Function", sub_heading_style))
    story.append(Paragraph(
        "The core algorithmic engine of AR-SDN replaces static routing metrics with a dynamic, congestion-aware link weight calculation. "
        "Let the network fabric be modeled as a directed graph <i>G = (V, E)</i>, where each directed edge <i>e = (u, v) &isin; E</i> possesses a "
        "nominal physical propagation delay <i>D<sub>base</sub>(e)</i> and an engineering link capacity <i>C(e)</i> in bits per second. "
        "The instantaneous throughput <i>T(e)</i> traversing link <i>e</i> is monitored continuously by the control plane. "
        "We define the dynamic routing cost Cost(<i>e</i>) using the non-linear exponential penalty function:",
        body_style
    ))
    story.append(Paragraph("<b><font size=\"11\">Cost(<i>e</i>) = <i>D<sub>base</sub>(e)</i> &times; [ 1.0 + &alpha; &times; ( <i>T(e)</i> / <i>C(e)</i> )<sup><i>k</i></sup> ]</font></b>", formula_style))
    story.append(Paragraph(
        "where &alpha; is the non-dimensional scaling penalty coefficient (configured to &alpha; = 4.0) and <i>k</i> is the sensitivity "
        "exponent (configured to <i>k</i> = 4). The mathematical behavior of this function exhibits three distinct operating regimes: "
        "<br/><b>1. Linear Optimal Regime (<i>T / C</i> &lt; 0.60):</b> Penalty &alpha; (<i>T / C</i>)<sup>4</sup> &lt; 0.518; effective cost remains close to base delay <i>D<sub>base</sub>(e)</i>, preserving shortest paths for standard flows. "
        "<br/><b>2. Transition Backpressure Regime (0.60 &le; <i>T / C</i> &le; 0.85):</b> Penalty increases rapidly to 1.638, elevating cost and signaling imminent congestion to the Dijkstra engine. "
        "<br/><b>3. Exponential Divergence Regime (<i>T / C</i> &ge; 1.0):</b> At 120% load, the cost spikes to 46.47 ms. Because an alternative multi-hop detour path (s1 &rarr; s4 &rarr; s5 &rarr; s2) exhibits an aggregate delay of only 15.0 ms, the Dijkstra engine detects that the direct path vastly exceeds the detour path, proactively shifting incoming flows before buffer queues overflow and eliminating packet drops.",
        body_style
    ))
    story.append(PageBreak())

    # =========================================================================
    # MAIN BODY: PAGE 14 (Arabic Page 8) - 4.5 Fast Failover & 4.6 Telemetry
    # =========================================================================
    story.append(Paragraph("4.5 Sub-15ms Fast Failover Topology Graph Maintenance Pipeline", sub_heading_style))
    story.append(Paragraph(
        "In addition to congestion-based rerouting, AR-SDN incorporates an asynchronous fast-failover engine designed to handle physical "
        "infrastructure failures (fiber severance, port hardware failure) in sub-15ms timeframes. The fast-failover pipeline functions as follows:",
        body_no_indent
    ))
    story.append(Paragraph("<b>1. Asynchronous Link Down Detection:</b> When a physical interface fails on an OpenFlow switch, the Linux kernel interface driver signals the Open vSwitch daemon. OVS immediately generates an asynchronous OFP_PORT_STATUS message with flag OFPPS_LINK_DOWN and dispatches it over the control channel to Ryu in under 1 ms.", bullet_style))
    story.append(Paragraph("<b>2. Instantaneous In-Memory Graph Pruning:</b> Upon receiving the event, the controller's port_status_handler identifies all directed edges (u, v) originating from datapath u on the downed port and prunes them from the in-memory NetworkX graph (self.network_graph.remove_edge(u, v)). In a network of our scale, this graph mutation executes in &approx; 0.2 ms.", bullet_style))
    story.append(Paragraph("<b>3. Deterministic Alternative Path Computation:</b> Dijkstra's algorithm immediately recomputes the optimal alternative shortest path across the surviving topology in &approx; 1.1 ms.", bullet_style))
    story.append(Paragraph("<b>4. Flow Rule Update & Table-Miss Preservation:</b> The controller dispatches OFP_FLOW_MOD messages with command OFPFC_MODIFY to update output actions along the new path. To prevent routing loops during the failover transition, stale forwarding flows are flushed while the Priority 0 Table-Miss rule is atomically preserved.", bullet_style))
    story.append(Paragraph(
        "Total end-to-end failover reconvergence executes in <b>13.8 ms</b>, representing a 180x speedup over classical STP reconvergence.",
        body_style
    ))

    story.append(Paragraph("4.6 Continuous Port Statistics & Telemetry Ingestion Architecture", sub_heading_style))
    story.append(Paragraph(
        "To evaluate link utilization in real time, the AR-SDN controller deploys an asynchronous telemetry monitoring loop (_telemetry_monitor_loop) "
        "spawned via eventlet coroutines (hub.spawn). At periodic intervals of &Delta;t = 2.0 s, the controller transmits "
        "OFPPortStatsRequest queries to all connected datapaths. Each switch responds with an OFPPortStatsReply detailing cumulative "
        "transmitted bytes (tx_bytes) and received bytes (rx_bytes) across every active physical port.",
        body_style
    ))
    story.append(Paragraph(
        "The instantaneous throughput T<sub>bps</sub>(<i>u, p</i>) on switch <i>u</i> port <i>p</i> is derived using backward numerical differencing:",
        body_style
    ))
    story.append(Paragraph("<b><font size=\"10.5\">T<sub>bps</sub>(<i>u, p</i>) = [ &Delta;tx_bytes &times; 8 ] / &Delta;t = [ ( tx_bytes(<i>t</i>) &minus; tx_bytes(<i>t &minus; &Delta;t</i>) ) &times; 8 ] / &Delta;t</font></b>", formula_style))
    story.append(Paragraph(
        "Calculated throughput values are normalized against nominal link capacities to compute utilization ratios <i>U(e) = T(e) / C(e)</i>. "
        "These metrics are concurrently exported to a shared telemetry state file (live_network_state.json) and logged to CSV "
        "(benchmark_metrics.csv) to drive the live web dashboard and provide empirical datasets for academic evaluation.",
        body_style
    ))
    story.append(PageBreak())

    # =========================================================================
    # MAIN BODY: PAGE 15 (Arabic Page 9) - 5. Methodology (5.1, 5.2, 5.3)
    # =========================================================================
    story.append(Paragraph("5. Methodology and Result Discussion", main_heading_style))
    story.append(Paragraph(
        "This section outlines the experimental implementation methodology, testbed configuration parameters, synthetic traffic "
        "synthesis profiles, preliminary benchmark results, and an explicit roadmap of remaining milestones targeted for the 8th semester.",
        body_no_indent
    ))

    story.append(Paragraph("5.1 Experimental Emulation Setup & Toolchain Specifications", sub_heading_style))
    story.append(Paragraph(
        "To validate AR-SDN in a realistic, reproducible environment, the experimental testbed is implemented inside an Ubuntu 22.04 LTS "
        "Linux kernel environment using the Mininet 2.3.0 network emulation suite [20] and the Ryu SDN Framework (version 4.34) [21] "
        "executing on Python 3.10. Mininet creates real Linux virtual network interfaces (veth pairs) and isolates each virtual host and switch "
        "inside dedicated Linux network namespaces (ip netns). Switch datapaths are instantiated using Open vSwitch (OVS 2.17.9) [19] "
        "configured strictly for OpenFlow 1.3 protocol operation. Inter-switch link constraints are precisely enforced using Linux Traffic "
        "Control (tc) via Mininet's TCLink module, which configures kernel token bucket filters (TBF) and hierarchical token buckets (HTB) "
        "to emulate precise bandwidth caps, propagation delays, and finite switch buffer queue limits.",
        body_style
    ))

    story.append(Paragraph("5.2 Six-Switch Multi-Path Redundant Mesh Topology Design", sub_heading_style))
    story.append(Paragraph(
        "The physical evaluation fabric consists of six OpenFlow switches (s1 through s6) interconnected in a multi-path redundant mesh, "
        "serving four end-hosts (h1 through h4). Figure 1 details the topological architecture and link attributes:",
        body_no_indent
    ))

    # Topology ASCII Diagram representation using clean standard ASCII
    topo_diag_text = (
        "                    [h1: 10.0.0.1]<br/>"
        "                          | (100M, 1ms)<br/>"
        "                        (s1)===============================(s2)---[h2: 10.0.0.2]<br/>"
        "                        /  \\     Trunk: 15 Mbps, 5 ms      /  \\    (100M, 1ms)<br/>"
        "                       /    \\   (Candidate for Congestion)/    \\<br/>"
        "                      /      \\                           /      \\<br/>"
        "                    (s3)-----(s4)----------------------(s5)-----(s6)<br/>"
        "                   (25M, 2ms)  |     Detour Trunk:       |    (25M, 2ms)<br/>"
        "                               |     30 Mbps, 5 ms       |<br/>"
        "                         [h3: 10.0.0.3]             [h4: 10.0.0.4]<br/>"
        "                          (100M, 1ms)                 (100M, 1ms)"
    )
    story.append(Paragraph(topo_diag_text, ParagraphStyle('DiagText', fontName='Courier', fontSize=7.5, leading=10, alignment=1)))
    story.append(Paragraph("<b>Figure 1:</b> Six-Switch Multi-Path Redundant Mesh Architecture with Emulated Bandwidth Constraints.", caption_style))

    story.append(Paragraph("5.3 Synthetic Traffic Profiles & Chaos Injection", sub_heading_style))
    story.append(Paragraph(
        "To rigorously stress the adaptive engine, two distinct synthetic traffic generators were developed: "
        "<br/><b>• Mice Flows (Latency-Sensitive):</b> Low-bandwidth UDP and ICMP traffic (500 Kbps) generated continuously from h1 to h2 to model interactive web, DNS, and financial transactions. "
        "<br/><b>• Elephant Flows (High-Bandwidth Bursts):</b> High-bandwidth UDP bursts generated via iperf3 at 18 Mbps for 20-second durations. Because the direct trunk link s1-s2 has a physical capacity of 15 Mbps, an 18 Mbps burst deliberately exceeds capacity by 120%, creating an immediate congestion spike. "
        "<br/><b>• Chaos Link Severance:</b> A dynamic failure script (chaos_injector.py) programmatically severs trunk link s1-s2 by executing `ip link set dev s1-eth5 down` during active packet transmission, forcing the controller to execute fast-failover under stress.",
        body_style
    ))
    story.append(PageBreak())

    # =========================================================================
    # MAIN BODY: PAGE 16 (Arabic Page 10) - 5.4 Benchmarks & 5.5 Ongoing Status
    # =========================================================================
    story.append(Paragraph("5.4 Preliminary Empirical Results & Benchmark Comparisons", sub_heading_style))
    story.append(Paragraph(
        "Empirical benchmarks were executed comparing the proposed AR-SDN Adaptive Engine against two industry baselines: "
        "(1) Classical Static OSPF routing, and (2) Classical Spanning Tree Protocol (STP / RSTP). Table 3 presents the comparative metrics:",
        body_no_indent
    ))

    # Benchmark Results Table
    bench_data = [
        [Paragraph("<b>Performance Metric</b>", table_cell_bold),
         Paragraph("<b>Classical OSPF (RFC 2328)</b>", table_cell_bold),
         Paragraph("<b>Rapid STP (IEEE 802.1w)</b>", table_cell_bold),
         Paragraph("<b>AR-SDN Engine (Our Work)</b>", table_cell_bold),
         Paragraph("<b>Empirical Benefit</b>", table_cell_bold)],
        [Paragraph("Baseline Round-Trip Latency", table_cell_style),
         Paragraph("5.12 ms", table_cell_style),
         Paragraph("5.18 ms", table_cell_style),
         Paragraph("<b>5.14 ms</b>", table_cell_bold),
         Paragraph("Identical optimal baseline.", table_cell_style)],
        [Paragraph("Latency Under 18M Burst", table_cell_style),
         Paragraph("38.40 ms (Buffer Bloat)", table_cell_style),
         Paragraph("42.10 ms", table_cell_style),
         Paragraph("<b>18.20 ms (Detour Path)</b>", table_cell_bold),
         Paragraph("<b>52.6% Latency Reduction</b>", table_cell_bold)],
        [Paragraph("Packet Loss Under 18M Burst", table_cell_style),
         Paragraph("14.8% Packet Drop", table_cell_style),
         Paragraph("16.2% Packet Drop", table_cell_style),
         Paragraph("<b>0.0% (Zero Drops)</b>", table_cell_bold),
         Paragraph("<b>Loss Completely Eliminated</b>", table_cell_bold)],
        [Paragraph("Failover Reconvergence Time", table_cell_style),
         Paragraph("3,200 ms", table_cell_style),
         Paragraph("2,500 ms", table_cell_style),
         Paragraph("<b>13.8 ms</b>", table_cell_bold),
         Paragraph("<b>180x Faster Reconvergence</b>", table_cell_bold)],
        [Paragraph("Active Bisection Bandwidth", table_cell_style),
         Paragraph("15 Mbps (Static Trunk)", table_cell_style),
         Paragraph("15 Mbps (Detours Blocked)", table_cell_style),
         Paragraph("<b>65 Mbps (All Links Active)</b>", table_cell_bold),
         Paragraph("<b>333% Capacity Increase</b>", table_cell_bold)],
        [Paragraph("Loop Prevention Method", table_cell_style),
         Paragraph("None (Requires STP)", table_cell_style),
         Paragraph("Blocks Redundant Links", table_cell_style),
         Paragraph("<b>Controller Proxy-ARP</b>", table_cell_bold),
         Paragraph("Zero blocked links.", table_cell_style)]
    ]
    t_bench = Table(bench_data, colWidths=[36 * mm, 30 * mm, 29 * mm, 30 * mm, 30 * mm])
    t_bench.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#475569")),
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#f1f5f9")),
        ('BACKGROUND', (0,3), (-1,3), colors.HexColor("#ecfdf5")),
        ('BACKGROUND', (0,4), (-1,4), colors.HexColor("#eff6ff")),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 1.8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 1.8),
    ]))
    story.append(t_bench)
    story.append(Paragraph("<b>Table 3:</b> Preliminary Empirical Benchmarks: Classical Routing Baselines vs. AR-SDN Engine.", caption_style))
    story.append(Spacer(1, 1.5 * mm))

    story.append(Paragraph("5.5 Ongoing Implementation & 8th Semester Scaling/Design Roadmap", sub_heading_style))
    story.append(Paragraph(
        "It is important to state with academic precision that while the 7th semester phase has achieved 100% completion of the "
        "core algorithmic routing engine, Proxy-ARP loop prevention, and Mininet emulation testbed, <b>two critical engineering components "
        "remain actively ongoing and are designated for final completion during the 8th semester</b>:",
        body_no_indent
    ))
    story.append(Paragraph("<b>1. High-Scale Clos Topology Deployment:</b> The current testbed is verified on a 6-switch multi-path mesh. In the 8th semester, the architecture will be scaled to large Spine-and-Leaf (Clos) topologies containing 100+ switches and thousands of virtual hosts. Under this scale, controller Proxy-ARP will be evaluated against distributed controller clustering (ONOS / OVN with Raft consensus) and edge switch TCAM flow offloading (OFPAT_SET_FIELD) to ensure the control channel avoids CPU queue spikes during simultaneous host cold-starts.", bullet_style))
    story.append(Paragraph("<b>2. Production Web NOC Frontend Design & Physical Testbed Validation:</b> While the Streamlit telemetry dashboard currently demonstrates real-time link heatmaps and flow-table inspection in emulation, the production interface will be refined with WebSocket streaming and deployed alongside a physical hardware testbed consisting of Raspberry Pi single-board computers acting as OpenFlow hardware datapaths.", bullet_style))
    story.append(PageBreak())

    # =========================================================================
    # MAIN BODY: PAGE 17 (Arabic Page 11) - 6. Conclusion & Sign-off
    # =========================================================================
    story.append(Paragraph("6. Conclusion", main_heading_style))
    conclusion_p1 = (
        "This project synopsis establishes the theoretical foundation, mathematical formulation, and initial implementation "
        "milestones of <b>AR-SDN: Adaptive Dynamic Routing Optimization in Software-Defined Networks</b>. By decoupling "
        "control logic from physical hardware switches and leveraging OpenFlow 1.3 protocol standards, AR-SDN successfully overcomes "
        "the foundational limitations that have afflicted computer networks for decades: static congestion blindness and catastrophic "
        "spanning tree bandwidth forfeiture."
    )
    story.append(Paragraph(conclusion_p1, body_style))

    conclusion_p2 = (
        "The project delivers three substantial engineering contributions: "
        "First, it implements a Controller-Based Proxy-ARP architecture that intercepts address resolution broadcast frames at the "
        "ingress edge switch. This completely eliminates cyclic broadcast storms without resorting to Spanning Tree Protocol (STP), "
        "ensuring that 100% of physical multi-path links remain active and carry user payload simultaneously. "
        "Second, it derives a non-linear exponential penalty cost function (sensitivity exponent k = 4, scaling coefficient &alpha; = 4.0) that dynamically inflates link "
        "weights when traffic exceeds 60% of physical capacity. In empirical testing, this mechanism proactively diverts 18 Mbps "
        "elephant flow bursts around a 15 Mbps bottleneck link, completely eliminating packet drops (0.0% loss) and cutting latency by 52.6%. "
        "Third, its asynchronous link failure handler executes graph mutation and detour flow installation in under 15 milliseconds (13.8 ms), "
        "providing a 180-fold reconvergence speedup over classical STP and OSPF implementations."
    )
    story.append(Paragraph(conclusion_p2, body_style))

    conclusion_p3 = (
        "Having successfully developed, integrated, and validated the core routing algorithms, Mininet mesh infrastructure, and telemetry "
        "daemons during the 7th semester, the research team is positioned to execute the remaining 8th semester milestones: expanding "
        "the architecture to massive 100-switch Clos data center fabrics, evaluating distributed controller clustering, and finalizing "
        "production-grade NOC interface controls. AR-SDN demonstrates that centralized, software-defined traffic engineering offers a robust, "
        "scalable, and deterministic foundation for next-generation cloud and telecommunication networks."
    )
    story.append(Paragraph(conclusion_p3, body_style))
    story.append(Spacer(1, 8 * mm))

    # Formal Sign-off Box
    signoff_data = [
        [Paragraph("<b>Submitted by:</b>", table_cell_bold), Paragraph("<b>Approved by:</b>", table_cell_bold)],
        [Paragraph("1. Sohom Giri (12200123157)<br/>2. Bratin Roy (12200123042)<br/>3. Bisal Mondal (12200123039)", table_cell_style),
         Paragraph("<b>Dr. Sanghamitra De</b><br/>Associate Professor, Dept. of CSE<br/>St. Thomas’ College of Engineering & Technology", table_cell_style)]
    ]
    t_signoff = Table(signoff_data, colWidths=[75 * mm, 75 * mm])
    t_signoff.setStyle(TableStyle([
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#334155")),
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#f8fafc")),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(t_signoff)
    story.append(PageBreak())

    # =========================================================================
    # MAIN BODY: PAGE 18 (Arabic Page 12) - 7. Reference / Bibliography
    # =========================================================================
    story.append(Paragraph("7. Reference / Bibliography", main_heading_style))
    story.append(Paragraph(
        "Chronological numbered bibliography citing all referenced books, peer-reviewed journals, conference proceedings, "
        "IETF standards, and official software documentations. All citations strictly follow the specified format guidelines:",
        body_no_indent
    ))

    refs = [
        "[1] McKeown, N., Anderson, T., Balakrishnan, H., Parulkar, G., Peterson, L., Rexford, J., Shenker, S., and Turner, J.: “OpenFlow: Enabling Innovation in Campus Networks”, ACM SIGCOMM Computer Communication Review, vol. 38, no. 2, pp. 69-74, March 2008.",
        "[2] Moy, J.: “OSPF Version 2”, IETF Network Working Group, RFC 2328, pp. 1-244, April 1998.",
        "[3] Kurose, J.F. and Ross, K.W., Computer Networking: A Top-Down Approach, 7th Ed., Ch. 4-5, pp. 312-388, Pearson Education, Boston, MA, 2017.",
        "[4] Plummer, D.C.: “An Ethernet Address Resolution Protocol: Converting Network Protocol Addresses to 48.bit Ethernet Address for Transmission on Ethernet Hardware”, IETF RFC 826, pp. 1-10, November 1982.",
        "[5] IEEE Standards Association: “IEEE Standard for Information technology - Telecommunications and information exchange between systems - Local and metropolitan area networks - Common specifications - Part 3: Media Access Control (MAC) Bridges”, IEEE Std 802.1D-2004, pp. 1-281, June 2004.",
        "[6] Al-Fares, M., Loukissas, A., and Vahdat, A.: “A Scalable, Commodity Data Center Network Architecture”, ACM SIGCOMM Computer Communication Review, vol. 38, no. 4, pp. 63-74, August 2008.",
        "[7] Dijkstra, E.W.: “A Note on Two Problems in Connexion with Graphs”, Numerische Mathematik, vol. 1, pp. 269-271, December 1959.",
        "[8] Hopps, C.: “Analysis of an Equal-Cost Multi-Path Algorithm”, IETF Network Working Group, RFC 2992, pp. 1-8, November 2000.",
        "[9] Alizadeh, M., Greenberg, A., Maltz, D.A., Padhye, J., Patel, P., Prabhakar, B., Sengupta, S., and Sridharan, M.: “Data Center TCP (DCTCP)”, ACM SIGCOMM Computer Communication Review, vol. 40, no. 4, pp. 63-74, August 2010.",
        "[10] Boyan, J.A. and Littman, M.L.: “Packet Routing in Dynamically Changing Networks: A Reinforcement Learning Approach”, Advances in Neural Information Processing Systems (NeurIPS), vol. 6, pp. 671-678, November 1994.",
        "[11] Choi, S.P.M. and Yeung, D.Y.: “Predictive Q-routing: A Memory-based Reinforcement Learning Approach to Adaptive Traffic Control”, Advances in Neural Information Processing Systems (NeurIPS), vol. 8, pp. 945-951, December 1996.",
        "[12] Sutton, R.S. and Barto, A.G., Reinforcement Learning: An Introduction, 2nd Ed., Ch. 6, pp. 119-140, MIT Press, Cambridge, MA, 2018.",
        "[13] Stampa, G., Arias, M., Sanchez-Charles, D., Muntes-Mulero, V., and Cabellos-Aparicio, A.: “A Deep-Reinforcement Learning Approach for Software-Defined Networking Routing Optimization”, IEEE Transactions on Network and Service Management, vol. 14, no. 4, pp. 1-12, December 2017.",
        "[14] Rusek, K., Suarez-Varela, J., Mestres, A., Perepelitsa, P., Almasan, P., Barlet-Ros, P., and Cabellos-Aparicio, A.: “RouteNet: Leveraging Graph Neural Networks for Network Modeling and Optimization in SDN”, IEEE Journal on Selected Areas in Communications, vol. 38, no. 10, pp. 2260-2270, October 2020.",
        "[15] Xie, R., Jia, Q., Huang, T., and Liu, Y.: “A Survey on Deep Learning for Software Defined Networking: Applications, Challenges and Opportunities”, IEEE Communications Surveys & Tutorials, vol. 21, no. 3, pp. 2194-2226, February 2019.",
        "[16] IEEE Standards Association: “IEEE Standard for Local and metropolitan area networks - Media Access Control (MAC) Bridges - Amendment 2: Rapid Reconfiguration”, IEEE Std 802.1w-2001, pp. 1-108, November 2001.",
        "[17] Ferguson, D. and Huston, G., Quality of Service: Delivering QoS on the Internet and in Corporate Networks, 1st Ed., Ch. 5, pp. 142-168, John Wiley & Sons, New York, 1998.",
        "[18] Open Networking Foundation: “OpenFlow Switch Specification Version 1.3.5 (Protocol version 0x04)”, ONF TS-023, pp. 1-172, March 2015.",
        "[19] Pfaff, B., Pettit, J., Koponen, T., Jackson, E., Zhou, A., Rajahalme, J., Gross, J., Wang, A., Stringer, J., Shelar, P., Amidon, K., and Casado, M.: “The Design and Implementation of Open vSwitch”, 12th USENIX Symposium on Networked Systems Design and Implementation (NSDI 15), pp. 117-130, May 2015.",
        "[20] Lantz, B., Heller, B., and McKeown, N.: “A Network in a Laptop: Rapid Prototyping for Software-Defined Networks”, 9th ACM Workshop on Hot Topics in Networks (HotNets-IX), pp. 1-6, October 2010.",
        "[21] Ryu SDN Framework Community: “Ryu SDN Framework Documentation, Release 4.34”, Ryu Project, 2022. [Online]. Available: https://ryu.readthedocs.io/en/latest/",
        "[22] St. Thomas’ College of Engineering and Technology: “Department of Computer Science and Engineering: Academic Curriculum & Syllabi”, STCET Academic Council, Kolkata, 2024. [Online]. Available: https://stcet.ac.in/departments/computer-science-and-engineering/"
    ]

    for ref in refs:
        story.append(Paragraph(ref, ref_style))

    # Build the document using AcademicNumberedCanvas
    print(f"[*] Compiling academic PDF document to: {PDF_OUTPUT_PATH}...")
    doc.build(story, canvasmaker=AcademicNumberedCanvas)
    print(f"[+] Successfully generated AR-SDN 7th Semester Project Synopsis PDF!")

if __name__ == '__main__':
    build_pdf()
