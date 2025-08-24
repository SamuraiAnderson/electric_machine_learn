#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
步进电机物理原理演示脚本

深入展示步进电机的物理结构、工作原理和微步实现：
- 步进电机内部结构可视化
- 电磁场与转子位置关系
- 微步电流控制原理
- 不同细分精度的物理实现

作者: 电机学习项目  
日期: 2024
"""

import numpy as np
import matplotlib.pyplot as plt
import time
import os
from matplotlib.patches import Circle, Wedge, Arrow
from matplotlib.animation import FuncAnimation

class StepperMotorPhysics:
    """步进电机物理原理演示类"""
    
    def __init__(self, output_dir='outputs'):
        """初始化演示环境"""
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)
        
        # 设置中文字体
        plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
        plt.rcParams['axes.unicode_minus'] = False
        
        # 步进电机基本参数
        self.step_angle = 1.8  # 度
        self.steps_per_rev = 200
        self.stator_teeth = 50
        self.rotor_teeth = 50
        
        print("⚙️ 步进电机物理原理演示系统已初始化")
        print(f"📁 输出目录: {self.output_dir}")
    
    def visualize_motor_structure(self):
        """可视化步进电机内部结构"""
        print("\n🔧 步进电机内部结构可视化")
        print("=" * 50)
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8))
        
        # 左图：电机横截面结构
        self._draw_motor_cross_section(ax1)
        
        # 右图：磁极和绕组布局
        self._draw_magnetic_pole_layout(ax2)
        
        plt.tight_layout()
        plt.savefig(os.path.join(self.output_dir, 'motor_structure.png'), 
                   dpi=300, bbox_inches='tight')
        plt.show()
        
        print(f"✅ 电机结构图已保存: {self.output_dir}/motor_structure.png")
    
    def _draw_motor_cross_section(self, ax):
        """绘制电机横截面"""
        # 定子外圈
        stator_outer = Circle((0, 0), 1.0, fill=False, color='black', linewidth=2)
        ax.add_patch(stator_outer)
        
        # 定子内圈 
        stator_inner = Circle((0, 0), 0.6, fill=False, color='black', linewidth=2)
        ax.add_patch(stator_inner)
        
        # 转子
        rotor = Circle((0, 0), 0.4, fill=True, color='lightgray', alpha=0.7)
        ax.add_patch(rotor)
        
        # 定子齿 (简化显示8个主要齿)
        for i in range(8):
            angle = i * 45
            x1 = 0.6 * np.cos(np.radians(angle))
            y1 = 0.6 * np.sin(np.radians(angle))
            x2 = 0.5 * np.cos(np.radians(angle))
            y2 = 0.5 * np.sin(np.radians(angle))
            ax.plot([x1, x2], [y1, y2], 'k-', linewidth=3)
        
        # 绕组标识
        coil_positions = [
            (0.8, 0, 'A+', 'red'),
            (0, 0.8, 'B+', 'blue'),
            (-0.8, 0, 'A-', 'red'),
            (0, -0.8, 'B-', 'blue')
        ]
        
        for x, y, label, color in coil_positions:
            ax.plot(x, y, 'o', color=color, markersize=15)
            ax.text(x*1.15, y*1.15, label, fontsize=12, fontweight='bold',
                   ha='center', va='center', color=color)
        
        # 转子磁极 (N/S)
        ax.text(0, 0.15, 'N', fontsize=16, fontweight='bold', ha='center', va='center')
        ax.text(0, -0.15, 'S', fontsize=16, fontweight='bold', ha='center', va='center')
        
        ax.set_xlim(-1.3, 1.3)
        ax.set_ylim(-1.3, 1.3)
        ax.set_aspect('equal')
        ax.set_title('步进电机横截面结构\n(两相混合式)', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
    
    def _draw_magnetic_pole_layout(self, ax):
        """绘制磁极布局"""
        # 8个磁极位置
        pole_angles = np.linspace(0, 2*np.pi, 9)[:-1]  # 8个磁极
        pole_names = ['A+', 'AB+', 'B+', 'B+A-', 'A-', 'A-B-', 'B-', 'B-A+']
        colors = ['red', 'purple', 'blue', 'purple', 'red', 'purple', 'blue', 'purple']
        
        # 绘制磁极
        for i, (angle, name, color) in enumerate(zip(pole_angles, pole_names, colors)):
            x = 0.8 * np.cos(angle)
            y = 0.8 * np.sin(angle)
            
            # 磁极圆圈
            pole = Circle((x, y), 0.12, fill=True, color=color, alpha=0.6)
            ax.add_patch(pole)
            
            # 磁极标签
            ax.text(x, y, name, fontsize=8, fontweight='bold',
                   ha='center', va='center', color='white')
            
            # 磁极编号
            label_x = 1.0 * np.cos(angle)
            label_y = 1.0 * np.sin(angle)
            ax.text(label_x, label_y, str(i+1), fontsize=10, fontweight='bold',
                   ha='center', va='center')
        
        # 转子位置指示
        rotor_angle = 0  # 当前转子角度
        rotor_x = 0.5 * np.cos(rotor_angle)
        rotor_y = 0.5 * np.sin(rotor_angle)
        ax.arrow(0, 0, rotor_x, rotor_y, head_width=0.08, head_length=0.08,
                fc='green', ec='green', linewidth=3)
        ax.text(rotor_x*1.2, rotor_y*1.2, '转子指向', fontsize=10, color='green')
        
        # 步进序列说明
        step_info = [
            "步进序列 (1/8细分):",
            "1步: A+ 通电 → 转子对齐位置1", 
            "2步: A+B+ 通电 → 转子移至位置2",
            "3步: B+ 通电 → 转子对齐位置3",
            "... 每步转动 1.8°/8 = 0.225°"
        ]
        
        for i, info in enumerate(step_info):
            ax.text(-1.4, 1.2-i*0.15, info, fontsize=9, 
                   fontweight='bold' if i==0 else 'normal')
        
        ax.set_xlim(-1.5, 1.5)
        ax.set_ylim(-1.5, 1.5)
        ax.set_aspect('equal')
        ax.set_title('磁极布局与步进序列\n(8步进模式)', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
    
    def demonstrate_stepping_sequence(self):
        """演示步进序列"""
        print("\n🔄 步进序列演示")
        print("=" * 50)
        
        # 定义8步进序列 (两相步进电机)
        step_sequence = [
            {"A": 1.0, "B": 0.0, "angle": 0.0, "desc": "A+通电"},
            {"A": 0.7, "B": 0.7, "angle": 22.5, "desc": "A+B+通电"}, 
            {"A": 0.0, "B": 1.0, "angle": 45.0, "desc": "B+通电"},
            {"A": -0.7, "B": 0.7, "angle": 67.5, "desc": "A-B+通电"},
            {"A": -1.0, "B": 0.0, "angle": 90.0, "desc": "A-通电"},
            {"A": -0.7, "B": -0.7, "angle": 112.5, "desc": "A-B-通电"},
            {"A": 0.0, "B": -1.0, "angle": 135.0, "desc": "B-通电"},
            {"A": 0.7, "B": -0.7, "angle": 157.5, "desc": "A+B-通电"}
        ]
        
        # 可视化步进序列
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 12))
        
        # 1. 电流序列
        steps = range(len(step_sequence))
        currents_A = [step["A"] for step in step_sequence]
        currents_B = [step["B"] for step in step_sequence]
        
        ax1.plot(steps, currents_A, 'ro-', label='A相电流', linewidth=2, markersize=8)
        ax1.plot(steps, currents_B, 'bo-', label='B相电流', linewidth=2, markersize=8)
        ax1.set_xlabel('步进序号', fontsize=12)
        ax1.set_ylabel('电流 (标准化)', fontsize=12)
        ax1.set_title('八步进序列 - 电流控制', fontsize=14, fontweight='bold')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        ax1.set_xticks(steps)
        
        # 2. 转子角度
        angles = [step["angle"] for step in step_sequence]
        ax2.plot(steps, angles, 'go-', linewidth=2, markersize=8)
        ax2.set_xlabel('步进序号', fontsize=12)
        ax2.set_ylabel('转子角度 (°)', fontsize=12)
        ax2.set_title('转子位置变化', fontsize=14, fontweight='bold')
        ax2.grid(True, alpha=0.3)
        ax2.set_xticks(steps)
        
        # 3. 矢量图
        for i, step in enumerate(step_sequence):
            color = plt.cm.viridis(i / len(step_sequence))
            ax3.arrow(0, 0, step["A"], step["B"], 
                     head_width=0.08, head_length=0.08, 
                     fc=color, ec=color, alpha=0.8, linewidth=2)
            ax3.text(step["A"]*1.2, step["B"]*1.2, str(i), 
                    fontsize=10, ha='center', va='center')
        
        ax3.set_xlim(-1.5, 1.5)
        ax3.set_ylim(-1.5, 1.5)
        ax3.set_xlabel('A相电流', fontsize=12)
        ax3.set_ylabel('B相电流', fontsize=12)
        ax3.set_title('电流矢量图', fontsize=14, fontweight='bold')
        ax3.grid(True, alpha=0.3)
        ax3.set_aspect('equal')
        
        # 4. 步进描述表
        ax4.axis('off')
        table_data = []
        for i, step in enumerate(step_sequence):
            table_data.append([f"步骤{i}", f"{step['A']:+.1f}", f"{step['B']:+.1f}", 
                             f"{step['angle']:.1f}°", step['desc']])
        
        table = ax4.table(cellText=table_data,
                         colLabels=['步骤', 'A相', 'B相', '角度', '说明'],
                         cellLoc='center', loc='center',
                         bbox=[0, 0, 1, 1])
        table.auto_set_font_size(False)
        table.set_fontsize(9)
        table.scale(1, 2)
        ax4.set_title('步进序列详细说明', fontsize=14, fontweight='bold', pad=20)
        
        plt.tight_layout()
        plt.savefig(os.path.join(self.output_dir, 'stepping_sequence.png'), 
                   dpi=300, bbox_inches='tight')
        plt.show()
        
        print(f"✅ 步进序列图已保存: {self.output_dir}/stepping_sequence.png")
        
        return step_sequence
    
    def microstepping_physics_demo(self, subdivision=16):
        """微步物理原理演示"""
        print(f"\n🌊 微步物理原理演示 (1/{subdivision}细分)")
        print("=" * 60)
        
        # 生成微步序列
        microsteps = np.arange(0, subdivision + 1)
        angles = microsteps * (np.pi/2) / subdivision  # 0到90度的电角度
        
        # 计算两相电流
        current_A = np.cos(angles)
        current_B = np.sin(angles)
        
        # 转子位置 (机械角度)
        rotor_positions = microsteps * (1.8 / subdivision)  # 实际步进角
        
        # 可视化微步过程
        fig = plt.figure(figsize=(16, 12))
        
        # 使用GridSpec创建复杂布局
        gs = fig.add_gridspec(3, 3, hspace=0.3, wspace=0.3)
        
        # 1. 电流波形 (占用两列)
        ax1 = fig.add_subplot(gs[0, :2])
        ax1.plot(microsteps, current_A, 'r-o', label='A相电流 (cos)', linewidth=2)
        ax1.plot(microsteps, current_B, 'b-o', label='B相电流 (sin)', linewidth=2)
        ax1.set_xlabel('微步序号', fontsize=12)
        ax1.set_ylabel('电流 (标准化)', fontsize=12)
        ax1.set_title(f'1/{subdivision}微步 - 两相电流波形', fontsize=14, fontweight='bold')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # 2. 转子位置
        ax2 = fig.add_subplot(gs[0, 2])
        ax2.plot(microsteps, rotor_positions, 'g-o', linewidth=2)
        ax2.set_xlabel('微步序号', fontsize=12)
        ax2.set_ylabel('角度 (°)', fontsize=12)
        ax2.set_title('转子位置', fontsize=14, fontweight='bold')
        ax2.grid(True, alpha=0.3)
        
        # 3. 电流圆形图 (磁场矢量)
        ax3 = fig.add_subplot(gs[1, 0])
        circle = Circle((0, 0), 1, fill=False, color='gray', linestyle='--', alpha=0.5)
        ax3.add_patch(circle)
        
        # 显示几个关键微步的磁场方向
        key_steps = [0, subdivision//4, subdivision//2, 3*subdivision//4, subdivision]
        colors = ['red', 'orange', 'green', 'blue', 'purple']
        
        for i, step in enumerate(key_steps):
            if step < len(current_A):
                ax3.arrow(0, 0, current_A[step], current_B[step],
                         head_width=0.05, head_length=0.05,
                         fc=colors[i], ec=colors[i], linewidth=2, alpha=0.8)
                ax3.text(current_A[step]*1.15, current_B[step]*1.15, f'{step}',
                        fontsize=10, ha='center', va='center', color=colors[i])
        
        ax3.set_xlim(-1.2, 1.2)
        ax3.set_ylim(-1.2, 1.2)
        ax3.set_xlabel('A相电流', fontsize=12)
        ax3.set_ylabel('B相电流', fontsize=12)
        ax3.set_title('磁场矢量', fontsize=14, fontweight='bold')
        ax3.grid(True, alpha=0.3)
        ax3.set_aspect('equal')
        
        # 4. 电流vs角度关系
        ax4 = fig.add_subplot(gs[1, 1])
        ax4.plot(rotor_positions, current_A, 'r-', label='A相', linewidth=2)
        ax4.plot(rotor_positions, current_B, 'b-', label='B相', linewidth=2)
        ax4.set_xlabel('转子角度 (°)', fontsize=12)
        ax4.set_ylabel('电流', fontsize=12)
        ax4.set_title('电流-角度关系', fontsize=14, fontweight='bold')
        ax4.legend()
        ax4.grid(True, alpha=0.3)
        
        # 5. 转矩分析
        ax5 = fig.add_subplot(gs[1, 2])
        # 简化转矩模型：T = k * |IA × IB向量|
        torque = np.abs(current_A * np.cos(angles + np.pi/2) + current_B * np.sin(angles + np.pi/2))
        ax5.plot(rotor_positions, torque, 'purple', linewidth=2)
        ax5.set_xlabel('转子角度 (°)', fontsize=12)
        ax5.set_ylabel('转矩 (相对)', fontsize=12)
        ax5.set_title('转矩变化', fontsize=14, fontweight='bold')
        ax5.grid(True, alpha=0.3)
        
        # 6. 微步精度对比表
        ax6 = fig.add_subplot(gs[2, :])
        ax6.axis('off')
        
        # 对比不同细分的精度
        comparison_data = []
        for sub in [1, 4, 16, 64, 256]:
            angle_per_step = 1.8 / sub
            current_bits = 8 if sub <= 4 else (10 if sub <= 16 else (12 if sub <= 64 else 16))
            complexity = "简单" if sub <= 4 else ("中等" if sub <= 16 else ("复杂" if sub <= 64 else "很复杂"))
            
            comparison_data.append([
                f"1/{sub}", f"{angle_per_step:.4f}°", 
                f"{sub*200}步/圈", f"{current_bits}bit", complexity
            ])
        
        table = ax6.table(cellText=comparison_data,
                         colLabels=['细分', '步进角', '每圈步数', '电流精度', '控制复杂度'],
                         cellLoc='center', loc='center',
                         bbox=[0.1, 0.3, 0.8, 0.6])
        table.auto_set_font_size(False)
        table.set_fontsize(10)
        table.scale(1, 1.5)
        
        ax6.text(0.5, 0.1, f'当前演示: 1/{subdivision}细分, 步进角 = {1.8/subdivision:.4f}°',
                ha='center', va='center', transform=ax6.transAxes,
                fontsize=12, fontweight='bold',
                bbox=dict(boxstyle="round,pad=0.3", facecolor="yellow", alpha=0.7))
        
        ax6.set_title('不同细分精度对比', fontsize=14, fontweight='bold', pad=20)
        
        plt.suptitle(f'步进电机微步物理原理 - 1/{subdivision}细分详解', 
                    fontsize=16, fontweight='bold')
        
        plt.savefig(os.path.join(self.output_dir, f'microstepping_physics_{subdivision}.png'), 
                   dpi=300, bbox_inches='tight')
        plt.show()
        
        print(f"✅ 微步物理原理图已保存: {self.output_dir}/microstepping_physics_{subdivision}.png")
        
        # 输出关键数据
        print(f"\n📊 1/{subdivision}细分关键参数:")
        print(f"   步进角: {1.8/subdivision:.4f}°/微步")
        print(f"   每圈步数: {200*subdivision:,}微步")
        print(f"   电流精度要求: {8 + 2*np.log2(subdivision/4) if subdivision >= 4 else 8:.0f}bit")
        print(f"   控制频率: {subdivision}倍基础频率")
        
        return {
            'microsteps': microsteps,
            'current_A': current_A,
            'current_B': current_B,
            'rotor_positions': rotor_positions
        }
    
    def compare_stepping_modes(self):
        """对比不同步进模式"""
        print("\n⚖️ 不同步进模式对比")
        print("=" * 60)
        
        modes = [
            {"name": "全步模式", "subdivision": 1, "color": "red"},
            {"name": "半步模式", "subdivision": 2, "color": "orange"},
            {"name": "1/4微步", "subdivision": 4, "color": "green"},
            {"name": "1/16微步", "subdivision": 16, "color": "blue"},
            {"name": "1/256微步", "subdivision": 256, "color": "purple"}
        ]
        
        fig, axes = plt.subplots(2, 3, figsize=(18, 12))
        axes = axes.flatten()
        
        for i, mode in enumerate(modes):
            if i < len(axes):
                self._plot_stepping_mode(axes[i], mode)
        
        # 最后一个子图用于对比表
        axes[-1].axis('off')
        self._create_comparison_table(axes[-1], modes)
        
        plt.tight_layout()
        plt.savefig(os.path.join(self.output_dir, 'stepping_modes_comparison.png'), 
                   dpi=300, bbox_inches='tight')
        plt.show()
        
        print(f"✅ 步进模式对比图已保存: {self.output_dir}/stepping_modes_comparison.png")
    
    def _plot_stepping_mode(self, ax, mode):
        """绘制单个步进模式"""
        subdivision = mode["subdivision"]
        steps = min(16, subdivision)  # 最多显示16步，避免图太密
        
        angles = np.linspace(0, np.pi/2, steps + 1)
        current_A = np.cos(angles)
        current_B = np.sin(angles)
        positions = np.linspace(0, 1.8, steps + 1)
        
        # 电流波形
        step_indices = range(len(angles))
        ax.plot(step_indices, current_A, 'o-', color='red', alpha=0.7, 
               label='A相', linewidth=2, markersize=6)
        ax.plot(step_indices, current_B, 'o-', color='blue', alpha=0.7,
               label='B相', linewidth=2, markersize=6)
        
        ax.set_xlabel('步骤', fontsize=10)
        ax.set_ylabel('电流', fontsize=10)
        ax.set_title(f'{mode["name"]}\n(1/{subdivision}细分)', 
                    fontsize=12, fontweight='bold', color=mode["color"])
        ax.legend(fontsize=9)
        ax.grid(True, alpha=0.3)
        
        # 显示步进角
        step_angle = 1.8 / subdivision
        ax.text(0.02, 0.98, f'步进角: {step_angle:.4f}°', 
               transform=ax.transAxes, fontsize=9,
               bbox=dict(boxstyle="round,pad=0.2", facecolor="yellow", alpha=0.7),
               verticalalignment='top')
    
    def _create_comparison_table(self, ax, modes):
        """创建对比表"""
        table_data = []
        for mode in modes:
            subdivision = mode["subdivision"]
            step_angle = 1.8 / subdivision
            steps_per_rev = 200 * subdivision
            noise_level = 75 - 10 * np.log2(subdivision) if subdivision > 1 else 75
            
            table_data.append([
                mode["name"],
                f"1/{subdivision}",
                f"{step_angle:.4f}°",
                f"{steps_per_rev:,}",
                f"{noise_level:.0f}dB"
            ])
        
        table = ax.table(cellText=table_data,
                        colLabels=['模式', '细分比', '步进角', '每圈步数', '噪音等级'],
                        cellLoc='center', loc='center',
                        bbox=[0, 0.2, 1, 0.6])
        table.auto_set_font_size(False)
        table.set_fontsize(10)
        table.scale(1, 2)
        
        ax.set_title('步进模式性能对比', fontsize=14, fontweight='bold')
    
    def run_complete_demo(self):
        """运行完整物理原理演示"""
        print("🚀 步进电机物理原理完整演示")
        print("=" * 80)
        
        # 1. 电机结构可视化
        self.visualize_motor_structure()
        
        # 2. 步进序列演示
        step_sequence = self.demonstrate_stepping_sequence()
        
        # 3. 微步物理原理
        microstepping_data = self.microstepping_physics_demo(16)
        
        # 4. 不同模式对比
        self.compare_stepping_modes()
        
        print(f"\n🎉 物理原理演示完成！")
        print(f"📁 所有图片已保存到: {self.output_dir}/")
        
        output_files = [
            "motor_structure.png",
            "stepping_sequence.png",
            "microstepping_physics_16.png", 
            "stepping_modes_comparison.png"
        ]
        
        print(f"📋 生成文件:")
        for file in output_files:
            print(f"  - {file}")
        
        return {
            'step_sequence': step_sequence,
            'microstepping_data': microstepping_data
        }

def main():
    """主函数"""
    print("⚙️ 步进电机物理原理演示程序")
    print("=" * 50)
    
    # 创建演示实例
    demo = StepperMotorPhysics()
    
    # 运行演示
    while True:
        print("\n📋 可用演示选项:")
        print("1. 电机内部结构可视化")
        print("2. 步进序列演示")
        print("3. 微步物理原理演示")
        print("4. 不同步进模式对比")
        print("5. 运行完整演示")
        print("0. 退出程序")
        
        try:
            choice = input("\n请选择演示选项 (0-5): ").strip()
            
            if choice == '0':
                print("👋 演示程序已退出")
                break
            elif choice == '1':
                demo.visualize_motor_structure()
            elif choice == '2':
                demo.demonstrate_stepping_sequence()
            elif choice == '3':
                subdivision = input("请输入细分数 (推荐: 4, 16, 64, 256): ").strip()
                try:
                    sub = int(subdivision)
                    if sub > 0 and sub <= 256:
                        demo.microstepping_physics_demo(sub)
                    else:
                        print("❌ 细分数应在1-256之间")
                except ValueError:
                    print("❌ 请输入有效的数字")
            elif choice == '4':
                demo.compare_stepping_modes()
            elif choice == '5':
                demo.run_complete_demo()
            else:
                print("❌ 无效选择，请输入0-5之间的数字")
                
        except KeyboardInterrupt:
            print("\n\n👋 用户中断，程序退出")
            break
        except Exception as e:
            print(f"❌ 发生错误: {e}")

if __name__ == "__main__":
    main()
