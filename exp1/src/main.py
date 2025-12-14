from mesh_simplification import MeshSimplifier
from mesh_subdivision import MeshSubdivision
from mesh_smooth import MeshSmoother
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import trimesh
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure


class MeshProcessorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Mesh_Process")
        self.root.geometry("1400x800")
        self.mesh = None
        self.processed_mesh = None
        self.setup_ui()

    def setup_ui(self):
        main_container = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        main_container.pack(fill="both", expand=True)
        # 左侧控制
        left_panel = ttk.Frame(main_container, width=500)
        main_container.add(left_panel, weight=1)
        # 右侧可视化
        right_panel = ttk.Frame(main_container, width=900)
        main_container.add(right_panel, weight=2)
        self.setup_control_panel(left_panel)
        self.setup_visualization_panel(right_panel)
    
    def setup_control_panel(self, parent):
        # 文件操作
        file_frame = ttk.LabelFrame(parent, text="文件操作", padding=10)
        file_frame.pack(fill="x", padx=10, pady=5)
        ttk.Button(file_frame, text="加载网格", command=self.load_mesh).pack(side="left", padx=5)
        ttk.Button(file_frame, text="保存网格", command=self.save_mesh).pack(side="left", padx=5)
        self.file_label = ttk.Label(file_frame, text="未加载文件")
        self.file_label.pack(side="left", padx=10)
        # 网格信息区域
        info_frame = ttk.LabelFrame(parent, text="网格信息", padding=10)
        info_frame.pack(fill="x", padx=10, pady=5)
        
        self.info_text = tk.Text(info_frame, height=6, state="disabled")
        self.info_text.pack(fill="x")
        
        # 创建选项卡
        notebook = ttk.Notebook(parent)
        notebook.pack(fill="both", expand=True, padx=10, pady=5)
        # # 网格修复
        # repair_frame = ttk.Frame(notebook)
        # notebook.add(repair_frame, text="网格修复")
        # self.setup_repair_tab(repair_frame)
        # 网格简化
        simplify_frame = ttk.Frame(notebook)
        notebook.add(simplify_frame, text="网格简化")
        self.setup_simplify_tab(simplify_frame)
        # 网格平滑
        smooth_frame = ttk.Frame(notebook)
        notebook.add(smooth_frame, text="网格平滑")
        self.setup_smooth_tab(smooth_frame)
        # 网格细分
        subdivision_frame = ttk.Frame(notebook)
        notebook.add(subdivision_frame, text="网格细分")
        self.setup_subdivision_tab(subdivision_frame)
        # 日志
        log_frame = ttk.LabelFrame(parent, text="处理日志", padding=10)
        log_frame.pack(fill="both", expand=True, padx=10, pady=5)
        self.log_text = tk.Text(log_frame, height=8, state="disabled")
        self.log_text.pack(fill="both", expand=True)
    
        scrollbar = ttk.Scrollbar(self.log_text)
        scrollbar.pack(side="right", fill="y")
        self.log_text.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.log_text.yview)
    
    def setup_visualization_panel(self, parent):
        # 可视化控制区域
        control_frame = ttk.Frame(parent)
        control_frame.pack(fill="x", padx=10, pady=5)
        ttk.Label(control_frame, text="可视化选项:", font=("Arial", 10, "bold")).pack(side="left", padx=5)
        ttk.Button(control_frame, text="显示原始网格", command=lambda: self.show_mesh("original")).pack(side="left", padx=5)
        ttk.Button(control_frame, text="显示处理后网格", command=lambda: self.show_mesh("processed")).pack(side="left", padx=5)
        ttk.Button(control_frame, text="对比显示", command=self.show_comparison).pack(side="left", padx=5)
        ttk.Button(control_frame, text="清除显示", command=self.clear_visualization).pack(side="left", padx=5)
        # 可视化设置
        self.show_wireframe = tk.BooleanVar(value=False)
        ttk.Checkbutton(control_frame, text="显示线框", variable=self.show_wireframe, command=self.refresh_visualization).pack(side="left", padx=5)
                
        # 创建matplotlib画布
        self.fig = Figure(figsize=(12, 8))
        self.canvas = FigureCanvasTkAgg(self.fig, master=parent)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=5)
        
        # 添加工具栏
        from matplotlib.backends.backend_tkagg import NavigationToolbar2Tk
        toolbar = NavigationToolbar2Tk(self.canvas, parent)
        toolbar.update()
        
        self.current_view = None
        
    def setup_simplify_tab(self, parent):
        ttk.Label(parent, text="简化参数设置：", font=("Arial", 10, "bold")).pack(pady=10)
        
        # 目标顶点数
        target_frame = ttk.Frame(parent)
        target_frame.pack(fill="x", padx=20, pady=5)
        ttk.Label(target_frame, text="目标顶点数：").pack(side="left")
        self.target_vertices = tk.StringVar(value="1000")
        ttk.Entry(target_frame, textvariable=self.target_vertices, width=10).pack(side="left", padx=5)
        ttk.Label(target_frame, text="（留空则默认减少50%）").pack(side="left")
        
        # 方法选择
        method_frame = ttk.Frame(parent)
        method_frame.pack(fill="x", padx=20, pady=5)
        ttk.Label(method_frame, text="实现方法：").pack(side="left")
        self.simplify_method = tk.StringVar(value="myself")
        ttk.Radiobutton(method_frame, text="自实现", variable=self.simplify_method, value="myself").pack(side="left", padx=5)
        ttk.Radiobutton(method_frame, text="使用库", variable=self.simplify_method, value="package").pack(side="left", padx=5)
        
        ttk.Button(parent, text="执行简化（QEM）", command=self.execute_simplify, width=20).pack(pady=20)
    
    def setup_smooth_tab(self, parent):
        ttk.Label(parent, text="平滑参数设置：", font=("Arial", 10, "bold")).pack(pady=10)
        
        # 迭代次数
        iter_frame = ttk.Frame(parent)
        iter_frame.pack(fill="x", padx=20, pady=5)
        ttk.Label(iter_frame, text="迭代次数：").pack(side="left")
        self.smooth_iterations = tk.StringVar(value="10")
        ttk.Entry(iter_frame, textvariable=self.smooth_iterations, width=10).pack(side="left", padx=5)
        
        # Lambda因子
        lambda_frame = ttk.Frame(parent)
        lambda_frame.pack(fill="x", padx=20, pady=5)
        ttk.Label(lambda_frame, text="Lambda因子：").pack(side="left")
        self.lambda_factor = tk.StringVar(value="0.5")
        ttk.Entry(lambda_frame, textvariable=self.lambda_factor, width=10).pack(side="left", padx=5)
        ttk.Label(lambda_frame, text="（范围：0.0-1.0）").pack(side="left")
        
        # 方法选择
        method_frame = ttk.Frame(parent)
        method_frame.pack(fill="x", padx=20, pady=5)
        ttk.Label(method_frame, text="实现方法：").pack(side="left")
        self.smooth_method = tk.StringVar(value="myself")
        ttk.Radiobutton(method_frame, text="自实现", variable=self.smooth_method, value="myself").pack(side="left", padx=5)
        ttk.Radiobutton(method_frame, text="使用库（仅限）", variable=self.smooth_method, value="package").pack(side="left", padx=5)
        
        ttk.Button(parent, text="执行平滑（Laplacian）", command=self.execute_smooth, width=20).pack(pady=20)
    
    def setup_subdivision_tab(self, parent):
        ttk.Label(parent, text="细分参数设置：", font=("Arial", 10, "bold")).pack(pady=10)
        
        # 迭代次数
        iter_frame = ttk.Frame(parent)
        iter_frame.pack(fill="x", padx=20, pady=5)
        ttk.Label(iter_frame, text="细分次数：").pack(side="left")
        self.subdivision_iterations = tk.StringVar(value="1")
        ttk.Entry(iter_frame, textvariable=self.subdivision_iterations, width=10).pack(side="left", padx=5)
        ttk.Label(iter_frame, text="（注意：每次细分会使面数增加4倍）").pack(side="left")
        
        # 方法选择
        method_frame = ttk.Frame(parent)
        method_frame.pack(fill="x", padx=20, pady=5)
        ttk.Label(method_frame, text="实现方法：").pack(side="left")
        self.subdivision_method = tk.StringVar(value="myself")
        ttk.Radiobutton(method_frame, text="自实现", variable=self.subdivision_method, value="myself").pack(side="left", padx=5)
        ttk.Radiobutton(method_frame, text="使用库", variable=self.subdivision_method, value="package").pack(side="left", padx=5)
        ttk.Button(parent, text="执行细分（Loop）", command=self.execute_subdivision, width=20).pack(pady=20)
    
    def plot_mesh_on_axis(self, ax, mesh, title, color='lightblue'):
        """在指定的axis上绘制网格"""
        if mesh is None:
            ax.text(0.5, 0.5, 0.5, "无网格数据", ha='center', va='center')
            return
        
        vertices = mesh.vertices
        faces = mesh.faces
        
        # 绘制网格表面
        if not self.show_wireframe.get():
            ax.plot_trisurf(vertices[:, 0], vertices[:, 1], faces, vertices[:, 2], color=color, alpha=0.8, edgecolor='none')
        
        # 绘制线框
        if self.show_wireframe.get() :
            edge_color = 'black' if self.show_wireframe.get() else 'gray'
            linewidth = 0.5 if self.show_wireframe.get() else 0.2
            
            for face in faces:
                points = vertices[face]
                points = np.vstack([points, points[0]])  # 闭合三角形
                ax.plot3D(points[:, 0], points[:, 1], points[:, 2], 
                         color=edge_color, linewidth=linewidth, alpha=0.3)
        
        ax.set_xlabel('X')
        ax.set_ylabel('Y')
        ax.set_zlabel('Z')
        ax.set_title(title, fontsize=12, fontweight='bold')
        
        # 设置等比例
        max_range = np.array([vertices[:, 0].max() - vertices[:, 0].min(),
                             vertices[:, 1].max() - vertices[:, 1].min(),
                             vertices[:, 2].max() - vertices[:, 2].min()]).max() / 2.0
        mid_x = (vertices[:, 0].max() + vertices[:, 0].min()) * 0.5
        mid_y = (vertices[:, 1].max() + vertices[:, 1].min()) * 0.5
        mid_z = (vertices[:, 2].max() + vertices[:, 2].min()) * 0.5
        ax.set_xlim(mid_x - max_range, mid_x + max_range)
        ax.set_ylim(mid_y - max_range, mid_y + max_range)
        ax.set_zlim(mid_z - max_range, mid_z + max_range)
    
    def show_mesh(self, mesh_type):
        """显示单个网格"""
        self.fig.clear()
        
        if mesh_type == "original":
            if self.mesh is None:
                messagebox.showwarning("警告", "未加载原始网格")
                return
            ax = self.fig.add_subplot(111, projection='3d')
            self.plot_mesh_on_axis(ax, self.mesh, f"原始网格 (顶点: {len(self.mesh.vertices)}, 面: {len(self.mesh.faces)})", 'lightblue')
        elif mesh_type == "processed":
            if self.processed_mesh is None:
                messagebox.showwarning("警告", "未处理网格")
                return
            ax = self.fig.add_subplot(111, projection='3d')
            self.plot_mesh_on_axis(ax, self.processed_mesh,  f"处理后网格 (顶点: {len(self.processed_mesh.vertices)}, 面: {len(self.processed_mesh.faces)})",  'lightcoral')
        
        self.current_view = mesh_type
        self.canvas.draw()
    
    def show_comparison(self):
        """对比显示原始和处理后的网格"""        
        self.fig.clear()
        
        # 左侧显示原始网格
        ax1 = self.fig.add_subplot(121, projection='3d')
        self.plot_mesh_on_axis(ax1, self.mesh, f"原始网格\n顶点: {len(self.mesh.vertices)}, 面: {len(self.mesh.faces)}", 'lightblue')
    
        ax2 = self.fig.add_subplot(122, projection='3d')
        self.plot_mesh_on_axis(ax2, self.processed_mesh, f"处理后网格顶点: {len(self.processed_mesh.vertices)}, 面: {len(self.processed_mesh.faces)}", 'lightcoral')
        
        self.fig.suptitle('网格对比', fontsize=14, fontweight='bold')
        self.current_view = "comparison"
        self.canvas.draw()
    
    def clear_visualization(self):
        """清除可视化"""
        self.fig.clear()
        self.canvas.draw()
        self.current_view = None
    
    def refresh_visualization(self):
        """刷新当前视图"""
        if self.current_view == "original":
            self.show_mesh("original")
        elif self.current_view == "processed":
            self.show_mesh("processed")
        elif self.current_view == "comparison":
            self.show_comparison()
    
    def load_mesh(self):
        filename = filedialog.askopenfilename(
            title="选择网格文件",
            filetypes=[("STL files", "*.stl"), ("OBJ files", "*.obj"), ("PLY files", "*.ply"), ("All files", "*.*")]
        )
        if filename:
            try:
                self.mesh = trimesh.load(filename)
                self.processed_mesh = self.mesh.copy()
                self.file_label.config(text=f"已加载: {filename.split('/')[-1]}")
                self.update_mesh_info()
                self.log(f"成功加载网格: {filename}\n")
                
                # 自动显示原始网格
                self.show_mesh("original")
            except Exception as e:
                messagebox.showerror("错误", f"加载文件失败: {str(e)}")
                self.log(f"加载失败: {str(e)}")
    
    def save_mesh(self):
        if self.processed_mesh is None:
            messagebox.showwarning("警告", "没有可保存的网格")
            return
        
        filename = filedialog.asksaveasfilename(
            title="保存网格文件",
            defaultextension=".stl",
            filetypes=[("STL files", "*.stl"), ("OBJ files", "*.obj"), ("PLY files", "*.ply")]
        )
        if filename:
            try:
                self.processed_mesh.export(filename)
                self.log(f"成功保存网格: {filename}")
                messagebox.showinfo("成功", "网格保存成功！")
            except Exception as e:
                messagebox.showerror("错误", f"保存文件失败: {str(e)}")
    
    def update_mesh_info(self):
        if self.processed_mesh is None:
            return
        info = f"顶点数: {len(self.processed_mesh.vertices)}\n"
        info += f"面数: {len(self.processed_mesh.faces)}"
        info += f"边数: {len(self.processed_mesh.edges)}"
        info += f"是否封闭: {'是' if self.processed_mesh.is_watertight else '否'}"
        
        if self.processed_mesh.is_watertight:
            info += f"体积: {self.processed_mesh.volume:.2f}"
            info += f"表面积: {self.processed_mesh.area:.2f}"
        else:
            info += "体积: N/A (非封闭)"
        
        self.info_text.config(state="normal")
        self.info_text.delete(1.0, tk.END)
        self.info_text.insert(1.0, info)
        self.info_text.config(state="disabled")
    
    def log(self, message):
        self.log_text.config(state="normal")
        self.log_text.insert(tk.END, f"{message}")
        self.log_text.see(tk.END)
        self.log_text.config(state="disabled")
    
    def execute_simplify(self):
        if self.mesh is None:
            messagebox.showwarning("警告", "请先加载网格文件")
            return
        
        try:
            target_str = self.target_vertices.get().strip()
            target = int(target_str) if target_str else None
            method = 'package' if self.simplify_method.get() == 'package' else ''
            
            self.processed_mesh = self.mesh.copy()
            simplifier = MeshSimplifier(self.processed_mesh)
            
            self.log(f"开始简化（方法: {'库实现' if method else '自实现'}）...")
            vertices, faces = simplifier.QEM(target=target, method=method)
            
            self.processed_mesh = trimesh.Trimesh(vertices=vertices, faces=faces)
            self.update_mesh_info()
            self.log("✓ 简化完成！")
            self.log("=" * 50 + "\n")
            
            # 自动显示对比
            self.show_comparison()
            
            messagebox.showinfo("成功", "网格简化完成！")
        except ValueError:
            messagebox.showerror("错误", "目标顶点数必须是整数")
        except Exception as e:
            messagebox.showerror("错误", f"简化失败: {str(e)}")
            self.log(f"✗ 简化失败: {str(e)}")
    
    def execute_smooth(self):
        if self.mesh is None:
            messagebox.showwarning("警告", "请先加载网格文件")
            return
        
        try:
            iterations = int(self.smooth_iterations.get())
            lambda_val = float(self.lambda_factor.get())
            method = 'package' if self.smooth_method.get() == 'package' else ''
            
            if not (0 <= lambda_val <= 1):
                raise ValueError("Lambda因子必须在0-1之间")
            
            self.processed_mesh = self.mesh.copy()
            smoother = MeshSmoother(self.processed_mesh)
            
            self.log(f"开始平滑（迭代: {iterations}, Lambda: {lambda_val}, 方法: {'库实现' if method else '自实现'}）..")
            vertices, faces = smoother.Laplacian(iterations=iterations, lambda_factor=lambda_val, method=method)
            
            self.processed_mesh = trimesh.Trimesh(vertices=vertices, faces=faces)
            self.update_mesh_info()
            self.log("✓ 平滑完成！")
            self.log("=" * 50 + "")
            
            # 自动显示对比
            self.show_comparison()
            
            messagebox.showinfo("成功", "网格平滑完成！")
        except ValueError as e:
            messagebox.showerror("错误", f"参数错误: {str(e)}")
        except Exception as e:
            messagebox.showerror("错误", f"平滑失败: {str(e)}")
            self.log(f"✗ 平滑失败: {str(e)}")
    
    def execute_subdivision(self):
        if self.mesh is None:
            messagebox.showwarning("警告", "请先加载网格文件")
            return
        
        try:
            iterations = int(self.subdivision_iterations.get())
            method = 'package' if self.subdivision_method.get() == 'package' else ''
            
            if iterations < 1:
                raise ValueError("细分次数必须大于0")
            
            # 警告用户关于面数增长
            current_faces = len(self.mesh.faces)
            estimated_faces = current_faces * (4 ** iterations)
            if estimated_faces > 100000:
                result = messagebox.askyesno(
                    "警告",
                    f"细分后预计面数: {estimated_faces}\n这可能需要较长时间，是否继续？")
                if not result:
                    return
            
            self.processed_mesh = self.mesh.copy()
            subdivider = MeshSubdivision(self.processed_mesh)
            
            self.log(f"开始细分（次数: {iterations}, 方法: {'库实现' if method else '自实现'}）...")
            vertices, faces = subdivider.Loop(iterations=iterations, method=method)
            
            self.processed_mesh = trimesh.Trimesh(vertices=vertices, faces=faces)
            self.update_mesh_info()
            self.log("✓ 细分完成！")
            self.log("=" * 50 + "")
            
            # 自动显示对比
            self.show_comparison()
            
            messagebox.showinfo("成功", "网格细分完成！")
        except ValueError as e:
            messagebox.showerror("错误", f"参数错误: {str(e)}")
        except Exception as e:
            messagebox.showerror("错误", f"细分失败: {str(e)}")
            self.log(f"✗ 细分失败: {str(e)}")


def main():
    root = tk.Tk()
    app = MeshProcessorGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
