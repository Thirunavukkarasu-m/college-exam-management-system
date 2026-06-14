import os
import zipfile
from reportlab.lib.pagesizes import A4
from reportlab.platypus import Table, TableStyle
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from collections import defaultdict
from datetime import datetime

UPLOAD_DIR = "uploads"
SEATING_DIR = os.path.join(UPLOAD_DIR, "seating")
os.makedirs(SEATING_DIR, exist_ok=True)


# ---------------- COLLEGE HEADER ---------------- #

def draw_college_header(c, width, height):
    c.setFont("Helvetica-Bold", 12)
    c.drawCentredString(width / 2, height - 40,
                         "OFFICE OF THE CONTROLLER OF EXAMINATION")

    c.setFont("Helvetica-Bold", 14)
    c.drawCentredString(width / 2, height - 60,
                         "ST. PETER'S COLLEGE OF ENGINEERING AND TECHNOLOGY")

    c.setFont("Helvetica", 10)
    c.drawCentredString(width / 2, height - 78,
                         "(An Autonomous Institution)")

    c.setFont("Helvetica", 9)
    c.drawCentredString(
        width / 2, height - 95,
        "Affiliated to Anna University | Approved by AICTE | Accredited with 'A+' Grade by NAAC"
    )

    c.drawCentredString(
        width / 2, height - 110,
        "Avadi, Chennai – 600 054"
    )

    c.drawCentredString(
        width / 2, height - 125,
        "Phone: 73581 01655 / 70444 20559 | Website: www.spcet.ac.in | Email: coe@spcet.ac.in"
    )

    c.line(40, height - 135, width - 40, height - 135)


# ---------------- SEATING PDF ---------------- #

def generate_seating_pdfs(hall_plan):

    grouped = defaultdict(list)
    for h in hall_plan:
        key = (h["date"], h["session"], h["room"])
        grouped[key].append(h)

    pdf_files = []

    for (date, session, room), entries in grouped.items():

        file_name = f"Seating_{room}_{date}_{session}.pdf".replace(" ", "_")
        file_path = os.path.join(SEATING_DIR, file_name)

        c = canvas.Canvas(file_path, pagesize=A4)
        width, height = A4

        draw_college_header(c, width, height)

        y = height - 165

        # ---- Hall Info ----
        c.setFont("Helvetica-Bold", 11)
        c.drawString(40, y, f"Hall No: {room}")
        c.drawString(250, y, f"Date: {date.strftime('%d-%m-%Y')}")
        c.drawString(420, y, f"Session: {session}")
        y -= 18

        c.drawString(40, y, f"Invigilator: {entries[0]['invigilator']}")
        y -= 20

        # ---- Build Groups ----
        group_a, group_b = [], []

        for i, e in enumerate(entries):
            start = int(e["roll_from"].split("_")[-1])
            end = int(e["roll_to"].split("_")[-1])
            prefix = e["roll_from"].rsplit("_", 1)[0]

            rolls = [f"{prefix}_{str(r).zfill(2)}" for r in range(start, end + 1)]
            subject_code = e.get("subject_code", "-")

            roll_with_subject = [(roll, subject_code) for roll in rolls]

            if i % 2 == 0:
                group_a.extend(roll_with_subject)
            else:
                group_b.extend(roll_with_subject)

        group_a = (group_a + [("—", "—")] * 15)[:15]
        group_b = (group_b + [("—", "—")] * 15)[:15]

        # ---- TABLE STRUCTURE ----
        col_widths = [50, 135, 70]  # optimized widths
        table_width = sum(col_widths)
        gap = 40

        total_width = table_width * 2 + gap
        start_x = (width - total_width) / 2  # center tables

        # ---- GROUP A TABLE ----
        odd_table_data = [["Seat No", "Roll No", "Sub Code"]]
        seat = 1
        for roll, sub_code in group_a:
            odd_table_data.append([seat, roll, sub_code])
            seat += 1

        odd_table = Table(odd_table_data, colWidths=col_widths)
        odd_table.setStyle(TableStyle([
            ("GRID", (0, 0), (-1, -1), 1, colors.black),
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("FONT", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ]))

        # ---- GROUP B TABLE ----
        even_table_data = [["Seat No", "Roll No", "Sub Code"]]
        seat = 16
        for roll, sub_code in group_b:
            even_table_data.append([seat, roll, sub_code])
            seat += 1

        even_table = Table(even_table_data, colWidths=col_widths)
        even_table.setStyle(TableStyle([
            ("GRID", (0, 0), (-1, -1), 1, colors.black),
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("FONT", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ]))

        # ---- DRAW TABLES SIDE BY SIDE ----
        odd_table.wrapOn(c, width, height)
        odd_table.drawOn(c, start_x, y - 300)

        even_table.wrapOn(c, width, height)
        even_table.drawOn(c, start_x + table_width + gap, y - 300)

        c.showPage()
        c.save()

        pdf_files.append(file_path)

    # ---- ZIP ----
    zip_path = os.path.join(UPLOAD_DIR, "seating_arrangements.zip")
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zipf:
        for pdf in pdf_files:
            zipf.write(pdf, arcname=os.path.basename(pdf))

    return zip_path
