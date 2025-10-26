import sqlite3
from tkinter import *
from tkinter import ttk, messagebox, filedialog
import datetime
import csv
import os
import shutil
import matplotlib.pyplot as plt

# ---------- Database Setup ----------
conn = sqlite3.connect('StudentCourse.db')
cur = conn.cursor()

cur.execute('CREATE TABLE IF NOT EXISTS Students (STU_ID TEXT PRIMARY KEY, NAME TEXT, AGE INTEGER, DEPT TEXT)')
cur.execute('CREATE TABLE IF NOT EXISTS Courses (COURSE_ID TEXT PRIMARY KEY, COURSE_NAME TEXT, INSTRUCTOR TEXT)')
cur.execute('CREATE TABLE IF NOT EXISTS Enrollments (STU_ID TEXT, COURSE_ID TEXT, DATE_ENROLLED TEXT)')
conn.commit()

# ---------- Helper Functions ----------
def refresh_students(search_term=""):
    for row in student_tree.get_children():
        student_tree.delete(row)
    if search_term:
        cur.execute("SELECT * FROM Students WHERE NAME LIKE ? OR DEPT LIKE ?", (f'%{search_term}%', f'%{search_term}%'))
    else:
        cur.execute("SELECT * FROM Students")
    for r in cur.fetchall():
        student_tree.insert('', END, values=r)

def refresh_courses(search_term=""):
    for row in course_tree.get_children():
        course_tree.delete(row)
    if search_term:
        cur.execute("SELECT * FROM Courses WHERE COURSE_NAME LIKE ? OR INSTRUCTOR LIKE ?", (f'%{search_term}%', f'%{search_term}%'))
    else:
        cur.execute("SELECT * FROM Courses")
    for r in cur.fetchall():
        course_tree.insert('', END, values=r)

def refresh_enrollments():
    for row in enroll_tree.get_children():
        enroll_tree.delete(row)
    cur.execute('''
        SELECT e.STU_ID, s.NAME, e.COURSE_ID, c.COURSE_NAME, e.DATE_ENROLLED
        FROM Enrollments e
        JOIN Students s ON e.STU_ID = s.STU_ID
        JOIN Courses c ON e.COURSE_ID = c.COURSE_ID
    ''')
    for r in cur.fetchall():
        enroll_tree.insert('', END, values=r)

# ---------- Students ----------
def clear_student_fields():
    stu_id.set(''); stu_name.set(''); stu_age.set(''); stu_dept.set('')

def add_student():
    if not stu_id.get() or not stu_name.get():
        messagebox.showerror("Error", "Student ID and Name required!")
        return
    try:
        cur.execute("INSERT INTO Students VALUES (?, ?, ?, ?)",
                    (stu_id.get(), stu_name.get(), stu_age.get(), stu_dept.get()))
        conn.commit()
        refresh_students()
        clear_student_fields()
        messagebox.showinfo("Success", "Student added successfully!")
    except sqlite3.IntegrityError:
        messagebox.showerror("Error", "Student ID already exists!")

def update_student():
    selected = student_tree.focus()
    if not selected:
        messagebox.showerror("Error", "Select a student to update!")
        return
    cur.execute("UPDATE Students SET NAME=?, AGE=?, DEPT=? WHERE STU_ID=?",
                (stu_name.get(), stu_age.get(), stu_dept.get(), stu_id.get()))
    conn.commit()
    refresh_students()
    clear_student_fields()
    messagebox.showinfo("Updated", "Student record updated successfully!")

def delete_student():
    selected = student_tree.focus()
    if not selected:
        messagebox.showerror("Error", "Select a student to delete!")
        return
    values = student_tree.item(selected, 'values')
    sid = values[0]
    if messagebox.askyesno("Confirm Delete", f"Delete student {sid}?"):
        cur.execute("DELETE FROM Students WHERE STU_ID=?", (sid,))
        cur.execute("DELETE FROM Enrollments WHERE STU_ID=?", (sid,))
        conn.commit()
        refresh_students()
        refresh_enrollments()
        messagebox.showinfo("Deleted", f"Student {sid} deleted!")

