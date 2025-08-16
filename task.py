import sqlite3
from tkinter import *
from tkinter import messagebox, ttk
from datetime import datetime
import pandas as pd
import matplotlib.pyplot as plt

# --- Database Setup ---
conn = sqlite3.connect("tasks.db")
c = conn.cursor()
c.execute('''CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY,
                title TEXT,
                description TEXT,
                category TEXT,
                priority TEXT,
                status TEXT,
                created TEXT,
                deadline TEXT
            )''')
conn.commit()

# --- Helper Functions ---
def add_task():
    title = title_var.get().strip()
    description = desc_var.get().strip()
    category = category_var.get().strip()
    priority = priority_var.get().capitalize()
    status = "Pending"
    created = datetime.now().strftime("%Y-%m-%d %H:%M")
    deadline = deadline_var.get().strip()
    
    if not title:
        messagebox.showerror("Error", "Task title is required!")
        return
    
    c.execute('INSERT INTO tasks (title, description, category, priority, status, created, deadline) VALUES (?,?,?,?,?,?,?)',
              (title, description, category, priority, status, created, deadline))
    conn.commit()
    messagebox.showinfo("Success", f"Task '{title}' added!")
    refresh_tasks()

def refresh_tasks():
    for row in tree.get_children():
        tree.delete(row)
    c.execute("SELECT * FROM tasks")
    for task in c.fetchall():
        tree.insert("", END, values=(task[0], task[1], task[3], task[4], task[5], task[6], task[7]))

def mark_done():
    selected = tree.focus()
    if selected:
        task_id = tree.item(selected)['values'][0]
        c.execute("UPDATE tasks SET status='Done' WHERE id=?", (task_id,))
        conn.commit()
        refresh_tasks()
        messagebox.showinfo("Success", "Task marked as Done!")

def delete_task():
    selected = tree.focus()
    if selected:
        task_id = tree.item(selected)['values'][0]
        c.execute("DELETE FROM tasks WHERE id=?", (task_id,))
        conn.commit()
        refresh_tasks()
        messagebox.showinfo("Deleted", "Task deleted successfully!")

def filter_tasks():
    status_filter = status_var.get()
    category_filter = filter_category_var.get()
    query = "SELECT * FROM tasks WHERE 1=1"
    params = []
    if status_filter != "All":
        query += " AND status=?"
        params.append(status_filter)
    if category_filter != "All":
        query += " AND category=?"
        params.append(category_filter)
    for row in tree.get_children():
        tree.delete(row)
    c.execute(query, tuple(params))
    for task in c.fetchall():
        tree.insert("", END, values=(task[0], task[1], task[3], task[4], task[5], task[6], task[7]))

def generate_report():
    c.execute("SELECT * FROM tasks")
    rows = c.fetchall()
    if not rows:
        messagebox.showinfo("Report", "No tasks to export.")
        return
    df = pd.DataFrame(rows, columns=["ID","Title","Description","Category","Priority","Status","Created","Deadline"])
    filename = f"task_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    df.to_csv(filename, index=False)
    messagebox.showinfo("Report Generated", f"Report saved as {filename}")

def show_chart():
    c.execute("SELECT status, COUNT(*) FROM tasks GROUP BY status")
    data = c.fetchall()
    if not data:
        messagebox.showinfo("Chart", "No tasks to display.")
        return
    statuses, counts = zip(*data)
    plt.bar(statuses, counts, color=['red','green'])
    plt.title("Tasks Status Chart")
    plt.xlabel("Status")
    plt.ylabel("Count")
    plt.show()

def check_deadlines():
    today = datetime.now().strftime("%Y-%m-%d")
    c.execute("SELECT title, deadline FROM tasks WHERE status='Pending'")
    tasks_due = [t[0] for t in c.fetchall() if t[1] == today]
    if tasks_due:
        messagebox.showwarning("Deadline Alert", f"Tasks due today:\n" + "\n".join(tasks_due))

# --- GUI Setup ---
root = Tk()
root.title("INS-CEO Task Manager")
root.geometry("900x600")

# --- Input Fields ---
frame = Frame(root)
frame.pack(pady=10)

title_var = StringVar()
desc_var = StringVar()
category_var = StringVar()
priority_var = StringVar()
deadline_var = StringVar()
status_var = StringVar(value="All")
filter_category_var = StringVar(value="All")

Label(frame, text="Title:").grid(row=0, column=0)
Entry(frame, textvariable=title_var).grid(row=0, column=1)
Label(frame, text="Description:").grid(row=0, column=2)
Entry(frame, textvariable=desc_var).grid(row=0, column=3)
Label(frame, text="Category:").grid(row=1, column=0)
Entry(frame, textvariable=category_var).grid(row=1, column=1)
Label(frame, text="Priority:").grid(row=1, column=2)
Entry(frame, textvariable=priority_var).grid(row=1, column=3)
Label(frame, text="Deadline (YYYY-MM-DD):").grid(row=2, column=0)
Entry(frame, textvariable=deadline_var).grid(row=2, column=1)

Button(frame, text="Add Task", command=add_task).grid(row=2, column=2)
Button(frame, text="Mark Done", command=mark_done).grid(row=2, column=3)
Button(frame, text="Delete Task", command=delete_task).grid(row=2, column=4)

# --- Treeview for displaying tasks ---
columns = ("ID","Title","Category","Priority","Status","Created","Deadline")
tree = ttk.Treeview(root, columns=columns, show='headings', height=15)
for col in columns:
    tree.heading(col, text=col)
tree.pack(pady=20, fill=X)

# --- Filter and Report Buttons ---
filter_frame = Frame(root)
filter_frame.pack()
Label(filter_frame, text="Filter by Status:").grid(row=0, column=0)
ttk.Combobox(filter_frame, textvariable=status_var, values=["All","Pending","Done"], width=10).grid(row=0,column=1)
Label(filter_frame, text="Filter by Category:").grid(row=0, column=2)
ttk.Combobox(filter_frame, textvariable=filter_category_var, values=["All"], width=10).grid(row=0,column=3)
Button(filter_frame, text="Apply Filter", command=filter_tasks).grid(row=0,column=4)
Button(filter_frame, text="Generate Report", command=generate_report).grid(row=0,column=5)
Button(filter_frame, text="Show Chart", command=show_chart).grid(row=0,column=6)

# Initial load
refresh_tasks()
check_deadlines()

root.mainloop()
