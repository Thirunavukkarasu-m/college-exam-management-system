from datetime import timedelta
from collections import defaultdict
import random


def generate_exam_schedule(subjects_df, start_date, room_count):

    # ---------------- NORMALIZE COLUMNS ---------------- #
    subjects_df.columns = (
        subjects_df.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "")
    )

    subjects = subjects_df.to_dict(orient="records")

    # -------------------------------------------------
    # ✅ HOLIDAYS (MONTH, DAY) → applies every year
    # -------------------------------------------------
    holidays = [
        (4, 7),
        (4, 8),   # April 5
        (4, 10)   # April 10
    ]

    holidays = set(holidays)

    # -------------------------------------------------
    # GROUP BY (YEAR, SUBJECT CODE)
    # -------------------------------------------------
    grouped = defaultdict(list)

    for s in subjects:
        key = (int(s["year"]), s["subjectcode"])
        grouped[key].append({
            "department": s["department"],
            "subject_name": s["subjectname"]
        })

    # -------------------------------------------------
    # CREATE PENDING LIST (Excel Order Preserved)
    # -------------------------------------------------
    pending = []
    for (year, subject_code), dept_list in grouped.items():
        pending.append({
            "year": year,
            "subject_code": subject_code,
            "subject": dept_list[0]["subject_name"],
            "departments": [d["department"] for d in dept_list]
        })

    # ❌ DO NOT SHUFFLE → keeps Excel order
    # random.shuffle(pending)

    schedule = []
    current_date = start_date
    sessions = ["FN", "AN"]

    # -------------------------------------------------
    # SCHEDULING LOOP
    # -------------------------------------------------
    while pending:

        # ❌ Skip Sundays
        if current_date.weekday() == 6:
            current_date += timedelta(days=1)
            continue

        # ❌ Skip recurring holidays
        if (current_date.month, current_date.day) in holidays:
            current_date += timedelta(days=1)
            continue

        halls_used_today = 0

        # Track dept-year already scheduled today
        dept_year_scheduled_today = set()

        for session in sessions:
            for exam in list(pending):

                if halls_used_today >= room_count:
                    break

                can_schedule = True

                # Prevent same dept-year twice in a day
                for dept in exam["departments"]:
                    if (dept, exam["year"]) in dept_year_scheduled_today:
                        can_schedule = False
                        break

                if not can_schedule:
                    continue

                # ✅ Schedule exam
                for dept in exam["departments"]:
                    schedule.append({
                        "date": current_date,
                        "session": session,
                        "department": dept,
                        "year": exam["year"],
                        "subject_code": exam["subject_code"],
                        "subject": exam["subject"]
                    })

                    dept_year_scheduled_today.add((dept, exam["year"]))

                pending.remove(exam)
                halls_used_today += 1

            if halls_used_today >= room_count:
                break

        current_date += timedelta(days=1)

    return schedule