def delete_all_students():
    if messagebox.askyesno("Confirm", "Delete ALL student records?"):
        cur.execute("DELETE FROM Students")
        cur.execute("DELETE FROM Enrollments")
        conn.commit()
        refresh_students()
        refresh_enrollments()
        messagebox.showinfo("Cleared", "All student records deleted!")

def on_student_select(event):
    selected = student_tree.focus()
    if selected:
        vals = student_tree.item(selected, 'values')
        stu_id.set(vals[0]); stu_name.set(vals[1]); stu_age.set(vals[2]); stu_dept.set(vals[3])

# ---------- Courses ----------
def clear_course_fields():
    course_id.set(''); course_name.set(''); instructor.set('')

def add_course():
    if not course_id.get() or not course_name.get():
        messagebox.showerror("Error", "Course ID and Name required!")
        return
    try:
        cur.execute("INSERT INTO Courses VALUES (?, ?, ?)",
                    (course_id.get(), course_name.get(), instructor.get()))
        conn.commit()
        refresh_courses()
        clear_course_fields()
        messagebox.showinfo("Success", "Course added successfully!")
    except sqlite3.IntegrityError:
        messagebox.showerror("Error", "Course ID already exists!")

def update_course():
    selected = course_tree.focus()
    if not selected:
        messagebox.showerror("Error", "Select a course to update!")
        return
    cur.execute("UPDATE Courses SET COURSE_NAME=?, INSTRUCTOR=? WHERE COURSE_ID=?",
                (course_name.get(), instructor.get(), course_id.get()))
    conn.commit()
    refresh_courses()
    clear_course_fields()
    messagebox.showinfo("Updated", "Course updated successfully!")

def delete_course():
    selected = course_tree.focus()
    if not selected:
        messagebox.showerror("Error", "Select a course to delete!")
        return
    values = course_tree.item(selected, 'values')
    cid = values[0]
    if messagebox.askyesno("Confirm Delete", f"Delete course {cid}?"):
        cur.execute("DELETE FROM Courses WHERE COURSE_ID=?", (cid,))
        cur.execute("DELETE FROM Enrollments WHERE COURSE_ID=?", (cid,))
        conn.commit()
        refresh_courses()
        refresh_enrollments()
        messagebox.showinfo("Deleted", f"Course {cid} deleted!")

def delete_all_courses():
    if messagebox.askyesno("Confirm", "Delete ALL courses?"):
        cur.execute("DELETE FROM Courses")
        cur.execute("DELETE FROM Enrollments")
        conn.commit()
        refresh_courses()
        refresh_enrollments()
        messagebox.showinfo("Cleared", "All courses deleted!")

def on_course_select(event):
    selected = course_tree.focus()
    if selected:
        vals = course_tree.item(selected, 'values')
        course_id.set(vals[0]); course_name.set(vals[1]); instructor.set(vals[2])

# ---------- Enrollments ----------
def enroll_student():
    sid = enroll_stu_id.get()
    cid = enroll_course_id.get()
    date = datetime.date.today().strftime("%Y-%m-%d")

    cur.execute("SELECT * FROM Students WHERE STU_ID=?", (sid,))
    student = cur.fetchone()
    cur.execute("SELECT * FROM Courses WHERE COURSE_ID=?", (cid,))
    course = cur.fetchone()

    if not student or not course:
        messagebox.showerror("Error", "Invalid Student or Course ID!")
        return

    cur.execute("SELECT * FROM Enrollments WHERE STU_ID=? AND COURSE_ID=?", (sid, cid))
    if cur.fetchone():
        messagebox.showerror("Error", "Student already enrolled in this course!")
        return

    cur.execute("INSERT INTO Enrollments VALUES (?, ?, ?)", (sid, cid, date))
    conn.commit()
    messagebox.showinfo("Success", f"Student {sid} enrolled in {cid}!")
    refresh_enrollments()

