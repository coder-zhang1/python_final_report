# import random
import tkinter as tk
import functools
import time

from tkinter import ttk, messagebox, filedialog
from datetime import datetime

from EquipmentMonitor import EquipmentMonitor

"""装饰 `MonitorApp` 的按钮回调方法，
捕获异常后写入日志并 `messagebox.showerror` 弹窗提示，保
证界面不会因单次操作失败而退出"""


def safe_action(func):
    @functools.wraps(func)
    def wrapper(*args, **kargs):
        try:
            result = func(*args, **kargs)
            return result
        except Exception as e:
            show_info = f"{type(e).__name__}:{e}"
            messagebox.showerror("错误", show_info)
            ts = time.strftime("%Y-%m-%d %H:%M:%S")
            log_line = f"{ts} 回调方法：{func.__name__}|状态：FAILED|异常{show_info}\n"
            with open("monitor.log", mode="a", encoding="utf-8") as f:
                f.write(log_line)

    return wrapper


class MonitorApp:
    def __init__(self) -> None:
        self.values: list[str] = ["全部", "A", "B", "C", "D"]
        self.clos: list[str] = ["时间", "温度", "振动", "区域", "高温"]

        self.monitor = EquipmentMonitor()
        self.current_filter = "全部"

    def create_window(self) -> None:
        # 主窗口
        root = tk.Tk()
        root.title("传感器检测")
        root.geometry("1280x770")
        root.resizable(False, False)
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)
        root.rowconfigure(1, weight=1)

        # tool_bar
        tool_bar = tk.Frame(root, height=50, relief="ridge")
        tool_bar.grid(row=0, column=0, sticky="ew", padx=5, pady=5)

        # button
        button_load = ttk.Button(
            tool_bar, text="加载CSV", command=safe_action(self.load_csv)
        )
        button_load.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)

        self.combo = ttk.Combobox(tool_bar, values=self.values, state="readonly")
        self.combo.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)
        self.combo.set("全部")
        self.combo.bind("<<ComboboxSelected>>", self.on_filter_change)

        # button
        button_export = ttk.Button(
            tool_bar,
            text="导出报告",
            command=self.export_report,
        )
        button_export.grid(row=0, column=2, sticky="nsew", padx=5, pady=5)

        # label
        self.lbl_status = ttk.Label(tool_bar, text="状态：等待加载信息")
        self.lbl_status.grid(row=0, column=3, padx=5, pady=5)

        for i in range(4):
            tool_bar.columnconfigure(i, weight=1)

        # ---主容器
        body = ttk.Frame(root, height=720, width=1280, relief="ridge")
        body.grid(row=1, column=0, padx=5, pady=5)
        body.rowconfigure(0, weight=1)
        for i in range(2):
            body.columnconfigure(i, weight=1)

        # ---表格---
        left = ttk.Frame(body, width=640, height=720, relief="ridge")
        left.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        left.columnconfigure(0, weight=1)
        left.columnconfigure(1, weight=0)
        left.rowconfigure(0, weight=1)

        self.tree = ttk.Treeview(left, columns=self.clos, show="headings", height=18)
        for c in self.clos:
            self.tree.column(c, width=120, anchor="center")
            self.tree.heading(c, text=c)

        self.tree.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        # for i in range(50):
        #     a = random.randint(1, 100)
        #     b = random.randint(1, 100)
        #     c = random.randint(1, 100)
        #     d = random.randint(1, 100)
        #     e = random.randint(1, 100)
        #     tree.insert("", "end", values=(a, b, c, d, e))
        # ---滑块
        scrollbar = tk.Scrollbar(
            left, orient="vertical", command=safe_action(self.tree.yview)
        )
        self.tree["yscrollcommand"] = scrollbar.set
        scrollbar.grid(row=0, column=1, sticky="ns")
        # scrollbar.grid()

        right = ttk.Frame(body, width=640, height=720, relief="ridge")
        right.grid(row=0, column=1, sticky="nsew")
        # ---画布
        self.canvas = tk.Canvas(right, width=640, height=360)
        self.canvas.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)

        # ---文本
        self.text_info = tk.Text(right, state="disabled")
        self.text_info.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
        root.mainloop()

    def update_treeview(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        cur_data = self.monitor.data
        filter_data = []
        if self.current_filter != "全部":
            filter_data = [d for d in cur_data if d.iso_zone == self.current_filter]
        else:
            filter_data = cur_data
        for i in filter_data:
            self.tree.insert(
                "",
                "end",
                values=(
                    i.timestamp,
                    i.temperature,
                    i.vibration,
                    i.iso_zone,
                    "是" if i.is_high_temp else "否",
                ),
            )

    def load_csv(self):
        file_path = filedialog.askopenfilename(
            title="选择文件", filetypes=[("CSV", "*.csv"), ("所有文件", "*.*")]
        )
        if not file_path:
            return

        self.monitor.summarize(file_path)
        self.current_filter = "全部"
        self.combo.set("全部")
        self.refresh_ui()
        self.lbl_status.config(
            text=f"已加载{len(self.monitor.data)+len(self.monitor.errors)}条数据|有效{len(self.monitor.data)}条|异常{len(self.monitor.errors)}"
        )

    def on_filter_change(self, event=None):
        self.current_filter = self.combo.get()
        self.refresh_ui()

    def update_chart(self):

        self.canvas.delete("all")

        if not self.monitor.data:
            self.canvas.create_text(320, 180, text="数据为空")
            return

        if self.current_filter != "全部":
            tmp_data = [
                d for d in self.monitor.data if d.iso_zone == self.current_filter
            ]
            cur_data = tmp_data[-20:]
        else:
            cur_data = self.monitor.data[-20:]
        n = len(cur_data)
        # 640x360
        topmargin = 20
        leftmargin = 40
        rightmargin = 10
        bottommargin = 20
        gap = 20
        plot_w = 640 - leftmargin - rightmargin
        # p1
        p1_top = topmargin
        p1_bottom = (360 - gap) / 2
        p1_left = leftmargin
        p1_right = 640 - rightmargin

        # p2
        p2_top = p1_bottom + gap
        p2_bottom = 360 - bottommargin
        p2_left = leftmargin
        p2_right = 640 - rightmargin

        vib_data = [i.vibration for i in cur_data]
        tem_data = [i.temperature for i in cur_data]
        time_data = [i.timestamp for i in cur_data]

        def get_y_range(data):
            min_val, max_val = min(data), max(data)
            if min_val == max_val:
                min_val -= 1
                max_val += 1
            diff = max_val - min_val
            return min_val - diff * 0.1, max_val + diff * 0.1

        min_vib, max_vib = get_y_range(vib_data)
        min_tem, max_tem = get_y_range(tem_data)

        def get_x(i):
            if n == 1:
                return leftmargin + plot_w / 2
            return leftmargin + i * (plot_w / n)

        def get_y(val, min_val, max_val, top, bottom):
            if min_val == max_val:
                return bottom + (top - bottom) / 2
            h = (bottom - top) * (val - min_val) / (max_val - min_val)
            return bottom - h

        def draw_axes_and_grid(top, bottom, min_val, max_val, title):
            # self.canvas.create_text(left_margin + plot_w / 2, top_y - 12, text=title, font=("Arial", 11, "bold"))
            self.canvas.create_text(
                leftmargin + (plot_w) / 2,
                top - 12,
                text=title,
                font=("楷体", 11, "bold"),
            )
            numy_ticks = 4

            for i in range(numy_ticks + 1):
                ratio = (bottom - top) / (numy_ticks)
                val = i / (numy_ticks + 1) * (max_val - min_val) + min_val
                self.canvas.create_line(
                    leftmargin,
                    bottom - i * ratio,
                    leftmargin + plot_w,
                    bottom - i * ratio,
                    fill="#c6b7b7",
                    dash=(2, 2),
                )
                self.canvas.create_text(
                    leftmargin - 21,
                    bottom - i * ratio,
                    text=f"{val:.2f}",
                    fill="#eb1616",
                    font=("楷体", 10),
                )

            if n > 1:
                x_ratio = plot_w / n
                for i in range(n + 1):
                    self.canvas.create_line(
                        leftmargin + i * x_ratio,
                        bottom,
                        leftmargin + i * x_ratio,
                        top,
                        fill="#c6b7b7",
                        dash=(2, 2),
                    )

            self.canvas.create_rectangle(
                leftmargin, top, leftmargin + plot_w, bottom, outline="black"
            )

        draw_axes_and_grid(
            p1_top, p1_bottom, min_tem, max_tem, title="温度趋势 (Temperature)"
        )
        draw_axes_and_grid(
            p2_top, p2_bottom, min_vib, max_vib, title="振动趋势(Vibration)"
        )

        def draw_line(data, min_val, max_val, top, bottom, color):

            n = len(data)
            if n == 1:
                pass

            for i in range(1, n):
                self.canvas.create_line(
                    get_x(i - 1),
                    get_y(
                        data[i - 1],
                        min_val=min_val,
                        max_val=max_val,
                        top=top,
                        bottom=bottom,
                    ),
                    get_x(i),
                    get_y(
                        data[i],
                        min_val=min_val,
                        max_val=max_val,
                        top=top,
                        bottom=bottom,
                    ),
                    fill=color,
                    width=2,
                )

        draw_line(tem_data, min_tem, max_tem, p1_top, p1_bottom, "blue")
        draw_line(vib_data, min_vib, max_vib, p2_top, p2_bottom, "red")

        def format_time(t):
            if hasattr(t, "strftime"):
                return t.strftime("%H:%M:%S")
            s = str(t)
            return s[-8:] if len(s) > 8 else s

        if n > 0:
            start_time = time_data[0]
            end_time = time_data[-1]

            self.canvas.create_text(
                leftmargin + 30, p2_bottom + 12, text=format(start_time)
            )
            self.canvas.create_text(
                leftmargin + plot_w - 60, p2_bottom + 12, text=format(end_time)
            )

        if n > 2:
            mid_time = time_data[n // 2]
            self.canvas.create_text(
                (2 * leftmargin + plot_w) / 2,
                p2_bottom + 12,
                text=format(mid_time),
            )

        # def get_y(num):
        # h = num * (350 / max_vib)
        # return vib_y - h

        # for i in range(len(vib_data) - 1):
        #     self.canvas.create_line(
        #         float(get_x(i)),
        #         float(get_y(vib_data[i])),
        #         float(get_x(i + 1)),
        #         float(get_y(vib_data[i + 1])),
        #         fill="red",
        #         width=2,
        #     )

    def update_textinfo(self):

        self.text_info.config(state="normal")
        self.text_info.delete(1.0, tk.END)

        if not self.monitor.data:
            self.text_info.insert(1.0, "暂无信息，请先加载CSV")
        else:
            advice = self.monitor.maintenance_advice(self.current_filter)

            total_num, t_low, t_high, v_max, v_avg, t_max, t_avg, dd = (
                self.monitor.total_num,
                self.monitor.time_low,
                self.monitor.time_high,
                self.monitor.vibration_max_value,
                self.monitor.vibration_averge_value,
                self.monitor.temperature_max_value,
                self.monitor.temperature_averge_value,
                self.monitor.dd,
            )

            info_text = f"【统计摘要】\n"
            info_text += f"总读数: {total_num} | 有效: {len(self.monitor.data)}\n"
            info_text += f"温度范围: {t_low} ~ {t_high}\n"
            info_text += f"最高温: {t_max:.1f}°C | 平均温: {t_avg:.1f}°C\n"
            info_text += f"最大振动: {v_max:.2f}mm/s | 平均振动: {v_avg:.2f}mm/s\n"
            info_text += f"- 振动区域分布: A区: {(dd['A']/total_num)*100:.2f}% | B区: {(dd['B']/total_num)*100:.2f}% | C区: {(dd['C']/total_num)*100:.2f}% | D区: {(dd['D']/total_num)*100:.2f}%\n"

            info_text += f"维护建议\n"

            for line in advice:
                info_text += f"{line}\n"
            self.text_info.insert(tk.END, info_text)

        self.text_info.config(state="disabled")

    def refresh_ui(self):
        self.update_treeview()
        self.update_chart()
        self.update_textinfo()

    def export_report(self):
        if not self.monitor.data:
            messagebox.showwarning("提示", "没有数据可导出")
            return
        try:
            file_path = filedialog.asksaveasfilename(
                title="导出监控报告",  # 对话框标题
                defaultextension=".txt",  # ⭐ 用户未输入后缀时自动补充
                initialfile="report.txt",  # 默认预填的文件名
                initialdir="./",  # 默认打开目录
                filetypes=[  # 文件类型下拉选项
                    ("文本文件", "*.txt"),
                    ("CSV文件", "*.csv"),
                    ("所有文件", "*.*"),
                ],
            )
            self.monitor.write_report(file_path)
            messagebox.showinfo("成功", f"报告已保存到{file_path}")
        except Exception as e:
            messagebox.showerror("错误", f"导出失败：{e}")


if __name__ == "__main__":
    app = MonitorApp()
    app.create_window()
