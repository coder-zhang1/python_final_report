# -*- coding: utf-8 -*-
"""GUI 骨架：只有布局和空回调，不含数据逻辑。"""

import tkinter as tk
from tkinter import ttk

CW, CH = 640, 360
AREAS = ["全部", "A", "B", "C", "D"]
COLS = ["时间", "温度", "振动", "区域", "高温"]


# ---------- 回调占位，后面填实现 ----------
def on_load():
    pass


def on_filter(event=None):
    pass


def on_export():
    pass


def refresh(area):
    """刷新表格 / 画布 / 摘要，暂时空着。"""
    pass


# ---------- 主窗口 ----------
root = tk.Tk()
root.title("传感器监控台")
root.geometry("1280x820")
root.resizable(False, False)
root.columnconfigure(0, weight=1)
root.rowconfigure(1, weight=1)

# ---------- 顶部工具栏 ----------
bar = ttk.Frame(root, borderwidth=5, relief="ridge", height=100)
bar.grid(row=0, column=0, sticky="ew", padx=5, pady=5)
bar.grid_propagate(False)
bar.columnconfigure(3, weight=1)

btn_load = ttk.Button(bar, text="加载 CSV", command=on_load)
btn_load.grid(row=0, column=0, padx=8, pady=8)

combo = ttk.Combobox(bar, values=AREAS, state="readonly", width=12)
combo.set("全部")
combo.grid(row=0, column=1, padx=8, pady=8)
combo.bind("<<ComboboxSelected>>", on_filter)

btn_export = ttk.Button(bar, text="导出报告", command=on_export)
btn_export.grid(row=0, column=2, padx=8, pady=8)

lbl_status = ttk.Label(bar, text="尚未加载数据", anchor="w")
lbl_status.grid(row=0, column=3, sticky="ew", padx=8)

# ---------- 主体容器 ----------
body = ttk.Frame(root)
body.grid(row=1, column=0, sticky="nsew", padx=5, pady=(0, 5))
body.columnconfigure(0, weight=1)
body.columnconfigure(1, weight=0)
body.rowconfigure(0, weight=1)

# ---------- 左侧表格 ----------
left = ttk.Frame(body, borderwidth=5, relief="ridge")
left.grid(row=0, column=0, sticky="nsew", padx=(0, 5))
left.columnconfigure(0, weight=1)
left.rowconfigure(0, weight=1)

tree = ttk.Treeview(left, columns=COLS, show="headings", height=18)
for c in COLS:
    tree.heading(c, text=c)
    tree.column(c, width=120, anchor="center")
tree.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)

sb = ttk.Scrollbar(left, orient="vertical", command=tree.yview)
sb.grid(row=0, column=1, sticky="ns", pady=5)
tree.configure(yscrollcommand=sb.set)
tree.tag_configure("hot", foreground="red")

# ---------- 右侧画布 + 文本 ----------
right = ttk.Frame(body, borderwidth=5, relief="ridge")
right.grid(row=0, column=1, sticky="nsew")
right.columnconfigure(0, weight=1)
right.rowconfigure(0, weight=0)
right.rowconfigure(1, weight=1)

canvas = tk.Canvas(
    right,
    width=CW,
    height=CH,
    bg="white",
    highlightthickness=1,
    highlightbackground="#999",
)
canvas.grid(row=0, column=0, sticky="n", padx=5, pady=5)

txt = tk.Text(right, wrap="word", state="disabled", height=12)
txt.grid(row=1, column=0, sticky="nsew", padx=5, pady=(0, 5))

root.mainloop()