def delete_enrollment():
    selected = enroll_tree.focus()
    if not selected:
        messagebox.showerror("Error", "Select an enrollment to delete!")
        return
    values = enroll_tree.item(selected, 'values')
    sid, cid = values[0], values[2]
    if messagebox.askyesno("Confirm Delete", f"Delete enrollment of {sid} in {cid}?"):
        cur.execute("DELETE FROM Enrollments WHERE STU_ID=? AND COURSE_ID=?", (sid, cid))
        conn.commit()
        refresh_enrollments()
        messagebox.showinfo("Deleted", "Enrollment deleted!")

# ---------- Reports ----------
def show_stats():
    cur.execute("SELECT COUNT(*) FROM Students")
    total_students = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM Courses")
    total_courses = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM Enrollments")
    total_enrollments = cur.fetchone()[0]
    messagebox.showinfo("System Stats",
                        f"📚 Total Students: {total_students}\n"
                        f"📖 Total Courses: {total_courses}\n"
                        f"🧾 Total Enrollments: {total_enrollments}")

def backup_database():
    backup_file = "Backup_StudentCourse.db"
    shutil.copyfile("StudentCourse.db", backup_file)
    messagebox.showinfo("Backup Complete", f"Database backed up as {backup_file}")

def plot_students_per_course():
    cur.execute('''
        SELECT c.COURSE_NAME, COUNT(e.STU_ID)
        FROM Courses c
        LEFT JOIN Enrollments e ON c.COURSE_ID = e.COURSE_ID
        GROUP BY c.COURSE_NAME
    ''')
    data = cur.fetchall()
    if not data:
        messagebox.showinfo("Info", "No courses or enrollments to display.")
        return

    courses, counts = zip(*data)
    plt.figure(figsize=(10,6))
    plt.bar(courses, counts, color="#66c2a5")
    plt.xlabel("Course Name")
    plt.ylabel("Number of Students")
    plt.title("Students per Course")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.show()

# ---------- Modern GUI Setup ----------
root = Tk()
root.title("Student Course Enrollment System")
root.geometry("1200x750")
root.configure(bg="#f7f7f7")

style = ttk.Style()
style.theme_use("clam")

# Treeview style
style.configure("Treeview",
                background="#fdfdfd",
                foreground="#333",
                rowheight=28,
                fieldbackground="#fdfdfd",
                font=("Segoe UI", 11))
style.map("Treeview", background=[("selected", "#4a90e2")])

style.configure("Treeview.Heading",
                background="#4a90e2",
                foreground="white",
                font=("Segoe UI", 12, "bold"))

def style_button(btn, bg="#4a90e2"):
    btn.configure(bg=bg, fg="white", font=("Segoe UI", 11, "bold"),
                  activebackground="#357ABD", activeforeground="white",
                  bd=0, relief="ridge", padx=10, pady=5)
    btn.bind("<Enter>", lambda e: btn.config(bg="#357ABD"))
    btn.bind("<Leave>", lambda e: btn.config(bg=bg))

notebook = ttk.Notebook(root)
notebook.pack(fill=BOTH, expand=True, padx=10, pady=10)

# ---------- Students Tab ----------
stu_tab = Frame(notebook, bg="#f0fff0")
notebook.add(stu_tab, text="Students")


btn_delete_all = Button(stu_tab, text="Delete All", command=delete_all_students, bg="#ff6666")
style_button(btn_delete_all, bg="#ff6666")
btn_delete_all.grid(row=0, column=2, padx=5, pady=5)

stu_id, stu_name, stu_age, stu_dept = StringVar(), StringVar(), StringVar(), StringVar()
fields = [("Student ID", stu_id), ("Name", stu_name), ("Age", stu_age), ("Department", stu_dept)]
for i, (label, var) in enumerate(fields, start=0):
    Label(stu_tab, text=label, font=("Segoe UI", 11)).grid(row=i, column=0, padx=5, pady=5, sticky=W)
    Entry(stu_tab, textvariable=var, font=("Segoe UI", 11)).grid(row=i, column=1, padx=5, pady=5, sticky=W)

for j, (text, cmd) in enumerate([("Add", add_student), ("Update", update_student), ("Delete", delete_student)]):
    btn = Button(stu_tab, text=text, command=cmd)
    style_button(btn)
    btn.grid(row=5, column=j, padx=5, pady=10)

