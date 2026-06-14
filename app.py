from flask import Flask, render_template, request, send_file
import pandas as pd
from datetime import datetime
import os
import zipfile

app = Flask(__name__)

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@app.route("/", methods=["GET", "POST"])
def index():

    if request.method == "POST":

        # -------------------------------
        # INPUT DATA
        # -------------------------------
        scheduler_type = request.form.get("scheduler_type")

        subjects_df = pd.read_excel(request.files["subjects"])
        students_df = pd.read_excel(request.files["students"])
        staff_df = pd.read_excel(request.files["staff"])
        rooms_df = pd.read_excel(request.files["rooms"])

        start_date = datetime.strptime(
            request.form["start_date"], "%Y-%m-%d"
        ).date()

        # -------------------------------
        # UT SCHEDULER
        # -------------------------------
        if scheduler_type == "ut":

            from utils.ut.scheduler import generate_exam_schedule
            from utils.ut.hall_allocator import allocate_halls
            from utils.common.pdf_generator import (
                generate_timetable_pdf,
                generate_hall_pdf
            )

            seating_zip = None

        # -------------------------------
        # SEMESTER SCHEDULER
        # -------------------------------
        elif scheduler_type == "semester":

            from utils.semester.scheduler import generate_exam_schedule
            from utils.semester.hall_allocator import allocate_halls
            from utils.common.pdf_generator import (
                generate_timetable_pdf,
                generate_hall_pdf
            )
            from utils.semester.seating_generator import generate_seating_pdfs

        else:
            return "Invalid scheduler type selected", 400

        # -------------------------------
        # GENERATE SCHEDULE
        # -------------------------------
        schedule = generate_exam_schedule(
            subjects_df, start_date, len(rooms_df)
        )

        hall_plan = allocate_halls(
            schedule, students_df, staff_df, rooms_df
        )

        # -------------------------------
        # PDF GENERATION
        # -------------------------------
        timetable_pdf = generate_timetable_pdf(schedule)
        hall_pdf = generate_hall_pdf(hall_plan)

        # -------------------------------
        # SEATING (ONLY SEMESTER)
        # -------------------------------
        seating_zip = None

        if scheduler_type == "semester":
            seating_zip = generate_seating_pdfs(hall_plan)

        # -------------------------------
        # FINAL ZIP
        # -------------------------------
        final_zip_path = os.path.join(UPLOAD_DIR, "Exam_Package.zip")

        with zipfile.ZipFile(final_zip_path, "w", zipfile.ZIP_DEFLATED) as zipf:

            zipf.write(timetable_pdf, os.path.basename(timetable_pdf))
            zipf.write(hall_pdf, os.path.basename(hall_pdf))

            if seating_zip:
                zipf.write(seating_zip, os.path.basename(seating_zip))

        # -------------------------------
        # DOWNLOAD
        # -------------------------------
        return send_file(
            final_zip_path,
            as_attachment=True,
            download_name="Exam_Package.zip"
        )

    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True)