from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import Table, TableStyle, Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from reportlab.lib.styles import getSampleStyleSheet
from collections import defaultdict
import os

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


def generate_timetable_pdf(schedule):
    path = os.path.join(UPLOAD_DIR, "exam_timetable.pdf")
    c = canvas.Canvas(path, pagesize=A4)
    width, height = A4

    # ---------------- HEADER ---------------- #
    def draw_header():
        c.setFont("Helvetica-Bold", 12)
        c.drawCentredString(width / 2, height - 40,
                            "OFFICE OF THE CONTROLLER OF EXAMINATION")

        c.setFont("Helvetica-Bold", 14)
        c.drawCentredString(width / 2, height - 60,
                            "ST. PETER'S COLLEGE OF ENGINEERING AND TECHNOLOGY")

        c.setFont("Helvetica", 10)
        c.drawCentredString(width / 2, height - 75,
                            "(An Autonomous Institution)")

        c.setFont("Helvetica", 9)
        c.drawCentredString(
            width / 2, height - 88,
            "Affiliated to Anna University | Approved by AICTE | Accredited with 'A+' Grade by NAAC"
        )

        c.drawCentredString(width / 2, height - 100,
                            "Avadi, Chennai – 600 054")

        c.drawCentredString(
            width / 2, height - 112,
            "Phone: 73581 01655 | Website: www.spcet.ac.in | Email: coe@spcet.ac.in"
        )

        c.line(40, height - 120, width - 40, height - 120)

    # ---------------- SIGNATURES ---------------- #
    def draw_signatures():
        y_pos = 50
        c.setFont("Helvetica", 11)
        c.drawCentredString(100, y_pos, "Dy. COE")
        c.drawCentredString(230, y_pos, "Addl. COE")
        c.drawCentredString(360, y_pos, "DEAN(A)")
        c.drawCentredString(490, y_pos, "COE")

    # ---------------- GROUP DATA ---------------- #
    grouped = defaultdict(lambda: defaultdict(list))
    for s in schedule:
        grouped[s["department"]][s["year"]].append(s)

    draw_header()
    y = height - 145

    departments = list(grouped.keys())

    for dept_index, dept in enumerate(departments):

        for year in sorted(grouped[dept]):

            # ---- Prepare Table ---- #
            table_data = [[
                "S.No",
                "Subject Code",
                "Subject Name",
                "Date",
                "Session"
            ]]

            sno = 1
            sessions_present = set()

            for s in grouped[dept][year]:
                table_data.append([
                    sno,
                    s.get("subject_code", "-"),
                    s["subject"],
                    s["date"].strftime("%d-%m-%Y"),
                    s["session"]
                ])
                sessions_present.add(s["session"])
                sno += 1

            table_height = 18 * len(table_data)

            block_height = 25 + 18 + table_height + 30

            # ---- Page Break Check ---- #
            if y - block_height < 90:
                draw_signatures()
                c.showPage()
                draw_header()
                y = height - 145

            # ---- Department Title ---- #
            c.setFont("Helvetica-Bold", 15)
            c.drawString(40, y, f"Department: {dept}")
            y -= 22

            # ---- Year ---- #
            c.setFont("Helvetica-Bold", 13)
            c.drawString(40, y, f"Year {year}")

            # ---- SESSION TIMING (Right Side) ---- #
            c.setFont("Helvetica", 10)

            timing_text = []

            if sessions_present == {"FN"}:
                timing_text.append("FN - 8.30.AM to 10.30.AM")
            elif sessions_present == {"AN"}:
                timing_text.append("AN - 2.00.PM to 4.00.PM")
            else:
                if "FN" in sessions_present:
                    timing_text.append("FN - 8.30.AM to 10.30.AM")
                if "AN" in sessions_present:
                    timing_text.append("AN - 2.00.PM to 4.00.PM")

            table_width = sum([50, 90, 200, 80, 60])
            right_edge = 40 + table_width

            offset = 0
            for text in timing_text:
                c.drawRightString(right_edge, y - offset, text)
                offset += 12

            y -= 18

            # ---- Draw Table ---- #
            table = Table(
                table_data,
                colWidths=[50, 90, 200, 80, 60],
                rowHeights=18
            )

            table.setStyle(TableStyle([
                ("GRID", (0, 0), (-1, -1), 1, colors.black),
                ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                ("FONT", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ]))

            table.wrapOn(c, width, height)
            table.drawOn(c, 40, y - table_height)

            y -= table_height + 25

        # ---- GAP BETWEEN DEPARTMENTS ---- #
        if dept_index < len(departments) - 1:
            y -= 30  # 1–2 line visual gap

    draw_signatures()
    c.save()
    return path







def generate_hall_pdf(allocations):

    path = os.path.join(UPLOAD_DIR, "hall_allocation.pdf")

    c = canvas.Canvas(path, pagesize=landscape(A4))
    width, height = landscape(A4)

    styles = getSampleStyleSheet()

    # Better paragraph style for clean spacing
    normal_style = ParagraphStyle(
        "CustomNormal",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=11,      # Proper line spacing
        spaceAfter=2
    )

    LEFT_MARGIN = 35
    RIGHT_MARGIN = 35
    TOP_START = height - 150
    BOTTOM_MARGIN = 80   # Increased usable height

    usable_width = width - LEFT_MARGIN - RIGHT_MARGIN

    # ---------------- HEADER ---------------- #
    def draw_header():
        c.setFont("Helvetica-Bold", 12)
        c.drawCentredString(width / 2, height - 40,
                            "OFFICE OF THE CONTROLLER OF EXAMINATION")

        c.setFont("Helvetica-Bold", 14)
        c.drawCentredString(width / 2, height - 60,
                            "ST. PETER'S COLLEGE OF ENGINEERING AND TECHNOLOGY")

        c.setFont("Helvetica", 10)
        c.drawCentredString(width / 2, height - 75,
                            "(An Autonomous Institution)")

        c.setFont("Helvetica", 9)
        c.drawCentredString(
            width / 2, height - 88,
            "Affiliated to Anna University | Approved by AICTE | Accredited with 'A+' Grade by NAAC"
        )

        c.line(LEFT_MARGIN, height - 100, width - RIGHT_MARGIN, height - 100)

    # ---------------- GROUP BY DATE ---------------- #
    grouped_by_date = defaultdict(list)
    for a in allocations:
        grouped_by_date[a["date"]].append(a)

    for date in sorted(grouped_by_date):

        draw_header()

        c.setFont("Helvetica-Bold", 14)
        c.drawString(LEFT_MARGIN, height - 120,
                     f"Hall Allocation – {date.strftime('%d-%m-%Y')}")

        y = TOP_START

        grouped = defaultdict(list)
        for a in grouped_by_date[date]:
            key = (a["session"], a["room"])
            grouped[key].append(a)

        for (session, room), entries in grouped.items():

            table_data = [[
                "Year",
                "Dept",
                "Sub Code",
                "Subject Name",
                "Register No of the Candidates",
                "No.\nStudents",
                "Total",
                "Hall Superintendent\nName & Signature"
            ]]

            total_students = 0
            row_data = []

            for a in entries:
                start_roll = a["roll_from"]
                end_roll = a["roll_to"]

                prefix = start_roll.rsplit("_", 1)[0]
                start = int(start_roll.split("_")[-1])
                end = int(end_roll.split("_")[-1])

                roll_numbers = [
                    f"{prefix}_{str(r).zfill(3)}"
                    for r in range(start, end + 1)
                ]

                group_count = len(roll_numbers)
                total_students += group_count

                row_data.append([
                    str(a["year"]),
                    a.get("department", "-"),
                    a.get("subject_code", "-"),
                    Paragraph(a["subject"], normal_style),
                    Paragraph(", ".join(roll_numbers), normal_style),
                    str(group_count),
                    "",
                    ""
                ])

            table_data.extend(row_data)

            if len(row_data) > 0:
                table_data[1][6] = str(total_students)

            # ---------------- OPTIMIZED COLUMN WIDTHS ---------------- #
            col_widths = [
                usable_width * 0.06,   # Year
                usable_width * 0.08,   # Dept
                usable_width * 0.09,   # Sub Code
                usable_width * 0.16,   # Subject
                usable_width * 0.28,   # Register Numbers
                usable_width * 0.08,   # Students
                usable_width * 0.07,   # Total
                usable_width * 0.18    # Signature
            ]

            table = Table(
                table_data,
                colWidths=col_widths,
                repeatRows=1
            )

            style = TableStyle([

                # Full grid first
                ("GRID", (0, 0), (-1, -1), 1, colors.black),

                # Header styling
                ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                ("FONT", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("ALIGN", (0, 0), (-1, 0), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),

                # Padding
                ("TOPPADDING", (0, 0), (-1, 0), 8),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
                ("LEFTPADDING", (0, 0), (-1, -1), 4),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),

                ("ALIGN", (5, 1), (5, -1), "CENTER"),
            ])

            if len(row_data) > 0:
                # Span Total column
                style.add("SPAN", (6, 1), (6, len(row_data)))
                style.add("ALIGN", (6, 1), (6, len(row_data)), "CENTER")
                style.add("VALIGN", (6, 1), (6, len(row_data)), "MIDDLE")
                style.add("FONT", (6, 1), (6, len(row_data)), "Helvetica-Bold")

                # Span Signature column (NEW CHANGE)
                style.add("SPAN", (7, 1), (7, len(row_data)))
                style.add("VALIGN", (7, 1), (7, len(row_data)), "MIDDLE")

            table.setStyle(style)

            table.wrapOn(c, width, height)
            table_height = table._height

            # ---------------- PAGE CONTROL ---------------- #
            if y - table_height < BOTTOM_MARGIN:
                c.showPage()
                draw_header()
                c.setFont("Helvetica-Bold", 14)
                c.drawString(LEFT_MARGIN, height - 120,
                             f"Hall Allocation – {date.strftime('%d-%m-%Y')}")
                y = TOP_START

            # Room Header
            c.setFont("Helvetica-Bold", 12)
            c.drawString(LEFT_MARGIN, y,
                         f"Room: {room}   |   Session: {session}   |   Invigilator: {entries[0]['invigilator']}")
            y -= 18

            table.drawOn(c, LEFT_MARGIN, y - table_height)
            y -= table_height + 25

        c.showPage()

    c.save()
    return path