student_tree = ttk.Treeview(stu_tab, columns=("ID", "Name", "Age", "Dept"), show="headings")
for col in ("ID", "Name", "Age", "Dept"):
    student_tree.heading(col, text=col)
student_tree.grid(row=6, column=0, columnspan=4, pady=10, sticky='nsew')
student_tree.bind("<ButtonRelease-1>", on_student_select)
refresh_students()

# ---------- Courses Tab ----------
course_tab = Frame(notebook, bg="#e0f7f7")
notebook.add(course_tab, text="Courses")

course_id, course_name, instructor = StringVar(), StringVar(), StringVar()
fields_course = [("Course ID", course_id), ("Course Name", course_name), ("Instructor", instructor)]
for i, (label, var) in enumerate(fields_course):
    Label(course_tab, text=label, font=("Segoe UI", 11)).grid(row=i, column=0, padx=5, pady=5, sticky=W)
    Entry(course_tab, textvariable=var, font=("Segoe UI", 11)).grid(row=i, column=1, padx=5, pady=5, sticky=W)

for j, (text, cmd, bg) in enumerate([("Add", add_course, "#4a90e2"), ("Update", update_course, "#4a90e2"),
                                     ("Delete", delete_course, "#4a90e2"), ("Delete All", delete_all_courses, "#ff6666")]):
    btn = Button(course_tab, text=text, command=cmd)
    style_button(btn, bg=bg)
    btn.grid(row=3, column=j, padx=5, pady=10)

course_tree = ttk.Treeview(course_tab, columns=("ID", "Name", "Instructor"), show="headings")
for col in ("ID", "Name", "Instructor"):
    course_tree.heading(col, text=col)
course_tree.grid(row=4, column=0, columnspan=4, pady=10, sticky='nsew')
course_tree.bind("<ButtonRelease-1>", on_course_select)
refresh_courses()

# ---------- Enrollments Tab ----------
enroll_tab = Frame(notebook, bg="#fff5e6")
notebook.add(enroll_tab, text="Enrollments")

enroll_stu_id, enroll_course_id = StringVar(), StringVar()
Label(enroll_tab, text="Student ID", font=("Segoe UI", 11)).grid(row=0, column=0, padx=5, pady=5, sticky=W)
Entry(enroll_tab, textvariable=enroll_stu_id, font=("Segoe UI", 11)).grid(row=0, column=1, padx=5, pady=5, sticky=W)
Label(enroll_tab, text="Course ID", font=("Segoe UI", 11)).grid(row=1, column=0, padx=5, pady=5, sticky=W)
Entry(enroll_tab, textvariable=enroll_course_id, font=("Segoe UI", 11)).grid(row=1, column=1, padx=5, pady=5, sticky=W)

btn_enroll = Button(enroll_tab, text="Enroll", command=enroll_student)
btn_delete_enroll = Button(enroll_tab, text="Delete", command=delete_enrollment)
style_button(btn_enroll)
style_button(btn_delete_enroll)
btn_enroll.grid(row=2, column=0, padx=5, pady=10)
btn_delete_enroll.grid(row=2, column=1, padx=5, pady=10)

enroll_tree = ttk.Treeview(enroll_tab, columns=("StuID", "Name", "CourseID", "Course", "Date"), show="headings")
for col in ("StuID", "Name", "CourseID", "Course", "Date"):
    enroll_tree.heading(col, text=col)
enroll_tree.grid(row=3, column=0, columnspan=4, pady=10, sticky='nsew')
refresh_enrollments()

# ---------- Reports Tab ----------
report_tab = Frame(notebook, bg="#f3e6ff")
notebook.add(report_tab, text="Reports / Backup")

for btn_text, cmd in [("Show Stats", show_stats), 
                      ("Backup Database", backup_database), 
                      ("Students per Course Chart", plot_students_per_course)]:
    btn = Button(report_tab, text=btn_text, command=cmd)
    style_button(btn)
    btn.pack(pady=15)

# ---------- Backup on Close ----------
def on_close():
    backup_database()
    root.destroy()

root.protocol("WM_DELETE_WINDOW", on_close)
root.mainloop()
