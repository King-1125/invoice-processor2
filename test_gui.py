#!/usr/bin/env python3
"""测试 tkinter 是否正常"""
import tkinter as tk
from tkinter import messagebox

root = tk.Tk()
root.title("🐾 斯比的测试窗口")
root.geometry("400x300")

label = tk.Label(root, text="如果你看到这个窗口\n说明 tkinter 正常工作！", font=("Arial", 16))
label.pack(pady=50)

def on_click():
    messagebox.showinfo("成功", "界面功能正常！可以运行发票程序了")

btn = tk.Button(root, text="点我测试", command=on_click, font=("Arial", 14))
btn.pack()

print("✅ 窗口已创建，请查看屏幕是否有窗口弹出")
root.mainloop()
print("窗口已关闭")
