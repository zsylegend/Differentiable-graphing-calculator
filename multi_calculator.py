import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import numpy as np
import sympy as sp

class MultiCalculator:
    def __init__(self, root):
        self.root = root
        self.root.title("多功能计算器")
        self.root.geometry("800x700")
        self.root.resizable(True, True)
        
        # 创建主框架
        main_frame = ttk.Frame(root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 创建说明栏
        self.help_frame = ttk.LabelFrame(main_frame, text="使用说明", padding="10")
        self.help_frame.pack(fill=tk.X, pady=(0, 10))
        
        # 创建说明文本变量
        self.help_text = tk.StringVar()
        self.help_label = ttk.Label(self.help_frame, textvariable=self.help_text, font=("Microsoft YaHei", 9), wraplength=800, justify=tk.LEFT)
        self.help_label.pack(fill=tk.X)
        
        # 创建标签页控件
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # 创建三个功能模块
        self.create_scientific_calculator()
        self.create_graph_plotter()
        self.create_derivative_calculator()
        
        # 绑定标签页切换事件
        self.notebook.bind("<<NotebookTabChanged>>", lambda event: self.update_help_text())
        
        # 初始化说明文本
        self.update_help_text()
    
    def create_scientific_calculator(self):
        """创建科学计算器模块"""
        self.sci_frame = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.sci_frame, text="科学计算器")
        
        # 创建显示区域
        self.display_var = tk.StringVar(value="0")
        display_entry = ttk.Entry(self.sci_frame, textvariable=self.display_var, font=("Courier New", 16), justify=tk.RIGHT)
        display_entry.pack(fill=tk.X, pady=(0, 10), ipady=10)
        
        # 创建功能键区域
        func_frame = ttk.Frame(self.sci_frame)
        func_frame.pack(fill=tk.X, pady=(0, 5))
        
        funcs = ["sin", "cos", "tan", "asin", "acos", "atan", "ln", "log", "exp", "sqrt", "pi", "(", ")"]
        for i, func in enumerate(funcs):
            btn = ttk.Button(func_frame, text=func, width=6, command=lambda f=func: self.add_to_sci_display(f))
            btn.grid(row=i//6, column=i%6, padx=2, pady=2, sticky="ew")
        
        # 设置功能键列权重
        for i in range(6):
            func_frame.columnconfigure(i, weight=1)
        
        # 创建数字和运算符区域
        num_frame = ttk.Frame(self.sci_frame)
        num_frame.pack(fill=tk.BOTH, expand=True)
        
        buttons = [
            ['7', '8', '9', '/', '**'],
            ['4', '5', '6', '*', 'C'],
            ['1', '2', '3', '-', '='],
            ['0', '.', 'x', '+', 'del']
        ]
        
        for row_idx, row in enumerate(buttons):
            for col_idx, text in enumerate(row):
                if text == 'C':
                    btn = ttk.Button(num_frame, text=text, width=6, command=self.clear_sci_display)
                elif text == '=':
                    btn = ttk.Button(num_frame, text=text, width=6, command=self.calculate_scientific)
                elif text == 'del':
                    btn = ttk.Button(num_frame, text=text, width=6, command=self.delete_sci_char)
                else:
                    btn = ttk.Button(num_frame, text=text, width=6, command=lambda t=text: self.add_to_sci_display(t))
                btn.grid(row=row_idx, column=col_idx, padx=2, pady=2, sticky="nsew")
        
        # 设置数字键区域的行列权重
        for i in range(4):
            num_frame.rowconfigure(i, weight=1)
        for i in range(5):
            num_frame.columnconfigure(i, weight=1)
    
    def create_graph_plotter(self):
        """创建函数图像绘制模块"""
        self.graph_frame = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.graph_frame, text="函数图像绘制")
        
        # 创建输入区域
        input_frame = ttk.LabelFrame(self.graph_frame, text="函数输入", padding="10")
        input_frame.pack(fill=tk.X, pady=(0, 10))
        
        # 函数类型选择
        ttk.Label(input_frame, text="函数类型:").grid(row=0, column=0, padx=(0, 10), pady=5, sticky="w")
        self.func_type = tk.StringVar(value="cartesian")
        func_types = [("直角坐标", "cartesian"), ("极坐标", "polar"), ("参数方程", "parametric"), ("隐函数", "implicit")]
        for i, (text, value) in enumerate(func_types):
            ttk.Radiobutton(input_frame, text=text, variable=self.func_type, value=value).grid(row=0, column=i+1, padx=5, pady=5, sticky="w")
        
        # 函数表达式输入
        self.func_label1 = ttk.Label(input_frame, text="函数表达式:")
        self.func_label1.grid(row=1, column=0, padx=(0, 10), pady=5, sticky="w")
        self.func_expr = tk.StringVar()
        func_entry = ttk.Entry(input_frame, textvariable=self.func_expr, width=40, font=("Courier New", 10))
        func_entry.grid(row=1, column=1, columnspan=4, padx=5, pady=5, sticky="ew")
        
        # 参数方程的第二个表达式（仅参数方程类型）
        self.func_label2 = ttk.Label(input_frame, text="参数方程y(t):")
        self.func_label2.grid(row=2, column=0, padx=(0, 10), pady=5, sticky="w")
        self.func_expr2 = tk.StringVar()
        self.func_entry2 = ttk.Entry(input_frame, textvariable=self.func_expr2, width=40, font=("Courier New", 10))
        self.func_entry2.grid(row=2, column=1, columnspan=4, padx=5, pady=5, sticky="ew")
        
        # 绑定函数类型变化事件
        self.func_type.trace_add("write", lambda *args: self.update_function_labels())
        
        # 绘图范围输入
        ttk.Label(input_frame, text="x范围:").grid(row=3, column=0, padx=(0, 10), pady=5, sticky="w")
        self.x_min = tk.StringVar(value="-10")
        x_min_entry = ttk.Entry(input_frame, textvariable=self.x_min, width=10)
        x_min_entry.grid(row=3, column=1, padx=5, pady=5, sticky="w")
        
        self.x_max = tk.StringVar(value="10")
        x_max_entry = ttk.Entry(input_frame, textvariable=self.x_max, width=10)
        x_max_entry.grid(row=3, column=2, padx=5, pady=5, sticky="w")
        
        ttk.Label(input_frame, text="y范围:").grid(row=3, column=3, padx=(0, 10), pady=5, sticky="w")
        self.y_min = tk.StringVar(value="-10")
        y_min_entry = ttk.Entry(input_frame, textvariable=self.y_min, width=10)
        y_min_entry.grid(row=3, column=4, padx=5, pady=5, sticky="w")
        
        self.y_max = tk.StringVar(value="10")
        y_max_entry = ttk.Entry(input_frame, textvariable=self.y_max, width=10)
        y_max_entry.grid(row=3, column=5, padx=5, pady=5, sticky="w")
        
        # 设置列权重
        input_frame.columnconfigure(1, weight=1)
        input_frame.columnconfigure(2, weight=1)
        input_frame.columnconfigure(4, weight=1)
        input_frame.columnconfigure(5, weight=1)
        
        # 创建按钮区域
        button_frame = ttk.Frame(self.graph_frame)
        button_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(button_frame, text="绘制函数", command=self.plot_function).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="清除图像", command=self.clear_plot).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="添加函数", command=self.add_function).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="删除选中函数", command=self.delete_selected_function).pack(side=tk.LEFT, padx=(0, 10))
        
        # 创建函数列表表格
        table_frame = ttk.LabelFrame(self.graph_frame, text="已添加函数", padding="10")
        table_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # 创建Treeview表格
        self.function_tree = ttk.Treeview(table_frame, columns=("类型", "表达式", "参数2", "x范围", "y范围"), show="headings")
        self.function_tree.heading("类型", text="函数类型")
        self.function_tree.heading("表达式", text="表达式")
        self.function_tree.heading("参数2", text="参数2")
        self.function_tree.heading("x范围", text="x范围")
        self.function_tree.heading("y范围", text="y范围")
        
        # 设置列宽
        self.function_tree.column("类型", width=80)
        self.function_tree.column("表达式", width=200)
        self.function_tree.column("参数2", width=150)
        self.function_tree.column("x范围", width=80)
        self.function_tree.column("y范围", width=80)
        
        # 添加滚动条
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.function_tree.yview)
        self.function_tree.configure(yscrollcommand=scrollbar.set)
        self.function_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 创建绘图区域
        self.fig = Figure(figsize=(6, 4), dpi=100)
        self.ax = self.fig.add_subplot(111)
        self.ax.grid(True)
        self.ax.set_xlabel('x')
        self.ax.set_ylabel('y')
        self.ax.set_title('函数图像')
        
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.graph_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # 存储多个函数
        self.functions = []
        
        # 初始化时更新标签，确保正确显示输入框
        self.update_function_labels()
    
    def update_help_text(self):
        """根据当前标签页更新说明文本"""
        current_tab = self.notebook.tab(self.notebook.select(), "text")
        
        if current_tab == "科学计算器":
            self.help_text.set("科学计算器：支持基本运算和科学函数计算。使用方法：点击数字和运算符按钮输入表达式，按=计算结果。支持的函数：sin, cos, tan, asin, acos, atan, ln, log, exp, sqrt, pi等。")
        elif current_tab == "函数图像绘制":
            self.help_text.set("函数图像绘制：支持绘制直角坐标、极坐标、参数方程和隐函数图像。使用方法：选择函数类型，输入表达式，设置坐标范围，点击'绘制函数'。也可以点击'添加函数'保存多个函数，然后一起绘制。")
        elif current_tab == "符号求导":
            self.help_text.set("符号求导：支持对数学表达式进行符号求导。使用方法：在表达式输入框中输入函数，选择求导变量，点击'计算导数'。可以展开'表达式预览'查看输入的公式，展开'常用示例'查看常用的求导例子。")
    
    def update_function_labels(self):
        """根据函数类型动态更新标签"""
        func_type = self.func_type.get()
        
        if func_type == "cartesian":
            self.func_label1.config(text="函数表达式:")
            self.func_label2.config(text="参数方程y(t):")
            self.func_label2.grid_remove()  # 隐藏第二个标签
            self.func_entry2.grid_remove()  # 隐藏第二个输入框
        elif func_type == "polar":
            self.func_label1.config(text="极坐标r(theta):")
            self.func_label2.config(text="参数方程y(t):")
            self.func_label2.grid_remove()  # 隐藏第二个标签
            self.func_entry2.grid_remove()  # 隐藏第二个输入框
        elif func_type == "parametric":
            self.func_label1.config(text="参数方程x(t):")
            self.func_label2.config(text="参数方程y(t):")
            self.func_label2.grid(row=2, column=0, padx=(0, 10), pady=5, sticky="w")  # 显示第二个标签
            self.func_entry2.grid(row=2, column=1, columnspan=4, padx=5, pady=5, sticky="ew")  # 显示第二个输入框
        elif func_type == "implicit":
            self.func_label1.config(text="隐函数f(x,y):")
            self.func_label2.config(text="参数方程y(t):")
            self.func_label2.grid_remove()  # 隐藏第二个标签
            self.func_entry2.grid_remove()  # 隐藏第二个输入框
    
    def create_derivative_calculator(self):
        """创建求导计算器模块（整合现有功能）"""
        self.deriv_frame = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.deriv_frame, text="符号求导")
        
        # 创建输入区域
        input_frame = ttk.LabelFrame(self.deriv_frame, text="输入", padding="6")
        input_frame.pack(fill=tk.X, pady=(0, 6))
        
        # 表达式输入
        ttk.Label(input_frame, text="表达式:").grid(row=0, column=0, padx=(0, 8), pady=3, sticky="w")
        self.expression_var = tk.StringVar()
        expr_entry = ttk.Entry(input_frame, textvariable=self.expression_var, width=50, font=("Courier New", 10))
        expr_entry.grid(row=0, column=1, padx=3, pady=3, sticky="ew")
        expr_entry.focus()
        
        # 变量输入
        ttk.Label(input_frame, text="变量:").grid(row=1, column=0, padx=(0, 8), pady=3, sticky="w")
        self.variable_var = tk.StringVar(value="x")
        var_entry = ttk.Entry(input_frame, textvariable=self.variable_var, width=8, font=("Courier New", 10))
        var_entry.grid(row=1, column=1, padx=3, pady=3, sticky="w")
        
        # 设置列权重
        input_frame.columnconfigure(1, weight=1)
        
        # 创建结果显示区域
        result_frame = ttk.LabelFrame(self.deriv_frame, text="导数结果", padding="6")
        result_frame.pack(fill=tk.X, pady=(0, 6))
        result_frame.configure(height=80)
        result_frame.pack_propagate(False)
        
        # 创建matplotlib图形区域
        self.deriv_fig = Figure(figsize=(5, 1.0), dpi=100)
        self.deriv_ax = self.deriv_fig.add_subplot(111)
        self.deriv_ax.axis('off')
        
        self.deriv_canvas = FigureCanvasTkAgg(self.deriv_fig, master=result_frame)
        self.deriv_canvas.draw()
        self.deriv_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # 创建计算器按键面板
        keypad_frame = ttk.LabelFrame(self.deriv_frame, text="计算器按键", padding="6")
        keypad_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 6))
        
        # 创建函数键区域（两行）
        func_frame1 = ttk.Frame(keypad_frame)
        func_frame1.pack(fill=tk.X, pady=(0, 2))
        
        funcs1 = ["sin", "cos", "tan", "ln", "exp", "sqrt"]
        for i, func in enumerate(funcs1):
            btn = ttk.Button(func_frame1, text=func, width=5, command=lambda f=func: self.add_to_expression(f"{f}("))
            btn.grid(row=0, column=i, padx=1, pady=1, sticky="ew")
        
        # 设置第一行函数键列权重
        for i in range(len(funcs1)):
            func_frame1.columnconfigure(i, weight=1)
        
        # 第二行函数键
        func_frame2 = ttk.Frame(keypad_frame)
        func_frame2.pack(fill=tk.X, pady=(0, 3))
        
        funcs2 = ["asin", "acos", "atan", "log", "pi", "cbrt"]
        for i, func in enumerate(funcs2):
            if func == "pi":
                btn = ttk.Button(func_frame2, text=func, width=5, command=lambda: self.add_to_expression("pi"))
            else:
                btn = ttk.Button(func_frame2, text=func, width=5, command=lambda f=func: self.add_to_expression(f"{f}("))
            btn.grid(row=0, column=i, padx=1, pady=1, sticky="ew")
        
        # 设置第二行函数键列权重
        for i in range(len(funcs2)):
            func_frame2.columnconfigure(i, weight=1)
        
        # 创建数字和运算符区域
        num_frame = ttk.Frame(keypad_frame)
        num_frame.pack(fill=tk.BOTH, expand=True)
        
        # 定义按键布局
        buttons = [
            ['7', '8', '9', '/', '('],
            ['4', '5', '6', '*', ')'],
            ['1', '2', '3', '-', '**'],
            ['0', '.', 'x', '+', 'del']
        ]
        
        for row_idx, row in enumerate(buttons):
            for col_idx, text in enumerate(row):
                if text == 'del':
                    btn = ttk.Button(num_frame, text=text, width=4, command=self.delete_char)
                else:
                    btn = ttk.Button(num_frame, text=text, width=4, command=lambda t=text: self.add_to_expression(t))
                btn.grid(row=row_idx, column=col_idx, padx=1, pady=1, sticky="nsew")
        
        # 设置数字键区域的行列权重
        for i in range(4):
            num_frame.rowconfigure(i, weight=1)
        for i in range(5):
            num_frame.columnconfigure(i, weight=1)
        
        # 创建按钮区域
        button_frame = ttk.Frame(self.deriv_frame)
        button_frame.pack(fill=tk.X, pady=(0, 6))
        
        ttk.Button(button_frame, text="计算导数", command=self.calculate_derivative).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(button_frame, text="清空", command=self.clear_derivative).pack(side=tk.LEFT, padx=(0, 8))
        
        # 创建可折叠的表达式预览区域
        self.preview_expanded = tk.BooleanVar(value=False)
        preview_header = ttk.Frame(self.deriv_frame)
        preview_header.pack(fill=tk.X, pady=(0, 4))
        
        self.preview_toggle = ttk.Button(preview_header, text="▶ 表达式预览", command=self.toggle_preview)
        self.preview_toggle.pack(side=tk.LEFT)
        
        # 预览内容区域
        self.preview_frame = ttk.LabelFrame(self.deriv_frame, text="表达式预览", padding="6")
        self.preview_frame.configure(height=60)
        self.preview_frame.pack_propagate(False)
        
        # 创建预览图形区域
        self.preview_fig = Figure(figsize=(5, 0.8), dpi=100)
        self.preview_ax = self.preview_fig.add_subplot(111)
        self.preview_ax.axis('off')
        
        self.preview_canvas = FigureCanvasTkAgg(self.preview_fig, master=self.preview_frame)
        self.preview_canvas.draw()
        self.preview_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # 添加实时预览绑定
        self.expression_var.trace_add("write", self.update_preview)
    
    # 科学计算器功能
    def add_to_sci_display(self, text):
        current = self.display_var.get()
        if current == "0":
            self.display_var.set(text)
        else:
            self.display_var.set(current + text)
    
    def clear_sci_display(self):
        self.display_var.set("0")
    
    def delete_sci_char(self):
        current = self.display_var.get()
        if current != "0" and len(current) > 1:
            self.display_var.set(current[:-1])
        else:
            self.display_var.set("0")
    
    def calculate_scientific(self):
        try:
            expression = self.display_var.get()
            # 将x替换为*
            expression = expression.replace('x', '*')
            
            # 创建命名空间，将函数映射到numpy函数
            namespace = {
                'sin': np.sin,
                'cos': np.cos,
                'tan': np.tan,
                'asin': np.arcsin,
                'acos': np.arccos,
                'atan': np.arctan,
                'ln': np.log,
                'log': np.log10,
                'exp': np.exp,
                'sqrt': np.sqrt,
                'cbrt': np.cbrt,
                'pi': np.pi,
                'abs': np.abs,
                'sign': np.sign,
                'floor': np.floor,
                'ceil': np.ceil
            }
            
            result = eval(expression, namespace)
            self.display_var.set(str(result))
        except Exception as e:
            messagebox.showerror("错误", f"计算错误: {str(e)}")
    
    # 函数图像绘制功能
    def add_function(self):
        try:
            func_type = self.func_type.get()
            expr = self.func_expr.get()
            expr2 = self.func_expr2.get() if func_type == "parametric" else ""
            x_min = float(self.x_min.get())
            x_max = float(self.x_max.get())
            y_min = float(self.y_min.get())
            y_max = float(self.y_max.get())
            
            # 添加函数到列表
            self.functions.append((func_type, expr, expr2, x_min, x_max, y_min, y_max))
            
            # 更新表格显示
            func_type_name = {
                "cartesian": "直角坐标",
                "polar": "极坐标",
                "parametric": "参数方程",
                "implicit": "隐函数"
            }[func_type]
            
            x_range = f"{x_min} ~ {x_max}"
            y_range = f"{y_min} ~ {y_max}"
            
            self.function_tree.insert("", tk.END, values=(func_type_name, expr, expr2, x_range, y_range))
            messagebox.showinfo("提示", "函数已添加到列表！")
        except Exception as e:
            messagebox.showerror("错误", f"添加函数错误: {str(e)}")
    
    def plot_function(self):
        try:
            # 创建命名空间，将函数映射到numpy函数
            namespace = {
                'sin': np.sin,
                'cos': np.cos,
                'tan': np.tan,
                'asin': np.arcsin,
                'acos': np.arccos,
                'atan': np.arctan,
                'ln': np.log,
                'log': np.log10,
                'exp': np.exp,
                'sqrt': np.sqrt,
                'cbrt': np.cbrt,
                'pi': np.pi,
                'abs': np.abs,
                'sign': np.sign,
                'floor': np.floor,
                'ceil': np.ceil
            }
            
            # 清除现有图像
            self.ax.clear()
            self.ax.grid(True)
            self.ax.set_xlabel('x')
            self.ax.set_ylabel('y')
            self.ax.set_title('函数图像')
            
            # 如果有添加的函数，绘制它们
            if self.functions:
                for idx, (ftype, fexpr, fexpr2, x_min, x_max, y_min, y_max) in enumerate(self.functions):
                    if ftype == "cartesian":
                        # 直角坐标函数 y = f(x)
                        x = np.linspace(x_min, x_max, 1000)
                        namespace['x'] = x
                        y = eval(fexpr, namespace)
                        self.ax.plot(x, y, label=f'函数 {idx+1}: y = {fexpr}')
                    elif ftype == "polar":
                        # 极坐标函数 r = f(theta)
                        theta = np.linspace(0, 2*np.pi, 1000)
                        namespace['theta'] = theta
                        r = eval(fexpr, namespace)
                        x = r * np.cos(theta)
                        y = r * np.sin(theta)
                        self.ax.plot(x, y, label=f'函数 {idx+1}: r = {fexpr}')
                    elif ftype == "parametric":
                        # 参数方程 x = f(t), y = g(t)
                        t = np.linspace(x_min, x_max, 1000)
                        namespace['t'] = t
                        x = eval(fexpr, namespace)
                        y = eval(fexpr2, namespace)
                        self.ax.plot(x, y, label=f'函数 {idx+1}: x={fexpr}, y={fexpr2}')
                    elif ftype == "implicit":
                        # 隐函数 f(x, y) = 0
                        x = np.linspace(x_min, x_max, 200)
                        y = np.linspace(y_min, y_max, 200)
                        X, Y = np.meshgrid(x, y)
                        namespace['x'] = X
                        namespace['y'] = Y
                        Z = eval(fexpr, namespace)
                        self.ax.contour(X, Y, Z, levels=[0], colors=f'C{idx}')
            
            # 同时绘制当前输入的函数
            func_type = self.func_type.get()
            expr = self.func_expr.get()
            expr2 = self.func_expr2.get() if func_type == "parametric" else ""
            x_min = float(self.x_min.get())
            x_max = float(self.x_max.get())
            y_min = float(self.y_min.get())
            y_max = float(self.y_max.get())
            
            if func_type == "cartesian":
                # 直角坐标函数 y = f(x)
                x = np.linspace(x_min, x_max, 1000)
                namespace['x'] = x
                y = eval(expr, namespace)
                self.ax.plot(x, y, label=f'y = {expr}')
            elif func_type == "polar":
                # 极坐标函数 r = f(theta)
                theta = np.linspace(0, 2*np.pi, 1000)
                namespace['theta'] = theta
                r = eval(expr, namespace)
                x = r * np.cos(theta)
                y = r * np.sin(theta)
                self.ax.plot(x, y, label=f'r = {expr}')
            elif func_type == "parametric":
                # 参数方程 x = f(t), y = g(t)
                t = np.linspace(x_min, x_max, 1000)
                namespace['t'] = t
                x = eval(expr, namespace)
                y = eval(expr2, namespace)
                self.ax.plot(x, y, label=f'x={expr}, y={expr2}')
            elif func_type == "implicit":
                # 隐函数 f(x, y) = 0
                x = np.linspace(x_min, x_max, 200)
                y = np.linspace(y_min, y_max, 200)
                X, Y = np.meshgrid(x, y)
                namespace['x'] = X
                namespace['y'] = Y
                Z = eval(expr, namespace)
                self.ax.contour(X, Y, Z, levels=[0], colors='red')
            
            # 设置坐标范围
            self.ax.set_xlim(x_min, x_max)
            self.ax.set_ylim(y_min, y_max)
            
            self.ax.legend()
            self.canvas.draw()
        except Exception as e:
            messagebox.showerror("错误", f"绘制错误: {str(e)}")
    
    def clear_plot(self):
        self.ax.clear()
        self.ax.grid(True)
        self.ax.set_xlabel('x')
        self.ax.set_ylabel('y')
        self.ax.set_title('函数图像')
        self.canvas.draw()
        self.functions = []  # 清空函数列表
        
        # 清空表格
        for item in self.function_tree.get_children():
            self.function_tree.delete(item)
    
    def delete_selected_function(self):
        selected_item = self.function_tree.selection()
        if not selected_item:
            messagebox.showwarning("警告", "请先选择要删除的函数！")
            return
        
        # 删除表格中的选中项
        self.function_tree.delete(selected_item)
        
        # 删除函数列表中的对应项（根据表格索引删除）
        item_index = self.function_tree.index(selected_item[0])
        if 0 <= item_index < len(self.functions):
            del self.functions[item_index]
            messagebox.showinfo("提示", "函数已删除！")
    
    # 求导计算器功能（整合自之前的代码）
    def add_to_expression(self, text):
        current = self.expression_var.get()
        self.expression_var.set(current + text)
    
    def delete_char(self):
        current = self.expression_var.get()
        if current:
            self.expression_var.set(current[:-1])
    
    def toggle_preview(self):
        self.preview_expanded.set(not self.preview_expanded.get())
        if self.preview_expanded.get():
            self.preview_frame.pack(fill=tk.X, pady=(0, 10))
            self.preview_toggle.config(text="▼ 表达式预览")
            self.update_preview()
        else:
            self.preview_frame.pack_forget()
            self.preview_toggle.config(text="▶ 表达式预览")
    
    def update_preview(self, *args):
        expression_str = self.expression_var.get().strip()
        
        # 清除之前的图形
        self.preview_ax.clear()
        self.preview_ax.axis('off')
        
        if expression_str:
            try:
                # 将表达式转换为sympy对象
                expression = sp.sympify(expression_str)
                # 转换为LaTeX格式
                latex_expr = sp.latex(expression)
                # 显示公式
                self.preview_ax.text(0.5, 0.5, f"${latex_expr}$", fontsize=14, ha='center', va='center')
            except Exception:
                # 如果无法解析，显示原始文本
                self.preview_ax.text(0.5, 0.5, expression_str, fontsize=14, ha='center', va='center', color='gray')
        else:
            # 显示提示信息
            self.preview_ax.text(0.5, 0.5, "输入表达式...", fontsize=12, ha='center', va='center', color='gray')
        
        # 重新绘制图形
        self.preview_canvas.draw()
    
    def calculate_derivative(self):
        expression_str = self.expression_var.get().strip()
        variable = self.variable_var.get().strip()
        
        if not expression_str:
            messagebox.showwarning("警告", "请输入表达式")
            return
        
        if not variable:
            variable = "x"
        
        try:
            var = sp.Symbol(variable)
            expression = sp.sympify(expression_str)
            derivative = sp.diff(expression, var)
            
            # 清除之前的图形
            self.deriv_ax.clear()
            self.deriv_ax.axis('off')
            
            # 使用matplotlib渲染公式
            # 将sympy表达式转换为LaTeX格式
            original_expr_latex = sp.latex(expression)
            derivative_latex = sp.latex(derivative)
            
            # 创建公式字符串
            formula = r"$\frac{d}{d" + variable + r"}\left(" + original_expr_latex + r"\right) = " + derivative_latex + r"$"
            
            # 在图形上显示公式
            self.deriv_ax.text(0.5, 0.5, formula, fontsize=14, ha='center', va='center')
            
            # 重新绘制图形
            self.deriv_canvas.draw()
            
        except Exception as e:
            # 清除之前的图形
            self.deriv_ax.clear()
            self.deriv_ax.axis('off')
            self.deriv_ax.text(0.5, 0.5, f"错误: {str(e)}", fontsize=12, ha='center', va='center', color='red')
            self.deriv_canvas.draw()
    
    def clear_derivative(self):
        self.expression_var.set("")
        self.variable_var.set("x")
        # 清除图形
        self.deriv_ax.clear()
        self.deriv_ax.axis('off')
        self.deriv_canvas.draw()
        # 清除预览
        self.preview_ax.clear()
        self.preview_ax.axis('off')
        self.preview_ax.text(0.5, 0.5, "输入表达式...", fontsize=12, ha='center', va='center', color='gray')
        self.preview_canvas.draw()

if __name__ == "__main__":
    root = tk.Tk()
    app = MultiCalculator(root)
    root.mainloop()
