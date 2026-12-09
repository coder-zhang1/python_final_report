# import tkinter as tk
# from tkinter import ttk

# # def calculate(*args):
# #     try:
# #         value = float(feet.get())
# #         meters.set(round(0.3048 * value, 4))
# #     except ValueError:
# #         pass


# # root = Tk()
# # root.title("Feet to Meters")

# # mainframe = ttk.Frame(root, padding=(3, 3, 12, 12))
# # mainframe.grid(column=0, row=0, sticky=(N, W, E, S))

# # feet = StringVar()
# # feet_entry = ttk.Entry(mainframe, width=7, textvariable=feet)
# # feet_entry.grid(column=2, row=1, sticky=(W, E))

# # meters = StringVar()
# # ttk.Label(mainframe, textvariable=meters).grid(column=2, row=2, sticky=(W, E))

# # ttk.Button(mainframe, text="Calculate", command=calculate).grid(
# #     column=3, row=3, sticky=W
# # )

# # ttk.Label(mainframe, text="feet").grid(column=3, row=1, sticky=W)
# # ttk.Label(mainframe, text="is equivalent to").grid(column=1, row=2, sticky=E)
# # ttk.Label(mainframe, text="meters").grid(column=3, row=2, sticky=W)

# # root.columnconfigure(0, weight=1)
# # root.rowconfigure(0, weight=1)
# # mainframe.columnconfigure(2, weight=1)
# # for child in mainframe.winfo_children():
# #     child.grid_configure(padx=5, pady=5)

# # feet_entry.focus()
# # root.bind("<Return>", calculate)

# # root.mainloop()

# root = tk.Tk()
# s = ttk.Style()
# s.configure('TFrame',background='white',borderwidth=5,relief='solid')
# # frame["width"] = '2000p'
# # frame["height"] = '800p'
# frame = ttk.Frame(root,width=100,height=100,style='TFrame').grid()
# # frame['borderwidth'] = 20
# # frame['relief'] = 'solid'
# ss = ttk.Style()
# ss.configure('TLabel',font='TkMenufont',forefround='red',background="#530aff")
# label = ttk.Label(frame,text='加载CSV',style='TLabel').grid(column=0,row=0)
# bt = ttk.Button(frame,text='ok').grid(column=2,row=0)
# username = tk.StringVar()
# name = ttk.Entry(frame, textvariable=username,show='*').grid(row=2)


# root.mainloop()
# from tkinter import *
# from tkinter import ttk

# root = Tk()

# content = ttk.Frame(root)
# frame = ttk.Frame(content, borderwidth=5, relief="ridge", width=200, height=100)
# namelbl = ttk.Label(content, text="Name")
# name = ttk.Entry(content)

# onevar = BooleanVar(value=True)
# twovar = BooleanVar(value=False)
# threevar = BooleanVar(value=True)

# one = ttk.Checkbutton(content, text="One", variable=onevar, onvalue=True)
# two = ttk.Checkbutton(content, text="Two", variable=twovar, onvalue=True)
# three = ttk.Checkbutton(content, text="Three", variable=threevar, onvalue=True)
# ok = ttk.Button(content, text="Okay")
# cancel = ttk.Button(content, text="Cancel")

# content.grid(column=0, row=0)
# frame.grid(column=0, row=0, columnspan=3, rowspan=2)
# namelbl.grid(column=3, row=0, columnspan=2)
# name.grid(column=3, row=1, columnspan=2)
# one.grid(column=0, row=5)
# two.grid(column=1, row=5)
# three.grid(column=2, row=5)
# ok.grid(column=3, row=5)
# cancel.grid(column=4, row=5)
# content.columnconfigure(0, weight=3)
# content.columnconfigure(1, weight=3)
# content.columnconfigure(2, weight=3)
# content.columnconfigure(3, weight=1)
# content.columnconfigure(4, weight=1)
# content.rowconfigure(1, weight=1)
# root.columnconfigure(0, weight=1)
# root.rowconfigure(0, weight=1)
# root.mainloop()
import tkinter as tk
from tkinter import ttk

root = tk.Tk()
root.geometry("1280x820")
root.columnconfigure(0, weight=1)

menu = ttk.Frame(root, borderwidth=5, relief="ridge", width=1280, height=100)
table = ttk.Frame(root, borderwidth=5, relief="ridge", width=640, height=720)
graph = ttk.Frame(root, borderwidth=5, relief="ridge", width=640, height=360)
suggestion = ttk.Frame(root, borderwidth=5, relief="ridge", width=640, height=360)

item = ttk.Frame(table, width=640, height=50)

menu.grid(row=0, column=0, columnspan=2, sticky="ew", padx=5, pady=5)
table.grid(row=1, column=0, rowspan=2, sticky="nsew", padx=5, pady=5)
graph.grid(row=1, column=1, columnspan=2, sticky="nsew", padx=5, pady=5)
suggestion.grid(row=2, column=1, columnspan=2, sticky="nsew", padx=5, pady=5)

item.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)

for i in range(4):
    menu.columnconfigure(i, weight=1)

for i in range(5):
    item.columnconfigure(i, weight=1)
# row
root.columnconfigure(0, weight=1)
root.columnconfigure(1, weight=1)
root.rowconfigure(0, weight=0)
root.rowconfigure(1, weight=1)
root.rowconfigure(2, weight=1)

table.columnconfigure(0, weight=1)
table.rowconfigure(0, weight=0)

load_csv = ttk.Button(menu, text="加载CSV").grid(column=0, row=0, padx=5, sticky="nsew")
Combobox = ttk.Button(menu, text="Combobox").grid(
    column=1, row=0, padx=5, sticky="nsew"
)
load_report = ttk.Button(menu, text="导出报告").grid(
    column=2, row=0, padx=5, sticky="nsew"
)
load_csv = ttk.Label(menu, text="状态栏信息").grid(column=3, row=0, sticky="n")

item1 = ttk.Label(item, text="时间", anchor="center").grid(
    row=0, column=0, sticky="nsew"
)
item2 = ttk.Label(item, text="温度", anchor="center").grid(
    row=0, column=1, sticky="nsew"
)
item3 = ttk.Label(item, text="振动", anchor="center").grid(
    row=0, column=2, sticky="nsew"
)
item4 = ttk.Label(item, text="区域", anchor="center").grid(
    row=0, column=3, sticky="nsew"
)
item5 = ttk.Label(item, text="高温", anchor="center").grid(
    row=0, column=4, sticky="nsew"
)

root.mainloop()
