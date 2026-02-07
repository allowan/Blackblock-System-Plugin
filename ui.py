import tkinter as tk
from tkinter import messagebox
import json
import subprocess

def load_data():
    try:
        with open("courses_assignments.json", "r", encoding="utf-8") as f:
            return json.load(f)  
    except FileNotFoundError:
        return {} 


def display_courses():
    # 清除原有显示内容
    for widget in course_frame.winfo_children():
        widget.destroy()

    # 先筛选出有作业的课程
    for course_name, course_info in courses.items():
        assignments = course_info["assignments"]
        
        # 只有有作业的课程才显示
        if assignments:
            course_label = tk.Label(course_frame, text=course_name, font=("Arial", 14, "bold"))
            course_label.pack(anchor="w", padx=10)

            # 把未完成的作业放到前面
            pending_assignments = [a for a in assignments if not a["submitted"]]
            completed_assignments = [a for a in assignments if a["submitted"]]

            # 显示未完成的作业
            for assignment in pending_assignments:
                assignment_frame = tk.Frame(course_frame)
                assignment_frame.pack(anchor="w", padx=20, pady=5)

                assignment_label = tk.Label(assignment_frame, text=f"{assignment['title']} - {assignment['ddl']}")
                assignment_label.pack(side="left")

                # 显示作业内容
                content_label = tk.Label(assignment_frame, text=f"内容: {assignment['content']}", font=("Arial", 10, "italic"))
                content_label.pack(side="left", padx=10)


            # 显示已完成的作业
            for assignment in completed_assignments:
                assignment_label = tk.Label(course_frame, text=f"{assignment['title']} - 已提交", font=("Arial", 12), fg="green")
                assignment_label.pack(anchor="w", padx=20)

def update_json():
    try:
        subprocess.run(["python", "update.py"], check=True)  # 执行 update.py 脚本
        messagebox.showinfo("提示", "作业数据已更新!")
        load_and_refresh_data()  # 更新数据并刷新界面
    except subprocess.CalledProcessError:
        messagebox.showerror("错误", "更新作业数据时出错!")

# 重新加载并刷新界面
def load_and_refresh_data():
    global courses
    courses = load_data()
    display_courses()  # 刷新界面

# 创建主窗口
root = tk.Tk()
root.title("课程作业清单")
root.geometry("500x500")

# 创建Canvas和Scrollbar
canvas = tk.Canvas(root)
scrollbar = tk.Scrollbar(root, orient="vertical", command=canvas.yview)
scrollable_frame = tk.Frame(canvas)

scrollable_frame.bind(
    "<Configure>",
    lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
)

canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
canvas.configure(yscrollcommand=scrollbar.set)

# 读取现有的 JSON 数据
courses = load_data()

# 创建课程显示区域
course_frame = tk.Frame(scrollable_frame)
course_frame.pack(fill="both", padx=10, pady=10)

# 将滚动条和Canvas显示到窗口中
canvas.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")

# 添加更新按钮
update_button = tk.Button(root, text="更新作业数据", command=update_json)
update_button.pack(pady=10)

# 初始显示课程
display_courses()

# 启动应用
root.mainloop()

