import tkinter as tk
from tkinter import messagebox
import json
import subprocess
import os
import time
import re

CONFIG_FILE = "config.json"


def load_config():
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {
            "account": {"username": "", "password": ""},
            "semester": ""
        }

def save_config(config):
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)


def load_data():
    try:
        with open("courses_assignments.json", "r", encoding="utf-8") as f:
            return json.load(f)  
    except FileNotFoundError:
        return {} 


def open_settings():
    config = load_config()

    settings_win = tk.Toplevel(root)
    settings_win.title("设置")
    settings_win.geometry("300x280")
    settings_win.transient(root)   # 依附主窗口
    settings_win.grab_set()         # 模态窗口

    # ===== 学号 =====
    tk.Label(settings_win, text="学号").pack(anchor="w", padx=20, pady=(10, 0))
    username_var = tk.StringVar(value=config["account"]["username"])
    tk.Entry(settings_win, textvariable=username_var).pack(fill="x", padx=20)

    # ===== 密码 =====
    tk.Label(settings_win, text="密码").pack(anchor="w", padx=20, pady=(10, 0))
    password_var = tk.StringVar(value=config["account"]["password"])
    tk.Entry(settings_win, textvariable=password_var, show="*").pack(fill="x", padx=20)

    # ===== 学期 =====
    tk.Label(settings_win, text="学期").pack(anchor="w", padx=20, pady=(10, 0))
    semester_var = tk.StringVar(value=config["semester"])
    tk.Entry(settings_win, textvariable=semester_var).pack(fill="x", padx=20)

    tk.Label(
        settings_win,
        text="格式：2025SP / 2025SU / 2025FA",
        font=("Arial", 9),
        fg="gray"
    ).pack(anchor="w", padx=20, pady=(2, 0))

    # ===== 保存按钮 =====
    def save_and_close():
        new_config = {
            "account": {
                "username": username_var.get().strip(),
                "password": password_var.get().strip()
            },
            "semester": semester_var.get().strip().upper()
        }

        if not new_config["account"]["username"] or not new_config["account"]["password"]:
            messagebox.showerror("错误", "学号和密码不能为空")
            return
        
        semester = semester_var.get().strip().upper()

        if not re.fullmatch(r"\d{4}(SP|SU|FA)", semester):
            messagebox.showerror(
                "学期格式错误",
                "学期格式应为：YYYYSP / YYYYSU / YYYYFA\n例如：2025FA"
            )
            return

        save_config(new_config)
        messagebox.showinfo("成功", "设置已保存")
        settings_win.destroy()

    tk.Button(settings_win, text="保存", command=save_and_close).pack(pady=15)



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
root.geometry("500x600")

main_frame = tk.Frame(root)
main_frame.pack(fill="both", expand=True)

# 创建Canvas和Scrollbar
canvas = tk.Canvas(main_frame)
scrollbar = tk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)

scrollable_frame = tk.Frame(canvas)

scrollable_frame.bind(
    "<Configure>",
    lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
)

canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
canvas.configure(yscrollcommand=scrollbar.set)

canvas.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")

# 创建课程显示区域
course_frame = tk.Frame(scrollable_frame)
course_frame.pack(fill="both", padx=10, pady=10)

# 读取现有的 JSON 数据
courses = load_data()
display_courses()

btn_frame = tk.Frame(root)
btn_frame.pack(pady=5)

update_button = tk.Button(btn_frame, text="更新作业数据", command=update_json)
update_button.pack(side="left", padx=5)

settings_button = tk.Button(btn_frame, text="设置", command=open_settings)
settings_button.pack(side="left", padx=5)

# 启动应用
root.mainloop()

