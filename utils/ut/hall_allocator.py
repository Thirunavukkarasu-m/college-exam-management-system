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
    # 🔥 DEPARTMENT NORMALIZER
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
        dept = clean_dept(s[dept_col])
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

    # 🔥 FIX: Use set instead of counter
    total_students_allocated_set = set()

    # ====================================
    # 🔥 TRACKING PER SLOT
    # ====================================
    for (date, session), exams in exams_by_slot.items():

        # print("\n========================================")
        # print(f"📅 {date} | SESSION: {session}")

        chunks = []
        expected_students_set = set()
        allocated_students_set = set()

        for ex in exams:

            dept = clean_dept(ex["department"])
            year = int(ex["year"])
            key = (dept, year)

            rolls = student_groups.get(key, [])

            if not rolls:
                print(f"⚠️ WARNING: No students found for {ex['department']} Year {year}")
                continue

            expected_students_set.update(rolls)

            for i in range(0, len(rolls), 15):
                part = rolls[i:i + 15]
                if part:
                    chunks.append({
                        "department": ex["department"],
                        "year": year,
                        "subject_code": ex["subject_code"],
                        "subject": ex["subject"],
                        "rolls": part
                    })

        random.shuffle(chunks)

        # ------------------------------------
        # 45-STUDENT ROOM PACKING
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

                if total + size <= 45:
                    current_room_students.append(chunks[idx])
                    used_indexes.append(idx)
                    total += size

                if total == 45:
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

                # 🔥 TRACKING FIX
                allocated_students_set.update(chunk["rolls"])
                total_students_allocated_set.update(chunk["rolls"])

            room_idx += 1
            staff_idx += 1

        
        '''
        # ====================================
        # 🔥 SLOT SUMMARY
        # ====================================
        expected_count = len(expected_students_set)
        allocated_count = len(allocated_students_set)

        print(f"👥 Expected Students   : {expected_count}")
        print(f"🏫 Allocated Students : {allocated_count}")

        if expected_count != allocated_count:
            missing = expected_students_set - allocated_students_set
            print(f"❌ Missing Students   : {len(missing)}")
            print(f"🔍 Missing Roll Nos   : {sorted(list(missing))[:20]} ...")
        else:
            print("✅ All students allocated correctly")

    # ------------------------------------
    # FINAL VALIDATION CHECK (FIXED)
    # ------------------------------------
    actual_total_students = len(students)
    allocated_unique_students = len(total_students_allocated_set)

    print("\n========================================")
    print("📊 FINAL SUMMARY")
    print("Total Students in Excel       :", actual_total_students)
    print("Unique Students Allocated     :", allocated_unique_students)

    if actual_total_students != allocated_unique_students:
        missing = set([s[roll_col] for s in students]) - total_students_allocated_set
        print("⚠️ OVERALL MISMATCH DETECTED")
        print("❌ Missing Students Count     :", len(missing))
        print("🔍 Missing Roll Nos (sample) :", sorted(list(missing))[:20])
    else:
        print("✅ PERFECT MATCH (All students allocated correctly)") '''

    return allocations