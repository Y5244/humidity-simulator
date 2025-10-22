import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import matplotlib.animation as animation
from datetime import datetime
import numpy as np
from simulator import HumidityTesterSim


class HumiditySimulatorApp:
    """湿度仿真系统主界面"""

    def __init__(self, master):
        self.master = master
        self.master.title("多场景智能湿度测试装置 - 仿真系统 v1.0")
        self.master.geometry("1200x800")
        self.master.minsize(1000, 700)

        # 初始化仿真器
        self.simulator = HumidityTesterSim()

        # 创建界面
        self.setup_gui()

        # 启动动画
        self.setup_plots()
        self.ani = animation.FuncAnimation(self.fig, self.update_plots, interval=1000, cache_frame_data=False)

        # 启动仿真
        self.simulator.start_simulation()

        # 绑定关闭事件
        self.master.protocol("WM_DELETE_WINDOW", self.on_closing)

    def setup_gui(self):
        """设置图形界面"""
        # 创建主框架
        main_frame = ttk.Frame(self.master)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # 顶部控制面板
        self.setup_control_panel(main_frame)

        # 图表区域
        self.setup_plot_area(main_frame)

        # 状态栏
        self.setup_status_bar(main_frame)

    def setup_control_panel(self, parent):
        """设置控制面板"""
        control_frame = ttk.LabelFrame(parent, text="控制面板", padding="10")
        control_frame.pack(fill=tk.X, pady=(0, 10))

        # 第一行：场景选择
        scene_frame = ttk.Frame(control_frame)
        scene_frame.pack(fill=tk.X, pady=5)

        ttk.Label(scene_frame, text="测试场景:").pack(side=tk.LEFT)

        self.scenario_var = tk.StringVar(value="agriculture")
        scenarios = [
            ("温室大棚", "agriculture"),
            ("电子车间", "industrial"),
            ("博物馆", "museum"),
            ("自定义", "custom")
        ]

        for text, value in scenarios:
            ttk.Radiobutton(scene_frame, text=text, variable=self.scenario_var,
                            value=value, command=self.on_scenario_change).pack(side=tk.LEFT, padx=10)

        # 第二行：阈值设置
        threshold_frame = ttk.Frame(control_frame)
        threshold_frame.pack(fill=tk.X, pady=5)

        # 空气湿度阈值
        ttk.Label(threshold_frame, text="空气湿度阈值:").grid(row=0, column=0, sticky=tk.W)
        self.air_low = ttk.Entry(threshold_frame, width=5)
        self.air_low.insert(0, "60")
        self.air_low.grid(row=0, column=1, padx=5)
        ttk.Label(threshold_frame, text="%~").grid(row=0, column=2)
        self.air_high = ttk.Entry(threshold_frame, width=5)
        self.air_high.insert(0, "80")
        self.air_high.grid(row=0, column=3, padx=5)
        ttk.Label(threshold_frame, text="%").grid(row=0, column=4)

        # 土壤湿度阈值
        ttk.Label(threshold_frame, text="土壤湿度阈值:").grid(row=0, column=5, padx=(20, 0), sticky=tk.W)
        self.soil_low = ttk.Entry(threshold_frame, width=5)
        self.soil_low.insert(0, "30")
        self.soil_low.grid(row=0, column=6, padx=5)
        ttk.Label(threshold_frame, text="%~").grid(row=0, column=7)
        self.soil_high = ttk.Entry(threshold_frame, width=5)
        self.soil_high.insert(0, "70")
        self.soil_high.grid(row=0, column=8, padx=5)
        ttk.Label(threshold_frame, text="%").grid(row=0, column=9)

        ttk.Button(threshold_frame, text="应用阈值",
                   command=self.update_thresholds).grid(row=0, column=10, padx=10)

        # 第三行：功能按钮
        button_frame = ttk.Frame(control_frame)
        button_frame.pack(fill=tk.X, pady=5)

        ttk.Button(button_frame, text="导出数据", command=self.export_data).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="重置仿真", command=self.reset_simulation).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="查看统计", command=self.show_statistics).pack(side=tk.LEFT, padx=5)

        self.alarm_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(button_frame, text="启用报警", variable=self.alarm_var,
                        command=self.toggle_alarm).pack(side=tk.LEFT, padx=20)

    def setup_plot_area(self, parent):
        """设置图表区域"""
        plot_frame = ttk.Frame(parent)
        plot_frame.pack(fill=tk.BOTH, expand=True, pady=10)

        # 创建Matplotlib图形
        self.fig = Figure(figsize=(10, 8), dpi=100)
        self.ax1 = self.fig.add_subplot(211)  # 空气湿度
        self.ax2 = self.fig.add_subplot(212)  # 土壤湿度

        # 初始化曲线
        self.air_true_line, = self.ax1.plot([], [], 'r-', label='真实值', linewidth=1, alpha=0.7)
        self.air_raw_line, = self.ax1.plot([], [], 'g-', label='传感器原始值', linewidth=1, alpha=0.7)
        self.air_filtered_line, = self.ax1.plot([], [], 'b-', label='滤波后值', linewidth=2)

        self.soil_true_line, = self.ax2.plot([], [], 'r-', label='真实值', linewidth=1, alpha=0.7)
        self.soil_raw_line, = self.ax2.plot([], [], 'g-', label='传感器原始值', linewidth=1, alpha=0.7)
        self.soil_filtered_line, = self.ax2.plot([], [], 'b-', label='滤波后值', linewidth=2)

        # 设置图表属性
        self.ax1.set_ylabel('空气湿度 (%)')
        self.ax1.set_title('空气湿度监测')
        self.ax1.legend()
        self.ax1.grid(True, alpha=0.3)

        self.ax2.set_ylabel('土壤湿度 (%)')
        self.ax2.set_xlabel('时间 (秒)')
        self.ax2.set_title('土壤湿度监测')
        self.ax2.legend()
        self.ax2.grid(True, alpha=0.3)

        # 创建Tkinter画布
        self.canvas = FigureCanvasTkAgg(self.fig, master=plot_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def setup_status_bar(self, parent):
        """设置状态栏"""
        status_frame = ttk.Frame(parent)
        status_frame.pack(fill=tk.X, pady=5)

        # 当前值显示
        values_frame = ttk.LabelFrame(status_frame, text="当前监测值", padding="5")
        values_frame.pack(fill=tk.X)

        # 空气湿度
        ttk.Label(values_frame, text="空气湿度:").grid(row=0, column=0, sticky=tk.W)
        self.air_value_label = ttk.Label(values_frame, text="--%", foreground="blue", font=('Arial', 12, 'bold'))
        self.air_value_label.grid(row=0, column=1, padx=10, sticky=tk.W)

        # 土壤湿度
        ttk.Label(values_frame, text="土壤湿度:").grid(row=0, column=2, sticky=tk.W, padx=(20, 0))
        self.soil_value_label = ttk.Label(values_frame, text="--%", foreground="green", font=('Arial', 12, 'bold'))
        self.soil_value_label.grid(row=0, column=3, padx=10, sticky=tk.W)

        # 温度
        ttk.Label(values_frame, text="温度:").grid(row=0, column=4, sticky=tk.W, padx=(20, 0))
        self.temp_value_label = ttk.Label(values_frame, text="--°C", foreground="red", font=('Arial', 12, 'bold'))
        self.temp_value_label.grid(row=0, column=5, padx=10, sticky=tk.W)

        # 报警状态
        self.air_alarm_label = ttk.Label(values_frame, text="正常", foreground="green")
        self.air_alarm_label.grid(row=0, column=6, padx=20, sticky=tk.W)

        self.soil_alarm_label = ttk.Label(values_frame, text="正常", foreground="green")
        self.soil_alarm_label.grid(row=0, column=7, padx=20, sticky=tk.W)

        # 数据统计
        ttk.Label(values_frame, text="数据点数:").grid(row=0, column=8, sticky=tk.W, padx=(20, 0))
        self.data_count_label = ttk.Label(values_frame, text="0")
        self.data_count_label.grid(row=0, column=9, padx=5, sticky=tk.W)

    def setup_plots(self):
        """初始化图表"""
        self.ax1.set_xlim(0, 60)
        self.ax1.set_ylim(0, 100)
        self.ax2.set_xlim(0, 60)
        self.ax2.set_ylim(0, 100)

    def update_plots(self, frame):
        """更新图表数据"""
        if not self.simulator.history:
            return

        # 获取最近60秒的数据
        recent_data = [d for d in self.simulator.history if d['time'] > self.simulator.history[-1]['time'] - 60]

        if not recent_data:
            return

        times = [d['time'] for d in recent_data]

        # 更新空气湿度图表
        air_true = [d['true_air'] for d in recent_data]
        air_raw = [d['air_raw'] for d in recent_data]
        air_filtered = [d['air_filtered'] for d in recent_data]

        self.air_true_line.set_data(times, air_true)
        self.air_raw_line.set_data(times, air_raw)
        self.air_filtered_line.set_data(times, air_filtered)

        # 更新土壤湿度图表
        soil_true = [d['true_soil'] for d in recent_data]
        soil_raw = [d['soil_raw'] for d in recent_data]
        soil_filtered = [d['soil_filtered'] for d in recent_data]

        self.soil_true_line.set_data(times, soil_true)
        self.soil_raw_line.set_data(times, soil_raw)
        self.soil_filtered_line.set_data(times, soil_filtered)

        # 调整坐标轴范围
        if times:
            self.ax1.set_xlim(min(times), max(times))
            self.ax2.set_xlim(min(times), max(times))

        # 更新当前值显示
        latest = self.simulator.history[-1]
        self.air_value_label.config(text=f"{latest['air_filtered']:.1f}%")
        self.soil_value_label.config(text=f"{latest['soil_filtered']:.1f}%")
        self.temp_value_label.config(text=f"{latest['temperature']:.1f}°C")

        # 更新报警状态
        if latest['air_alarm']:
            self.air_alarm_label.config(text="⚠️报警", foreground="red")
            self.ax1.set_facecolor('#ffcccc')
        else:
            self.air_alarm_label.config(text="正常", foreground="green")
            self.ax1.set_facecolor('white')

        if latest['soil_alarm']:
            self.soil_alarm_label.config(text="⚠️报警", foreground="red")
            self.ax2.set_facecolor('#ffcccc')
        else:
            self.soil_alarm_label.config(text="正常", foreground="green")
            self.ax2.set_facecolor('white')

        # 更新数据统计
        self.data_count_label.config(text=str(len(self.simulator.history)))

        self.canvas.draw_idle()

    def on_scenario_change(self):
        """场景切换事件"""
        scenario = self.scenario_var.get()
        self.simulator.set_scenario(scenario)

    def update_thresholds(self):
        """更新阈值设置"""
        try:
            air_low = float(self.air_low.get())
            air_high = float(self.air_high.get())
            soil_low = float(self.soil_low.get())
            soil_high = float(self.soil_high.get())

            if air_low >= air_high or soil_low >= soil_high:
                messagebox.showerror("错误", "阈值下限必须小于上限")
                return

            self.simulator.air_threshold = [air_low, air_high]
            self.simulator.soil_threshold = [soil_low, soil_high]

            # 在图表上显示阈值线
            self.ax1.axhline(y=air_low, color='orange', linestyle='--', alpha=0.7)
            self.ax1.axhline(y=air_high, color='orange', linestyle='--', alpha=0.7)
            self.ax2.axhline(y=soil_low, color='orange', linestyle='--', alpha=0.7)
            self.ax2.axhline(y=soil_high, color='orange', linestyle='--', alpha=0.7)

            messagebox.showinfo("成功", "阈值已更新")

        except ValueError:
            messagebox.showerror("错误", "请输入有效的数字")

    def toggle_alarm(self):
        """切换报警状态"""
        self.simulator.alarm_enabled = self.alarm_var.get()

    def export_data(self):
        """导出数据"""
        filename = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
            title="导出数据到Excel"
        )

        if filename:
            success, message = self.simulator.export_data(filename)
            if success:
                messagebox.showinfo("成功", message)
            else:
                messagebox.showerror("错误", message)

    def reset_simulation(self):
        """重置仿真"""
        self.simulator.reset()
        self.setup_plots()
        messagebox.showinfo("提示", "仿真已重置")

    def show_statistics(self):
        """显示统计信息"""
        stats = self.simulator.get_statistics()

        if not stats:
            messagebox.showinfo("统计", "暂无数据")
            return

        stats_text = f"""数据统计信息:

数据点数: {stats['data_count']}
报警次数: {stats['alarm_count']}
传输成功率: {stats['transmission_rate']:.1f}%

空气湿度:
  平均值: {stats['air_mean']:.2f}%
  标准差: {stats['air_std']:.2f}%

土壤湿度:
  平均值: {stats['soil_mean']:.2f}%
  标准差: {stats['soil_std']:.2f}%
        """

        messagebox.showinfo("数据统计", stats_text)

    def on_closing(self):
        """程序关闭事件"""
        self.simulator.stop_simulation()
        self.master.quit()
        self.master.destroy()