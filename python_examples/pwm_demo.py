#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PWM原理演示和可视化

本脚本提供PWM (脉冲宽度调制) 的直观演示：
- PWM波形可视化
- 不同占空比的效果对比
- 电机控制应用示例
- 实际计算工具

作者: AI Assistant
日期: 2024年
用途: PWM学习和理解
"""

import numpy as np
import matplotlib.pyplot as plt
import time
import math
import os

# 设置中文字体
try:
    plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
    plt.rcParams['axes.unicode_minus'] = False
except:
    print("警告: 中文字体设置失败，使用默认字体")

class PWMDemo:
    """PWM演示类"""
    
    def __init__(self):
        """初始化PWM演示"""
        print("🔄 PWM (脉冲宽度调制) 演示")
        print("=" * 40)
    
    def generate_pwm_signal(self, frequency, duty_cycle, duration=0.01):
        """
        生成PWM信号
        
        Args:
            frequency: PWM频率 (Hz)
            duty_cycle: 占空比 (0-100)
            duration: 信号持续时间 (秒)
            
        Returns:
            tuple: (时间数组, PWM信号数组, 平均值)
        """
        
        # 时间参数
        sample_rate = frequency * 1000  # 采样率
        t = np.linspace(0, duration, int(sample_rate * duration))
        
        # PWM周期
        period = 1.0 / frequency
        
        # 生成PWM波形
        pwm_signal = np.zeros_like(t)
        duty_fraction = duty_cycle / 100.0
        
        for i, time_point in enumerate(t):
            # 计算在当前周期内的位置
            phase = (time_point % period) / period
            pwm_signal[i] = 1.0 if phase < duty_fraction else 0.0
        
        # 计算平均值 (等于占空比/100)
        average_value = duty_fraction
        
        return t, pwm_signal, average_value
    
    def plot_pwm_waveforms(self):
        """绘制不同占空比的PWM波形对比"""
        print("正在生成PWM波形对比图...")
        
        # PWM参数
        frequency = 1000  # 1kHz
        duty_cycles = [10, 25, 50, 75, 90]
        duration = 0.005  # 5ms显示时间
        
        fig, axes = plt.subplots(len(duty_cycles), 1, figsize=(12, 10))
        fig.suptitle(f'PWM波形对比 (频率: {frequency}Hz)', fontsize=16)
        
        for i, duty in enumerate(duty_cycles):
            t, pwm, avg = self.generate_pwm_signal(frequency, duty, duration)
            
            # 绘制PWM波形
            axes[i].plot(t * 1000, pwm, 'b-', linewidth=2, label=f'PWM信号')
            axes[i].axhline(y=avg, color='r', linestyle='--', alpha=0.7, 
                           label=f'平均值: {avg:.2f}V')
            
            # 填充高电平区域
            axes[i].fill_between(t * 1000, 0, pwm, alpha=0.3, color='blue')
            
            axes[i].set_ylabel('电压 (V)')
            axes[i].set_title(f'占空比: {duty}% (平均电压: {avg*12:.1f}V @ 12V供电)')
            axes[i].grid(True, alpha=0.3)
            axes[i].legend()
            axes[i].set_ylim(-0.1, 1.1)
            
            if i == len(duty_cycles) - 1:
                axes[i].set_xlabel('时间 (ms)')
        
        plt.tight_layout()
        
        # 确保输出目录存在
        os.makedirs('outputs', exist_ok=True)
        plt.savefig('outputs/pwm_waveforms_comparison.png', dpi=300, bbox_inches='tight')
        plt.show()
        print("PWM波形对比图已保存: outputs/pwm_waveforms_comparison.png")
    
    def plot_motor_speed_vs_pwm(self):
        """绘制电机转速与PWM关系图"""
        print("正在生成电机转速-PWM关系图...")
        
        # PWM占空比范围
        duty_cycles = np.linspace(0, 100, 101)
        
        # 理想线性关系
        ideal_speed = duty_cycles * 30  # 假设100%占空比对应3000RPM
        
        # 实际关系 (考虑死区和饱和)
        actual_speed = np.zeros_like(duty_cycles)
        for i, duty in enumerate(duty_cycles):
            if duty < 15:
                # 死区：低于15%无法启动
                actual_speed[i] = 0
            elif duty > 95:
                # 饱和区：高于95%增长趋缓
                actual_speed[i] = 2900 + (duty - 95) * 5
            else:
                # 线性区
                actual_speed[i] = (duty - 15) * (2900 - 0) / (95 - 15)
        
        # 绘制对比图
        plt.figure(figsize=(10, 6))
        
        plt.plot(duty_cycles, ideal_speed, 'b--', linewidth=2, 
                label='理想线性关系', alpha=0.7)
        plt.plot(duty_cycles, actual_speed, 'r-', linewidth=3, 
                label='实际关系 (有死区和饱和)')
        
        # 标注关键点
        plt.axvline(x=15, color='orange', linestyle=':', alpha=0.7, 
                   label='启动死区 (15%)')
        plt.axvline(x=95, color='purple', linestyle=':', alpha=0.7, 
                   label='饱和区开始 (95%)')
        
        plt.xlabel('PWM占空比 (%)')
        plt.ylabel('电机转速 (RPM)')
        plt.title('电机转速与PWM占空比关系')
        plt.grid(True, alpha=0.3)
        plt.legend()
        plt.xlim(0, 100)
        plt.ylim(0, 3200)
        
        # 添加说明文本
        plt.text(40, 2500, '线性控制区\n(15%-95%)', 
                bbox=dict(boxstyle="round,pad=0.3", facecolor="lightgreen"),
                fontsize=10)
        plt.text(5, 500, '死区\n无法启动', 
                bbox=dict(boxstyle="round,pad=0.3", facecolor="lightcoral"),
                fontsize=10)
        
        plt.tight_layout()
        plt.savefig('outputs/motor_speed_pwm_relationship.png', dpi=300, bbox_inches='tight')
        plt.show()
        print("转速-PWM关系图已保存: outputs/motor_speed_pwm_relationship.png")
    
    def plot_servo_pwm_control(self):
        """绘制舵机PWM控制示意图"""
        print("正在生成舵机PWM控制图...")
        
        # 舵机PWM参数
        frequency = 50  # 50Hz
        period_ms = 20  # 20ms周期
        
        # 不同角度对应的脉宽
        angles = [0, 45, 90, 135, 180]
        pulse_widths = [1.0, 1.25, 1.5, 1.75, 2.0]  # ms
        
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8))
        
        # 上图：PWM波形
        colors = ['red', 'orange', 'green', 'blue', 'purple']
        
        for i, (angle, pw) in enumerate(zip(angles, pulse_widths)):
            # 生成一个周期的PWM信号
            t = np.linspace(0, period_ms, 1000)
            pwm = np.zeros_like(t)
            pwm[t <= pw] = 1.0
            
            # 偏移显示
            offset = i * 1.2
            ax1.plot(t, pwm + offset, color=colors[i], linewidth=2, 
                    label=f'{angle}° (脉宽: {pw}ms)')
            ax1.fill_between(t, offset, pwm + offset, alpha=0.3, color=colors[i])
            
            # 标注脉宽
            ax1.annotate(f'{pw}ms', xy=(pw/2, offset + 0.5), 
                        xytext=(pw/2, offset + 0.8),
                        arrowprops=dict(arrowstyle='->', color=colors[i]),
                        ha='center', fontsize=9)
        
        ax1.set_xlabel('时间 (ms)')
        ax1.set_ylabel('PWM信号 (偏移显示)')
        ax1.set_title('舵机PWM控制 - 不同角度的脉宽对比')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        ax1.set_xlim(0, period_ms)
        
        # 下图：角度-脉宽关系
        ax2.plot(pulse_widths, angles, 'ro-', linewidth=2, markersize=8)
        ax2.set_xlabel('脉冲宽度 (ms)')
        ax2.set_ylabel('舵机角度 (度)')
        ax2.set_title('舵机角度与脉冲宽度的线性关系')
        ax2.grid(True, alpha=0.3)
        
        # 添加数据点标注
        for pw, angle in zip(pulse_widths, angles):
            ax2.annotate(f'({pw}ms, {angle}°)', 
                        xy=(pw, angle), xytext=(pw+0.05, angle+5),
                        fontsize=9)
        
        plt.tight_layout()
        plt.savefig('outputs/servo_pwm_control.png', dpi=300, bbox_inches='tight')
        plt.show()
        print("舵机PWM控制图已保存: outputs/servo_pwm_control.png")
    
    def calculate_pwm_parameters(self, supply_voltage, target_voltage):
        """
        计算PWM参数
        
        Args:
            supply_voltage: 供电电压 (V)
            target_voltage: 目标平均电压 (V)
            
        Returns:
            dict: PWM参数
        """
        
        if target_voltage > supply_voltage:
            return {"错误": "目标电压不能超过供电电压"}
        
        duty_cycle = (target_voltage / supply_voltage) * 100
        
        # 不同频率下的周期时间
        frequencies = [100, 1000, 10000, 50000]  # Hz
        periods = [1000/f for f in frequencies]  # ms
        
        # 高电平时间
        high_times = [period * duty_cycle / 100 for period in periods]
        
        return {
            "供电电压": f"{supply_voltage}V",
            "目标电压": f"{target_voltage}V",
            "所需占空比": f"{duty_cycle:.1f}%",
            "频率选择": {
                f"{freq}Hz": f"周期{period:.1f}ms, 高电平{high_time:.2f}ms"
                for freq, period, high_time in zip(frequencies, periods, high_times)
            }
        }
    
    def pwm_efficiency_analysis(self):
        """PWM效率分析"""
        print("\n📊 PWM效率分析:")
        
        duty_cycles = np.arange(10, 101, 10)
        theoretical_eff = duty_cycles  # 理论效率等于占空比
        
        # 实际效率模型 (考虑各种损耗)
        switching_loss = 2.0  # 固定开关损耗 2%
        conduction_loss = (100 - duty_cycles) * 0.03  # 导通损耗
        deadtime_loss = np.maximum(0, (20 - duty_cycles) * 0.1)  # 死区损耗
        
        actual_eff = theoretical_eff - switching_loss - conduction_loss - deadtime_loss
        actual_eff = np.maximum(0, actual_eff)  # 确保非负
        
        # 绘制效率对比
        plt.figure(figsize=(10, 6))
        
        plt.plot(duty_cycles, theoretical_eff, 'b--', linewidth=2, 
                label='理论效率', alpha=0.7)
        plt.plot(duty_cycles, actual_eff, 'r-', linewidth=3, 
                label='实际效率 (含损耗)')
        
        # 填充损耗区域
        plt.fill_between(duty_cycles, theoretical_eff, actual_eff, 
                        alpha=0.3, color='red', label='效率损失')
        
        plt.xlabel('PWM占空比 (%)')
        plt.ylabel('效率 (%)')
        plt.title('PWM控制效率分析')
        plt.grid(True, alpha=0.3)
        plt.legend()
        plt.xlim(10, 100)
        plt.ylim(0, 100)
        
        # 添加损耗说明
        plt.text(70, 20, '主要损耗:\n• 开关损耗 (~2%)\n• 导通损耗\n• 死区损耗', 
                bbox=dict(boxstyle="round,pad=0.5", facecolor="lightyellow"),
                fontsize=10)
        
        plt.tight_layout()
        plt.savefig('outputs/pwm_efficiency_analysis.png', dpi=300, bbox_inches='tight')
        plt.show()
        print("PWM效率分析图已保存: outputs/pwm_efficiency_analysis.png")
        
        # 打印效率数据
        print("\n占空比  理论效率  实际效率  效率损失")
        print("-" * 35)
        for duty, theo, actual in zip(duty_cycles, theoretical_eff, actual_eff):
            loss = theo - actual
            print(f"{duty:3d}%    {theo:3.0f}%      {actual:5.1f}%    {loss:4.1f}%")
    
    def interactive_pwm_calculator(self):
        """交互式PWM计算器"""
        print("\n🧮 PWM参数计算器")
        print("-" * 20)
        
        # 示例计算
        examples = [
            {"supply": 12, "target": 6, "desc": "12V供电，目标6V (50%转速)"},
            {"supply": 5, "target": 3.3, "desc": "5V供电，目标3.3V (逻辑电平)"},
            {"supply": 24, "target": 18, "desc": "24V供电，目标18V (75%功率)"},
        ]
        
        for i, example in enumerate(examples, 1):
            print(f"\n示例 {i}: {example['desc']}")
            result = self.calculate_pwm_parameters(example["supply"], example["target"])
            
            print(f"  供电电压: {result['供电电压']}")
            print(f"  目标电压: {result['目标电压']}")
            print(f"  所需占空比: {result['所需占空比']}")
            print("  频率选择:")
            for freq_info in list(result['频率选择'].items())[:2]:  # 只显示前两个
                print(f"    {freq_info[0]}: {freq_info[1]}")
    
    def run_all_demos(self):
        """运行所有PWM演示"""
        print("开始PWM完整演示...")
        
        # 1. PWM波形对比
        self.plot_pwm_waveforms()
        print()
        
        # 2. 电机转速关系
        self.plot_motor_speed_vs_pwm()
        print()
        
        # 3. 舵机控制
        self.plot_servo_pwm_control()
        print()
        
        # 4. 效率分析
        self.pwm_efficiency_analysis()
        print()
        
        # 5. 参数计算
        self.interactive_pwm_calculator()
        
        print("\n🎯 PWM演示完成！")
        print(f"\n📁 所有图片已保存到: outputs/ 目录")
        print("\n💡 关键要点:")
        print("1. PWM通过改变占空比控制平均功率")
        print("2. 占空比 = 高电平时间 / 总周期时间")
        print("3. 平均电压 = 供电电压 × 占空比")
        print("4. 不同应用需要不同的PWM频率")
        print("5. 实际效率会因各种损耗而降低")

def main():
    """主函数 - 运行PWM演示"""
    demo = PWMDemo()
    demo.run_all_demos()

if __name__ == "__main__":
    main()
