from collections import defaultdict
import random


def find_column(df, names):
    for col in df.columns:
        clean = col.strip().lower().replace(" ", "")
        for n in names:
            if clean == n.lower().replace(" ", ""):
                return col
    raise ValueError(f"Missing column. Expected one of: {names}")


def allocate_halls(schedule, students_df, staff_df, rooms_df):

    # Normalize columns
    students_df.columns = students_df.columns.str.strip().str.lower().str.replace(" ", "")
    staff_df.columns = staff_df.columns.str.strip().str.lower().str.replace(" ", "")
    rooms_df.columns = rooms_df.columns.str.strip().str.lower().str.replace(" ", "")

    roll_col = find_column(students_df, ["rollno", "rollnumber"])
    dept_col = find_column(students_df, ["department", "dept"])
    year_col = find_column(students_df, ["year"])
    staff_col = find_column(staff_df, ["name", "staffname", "facultyname", "invigilator"])
    room_col = find_column(rooms_df, ["roomno", "roomnumber", "hallno"])

    students = students_df.to_dict(orient="records")
    staff = staff_df.to_dict(orient="records")
    rooms = rooms_df.to_dict(orient="records")

    # ------------------------------------
    # 🔥 DEPARTMENT NORMALIZER (AI&DS FIX)
    # ------------------------------------
    def clean_dept(name):
        return (
            str(name)
            .strip()
            .upper()
            .replace(" ", "")
            .replace("-", "")
            .replace("_", "")
            .replace("＆", "&")
        )

    # ------------------------------------
    # GROUP STUDENTS BY (DEPT, YEAR)
    # ------------------------------------
    student_groups = defaultdict(list)

    for s in students:
        dept = clean_dept(s[dept_col])   # ✅ FIXED HERE
        year = int(s[year_col])
        roll = str(s[roll_col]).strip()

        key = (dept, year)
        student_groups[key].append(roll)

    for k in student_groups:
        student_groups[k].sort(key=lambda x: int(str(x).split("_")[-1]))

    # ------------------------------------
    # GROUP EXAMS BY DATE + SESSION
    # ------------------------------------
    exams_by_slot = defaultdict(list)
    for ex in schedule:
        exams_by_slot[(ex["date"], ex["session"])].append(ex)

    allocations = []
    room_idx = 0
    staff_idx = 0

    total_students_allocated = 0

    # ------------------------------------
    # SLOT-WISE ALLOCATION
    # ------------------------------------
    for (date, session), exams in exams_by_slot.items():

        chunks = []

        for ex in exams:

            dept = clean_dept(ex["department"])   # ✅ FIXED HERE
            year = int(ex["year"])
            key = (dept, year)

            rolls = student_groups.get(key, [])

            # 🔴 CRITICAL SAFETY CHECK
            if not rolls:
                print(f"WARNING: No students found for {ex['department']} Year {year}")
                continue

            for i in range(0, len(rolls), 15):
                part = rolls[i:i + 15]
                if part:
                    chunks.append({
                        "department": ex["department"],  # original name preserved
                        "year": year,
                        "subject_code": ex["subject_code"],
                        "subject": ex["subject"],
                        "rolls": part
                    })

        # Shuffle for mixing departments
        random.shuffle(chunks)

        # ------------------------------------
        # 30-STUDENT ROOM PACKING
        # ------------------------------------
        while chunks:

            room = rooms[room_idx % len(rooms)][room_col]
            inv = staff[staff_idx % len(staff)][staff_col]

            current_room_students = []
            used_indexes = []
            total = 0

            first_chunk = chunks[0]
            current_room_students.append(first_chunk)
            used_indexes.append(0)
            total += len(first_chunk["rolls"])

            for idx in range(1, len(chunks)):
                size = len(chunks[idx]["rolls"])

                if total + size <= 30:
                    current_room_students.append(chunks[idx])
                    used_indexes.append(idx)
                    total += size

                if total == 30:
                    break

            for index in sorted(used_indexes, reverse=True):
                chunks.pop(index)

            for chunk in current_room_students:
                allocations.append({
                    "date": date,
                    "session": session,
                    "room": room,
                    "invigilator": inv,
                    "department": chunk["department"],
                    "year": chunk["year"],
                    "subject_code": chunk["subject_code"],
                    "subject": chunk["subject"],
                    "roll_from": chunk["rolls"][0],
                    "roll_to": chunk["rolls"][-1]
                })

                total_students_allocated += len(chunk["rolls"])

            room_idx += 1
            staff_idx += 1

    # ------------------------------------
    # FINAL VALIDATION CHECK
    # ------------------------------------
    actual_total_students = len(students)

    if total_students_allocated != actual_total_students:
        print("⚠️ STUDENT MISMATCH WARNING")
        print("Total Students in Excel:", actual_total_students)
        print("Total Students Allocated:", total_students_allocated)
    else:
        print("✅ All students allocated successfully:", total_students_allocated)

    return allocations