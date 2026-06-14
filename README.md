# 🎓 Exam Scheduler

A Flask-based Examination Management System that automates exam scheduling, hall allocation, seating arrangements, and invigilation duty assignment using Excel datasets.

---

## 🚀 Features

* Automated Exam Scheduling
* Hall Allocation Management
* Seating Arrangement Generation
* Faculty Invigilation Assignment
* Excel File Processing
* PDF Report Generation
* Responsive Web Interface

---

## 🛠️ Technologies Used

* Python
* Flask
* HTML5
* CSS3
* Pandas
* OpenPyXL

---

## 📂 Project Structure

```text
exam-scheduler/
│
├── sample-files/
│   ├── Subjects.xlsx
│   ├── Students.xlsx
│   ├── Staff.xlsx
│   └── Rooms.xlsx
│
├── static/
│
├── templates/
│
├── uploads/
│
├── utils/
│
├── app.py
├── requirements.txt
└── README.md
```

---

## 📥 Required Input Files

The application requires the following Excel files:

| File          | Description         |
| ------------- | ------------------- |
| Subjects.xlsx | Subject Details     |
| Students.xlsx | Student Information |
| Staff.xlsx    | Faculty Information |
| Rooms.xlsx    | Hall & Room Details |

Sample files are available in the `sample-files` folder.

---

## ⚙️ Installation

Clone the repository:

```bash
git clone https://github.com/your-username/exam-scheduler.git
```

Move to the project directory:

```bash
cd exam-scheduler
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
python app.py
```

Open in browser:

```text
http://127.0.0.1:5000
```

---

## 📌 How to Use

1. Upload the required Excel files.
2. Select the scheduling type.
3. Choose the examination start date.
4. Click **Generate Examination Files**.
5. Download the generated reports.

---

## 🎯 Project Objective

To simplify and automate examination management activities by reducing manual work and improving scheduling accuracy.

---

## 👨‍💻 Developer

**Thirunavukkarasu M**

Python Developer | Flask Developer

---

## 📜 License

This project is developed for educational and academic purposes.
