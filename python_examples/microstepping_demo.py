#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
步进电机细分精度演示脚本

展示不同细分精度对步进电机控制的影响：
- 角度分辨率对比
- 运动平滑度可视化  
- 噪音水平分析
- 实际应用案例

作者: 电机学习项目
日期: 2024
"""

import numpy as np
import matplotlib.pyplot as plt
import time
import os

class MicrosteppingDemo:
    """步进电机细分精度演示类"""
    
    def __init__(self, output_dir='outputs'):
        """初始化演示环境"""
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)
        
        # 设置中文字体
        plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
        plt.rcParams['axes.unicode_minus'] = False
        
        # 基本参数
        self.full_step_angle = 1.8  # 度/步
        self.steps_per_revolution = 200  # 步/圈
        
        print("🎯 步进电机细分精度演示系统已初始化")
        print(f"📁 输出目录: {self.output_dir}")
    
    def angle_resolution_comparison(self):
        """角度分辨率对比分析"""
        print("\n📐 角度分辨率对比分析")
        print("=" * 60)
        
        subdivisions = {
            "整步": 1,
            "1/2细分": 2,
            "1/4细分": 4, 
            "1/8细分": 8,
            "1/16细分": 16,
            "1/32细分": 32,
            "1/64细分": 64,
            "1/128细分": 128,
            "1/256细分": 256
        }
        
        results = []
        
        for name, division in subdivisions.items():
            micro_angle = self.full_step_angle / division
            steps_per_rev = self.steps_per_revolution * division
            
            # 计算实用参数
            steps_for_1_degree = int(1.0 / micro_angle)
            steps_for_0_1_degree = int(0.1 / micro_angle) if micro_angle <= 0.1 else 0
            
            results.append({
                'name': name,
                'division': division,
                'micro_angle': micro_angle,
                'steps_per_rev': steps_per_rev,
                'steps_for_1_deg': steps_for_1_degree,
                'steps_for_0_1_deg': steps_for_0_1_degree
            })
            
            print(f"{name:>10}: {micro_angle:>8.6f}°/微步 ({steps_per_rev:>6}步/圈)")
        
        # 可视化对比
        self._plot_resolution_comparison(results)
        
        return results
    
    def _plot_resolution_comparison(self, results):
        """绘制分辨率对比图"""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
        
        names = [r['name'] for r in results]
        micro_angles = [r['micro_angle'] for r in results]
        steps_per_rev = [r['steps_per_rev'] for r in results]
        
        # 角度分辨率对比
        bars1 = ax1.bar(range(len(names)), micro_angles, color='skyblue', alpha=0.8)
        ax1.set_xlabel('细分模式', fontsize=12)
        ax1.set_ylabel('角度分辨率 (°/微步)', fontsize=12)
        ax1.set_title('不同细分精度的角度分辨率', fontsize=14, fontweight='bold')
        ax1.set_xticks(range(len(names)))
        ax1.set_xticklabels(names, rotation=45, ha='right')
        ax1.set_yscale('log')
        ax1.grid(True, alpha=0.3)
        
        # 添加数值标签
        for i, bar in enumerate(bars1):
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height*1.1,
                    f'{height:.4f}°', ha='center', va='bottom', fontsize=8)
        
        # 每圈步数对比
        bars2 = ax2.bar(range(len(names)), steps_per_rev, color='lightcoral', alpha=0.8)
        ax2.set_xlabel('细分模式', fontsize=12)
        ax2.set_ylabel('每圈步数', fontsize=12)
        ax2.set_title('不同细分精度的每圈步数', fontsize=14, fontweight='bold')
        ax2.set_xticks(range(len(names)))
        ax2.set_xticklabels(names, rotation=45, ha='right')
        ax2.set_yscale('log')
        ax2.grid(True, alpha=0.3)
        
        # 添加数值标签
        for i, bar in enumerate(bars2):
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height*1.1,
                    f'{int(height)}', ha='center', va='bottom', fontsize=8)
        
        plt.tight_layout()
        plt.savefig(os.path.join(self.output_dir, 'microstepping_resolution.png'), 
                   dpi=300, bbox_inches='tight')
        plt.show()
        
        print(f"✅ 分辨率对比图已保存: {self.output_dir}/microstepping_resolution.png")
    
    def motion_smoothness_visualization(self):
        """运动平滑度可视化"""
        print("\n🌊 运动平滑度可视化")
        print("=" * 60)
        
        # 时间轴 (秒)
        t = np.linspace(0, 2, 1000)
        target_position = t * 90  # 目标位置: 90°/2s = 45°/s
        
        # 不同细分精度
        subdivisions = {
            "整步 (1/1)": 1,
            "1/16细分": 16, 
            "1/256细分": 256
        }
        
        fig, axes = plt.subplots(3, 1, figsize=(12, 10))
        colors = ['red', 'blue', 'green']
        
        smoothness_data = []
        
        for i, (name, division) in enumerate(subdivisions.items()):
            step_size = self.full_step_angle / division  # 每微步的角度
            
            # 模拟实际步进运动 (阶梯状)
            actual_position = np.floor(target_position / step_size) * step_size
            
            # 计算平滑度指标
            error = np.abs(target_position - actual_position)
            max_error = np.max(error)
            rms_error = np.sqrt(np.mean(error**2))
            
            smoothness_data.append({
                'name': name,
                'max_error': max_error,
                'rms_error': rms_error,
                'step_size': step_size
            })
            
            # 绘图
            axes[i].plot(t, target_position, '--', color=colors[0], linewidth=2, 
                        label='目标位置', alpha=0.8)
            axes[i].plot(t, actual_position, '-', color=colors[1], linewidth=1.5, 
                        label='实际位置')
            
            axes[i].set_title(f'{name} - 运动平滑度 (步长: {step_size:.4f}°)', 
                             fontsize=14, fontweight='bold')
            axes[i].set_ylabel('角度 (°)', fontsize=12)
            axes[i].legend(fontsize=10)
            axes[i].grid(True, alpha=0.3)
            
            # 显示误差信息
            info_text = f'最大误差: {max_error:.4f}°\nRMS误差: {rms_error:.4f}°'
            axes[i].text(0.02, 0.98, info_text, transform=axes[i].transAxes,
                        fontsize=10, verticalalignment='top',
                        bbox=dict(boxstyle="round,pad=0.3", facecolor="yellow", alpha=0.7))
        
        axes[-1].set_xlabel('时间 (秒)', fontsize=12)
        plt.tight_layout()
        plt.savefig(os.path.join(self.output_dir, 'motion_smoothness.png'), 
                   dpi=300, bbox_inches='tight')
        plt.show()
        
        # 打印平滑度统计
        print("\n📊 运动平滑度统计:")
        for data in smoothness_data:
            print(f"{data['name']:>12}: 最大误差 {data['max_error']:.4f}°, "
                  f"RMS误差 {data['rms_error']:.4f}°")
        
        print(f"✅ 运动平滑度图已保存: {self.output_dir}/motion_smoothness.png")
        
        return smoothness_data
    
    def noise_level_analysis(self):
        """噪音水平分析"""
        print("\n🔊 噪音水平分析")
        print("=" * 60)
        
        noise_data = {
            "细分模式": ["整步", "1/2", "1/4", "1/8", "1/16", "1/32", "1/64", "1/128", "1/256"],
            "噪音等级(dB)": [75, 70, 65, 60, 55, 50, 45, 40, 35],
            "主观感受": ["很吵", "吵", "明显", "可闻", "可接受", "安静", "很安静", "极安静", "几乎无声"],
            "适用场景": ["工业", "工业", "一般", "办公", "办公", "家用", "家用", "精密", "科研"]
        }
        
        # 创建噪音对比图
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
        
        modes = noise_data["细分模式"]
        noise_levels = noise_data["噪音等级(dB)"]
        colors = plt.cm.RdYlGn_r(np.linspace(0.2, 0.8, len(modes)))
        
        # 噪音等级柱状图
        bars = ax1.bar(modes, noise_levels, color=colors, alpha=0.8)
        ax1.set_xlabel('细分模式', fontsize=12)
        ax1.set_ylabel('噪音等级 (dB)', fontsize=12)
        ax1.set_title('不同细分精度的噪音水平', fontsize=14, fontweight='bold')
        ax1.grid(True, alpha=0.3)
        
        # 添加数值标签
        for bar, level in zip(bars, noise_levels):
            ax1.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 1,
                    f'{level}dB', ha='center', va='bottom', fontsize=10)
        
        # 噪音水平分区图
        noise_zones = [
            (80, 100, "工业级", "red"),
            (60, 80, "一般环境", "orange"), 
            (40, 60, "办公环境", "yellow"),
            (20, 40, "安静环境", "lightgreen"),
            (0, 20, "超静音", "green")
        ]
        
        for i, (min_db, max_db, label, color) in enumerate(noise_zones):
            ax2.barh(i, max_db - min_db, left=min_db, color=color, alpha=0.6, 
                    label=f'{label} ({min_db}-{max_db}dB)')
        
        # 标记不同细分的位置
        for mode, level in zip(modes[::2], noise_levels[::2]):  # 每隔一个显示，避免拥挤
            ax2.plot(level, 2, 'ko', markersize=8)
            ax2.text(level, 2.3, mode, ha='center', va='bottom', fontsize=9, rotation=45)
        
        ax2.set_xlabel('噪音等级 (dB)', fontsize=12)
        ax2.set_title('噪音水平分区与细分对应关系', fontsize=14, fontweight='bold')
        ax2.set_yticks([])
        ax2.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
        ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(os.path.join(self.output_dir, 'noise_analysis.png'), 
                   dpi=300, bbox_inches='tight')
        plt.show()
        
        # 打印详细分析
        print("📋 详细噪音分析:")
        print("-" * 50)
        for i in range(len(modes)):
            mode = modes[i]
            db = noise_levels[i]
            feeling = noise_data["主观感受"][i]
            scenario = noise_data["适用场景"][i]
            
            print(f"{mode:>6}: {db:>2}dB - {feeling:>6} - 适用于{scenario}环境")
        
        print(f"\n✅ 噪音分析图已保存: {self.output_dir}/noise_analysis.png")
        
        return noise_data
    
    def precision_application_cases(self):
        """精密应用案例分析"""
        print("\n🎯 精密应用案例分析")
        print("=" * 60)
        
        # 定义应用案例
        cases = [
            {
                "name": "3D打印机",
                "required_precision": 0.1,  # 度
                "description": "层分辨率要求",
                "recommended_subdivision": 16,
                "chip": "TMC2208"
            },
            {
                "name": "激光雕刻机", 
                "required_precision": 0.05,
                "description": "雕刻精度要求",
                "recommended_subdivision": 64,
                "chip": "TMC2130"
            },
            {
                "name": "显微镜载物台",
                "required_precision": 0.01,
                "description": "样品定位精度",
                "recommended_subdivision": 256,
                "chip": "MS41919"
            },
            {
                "name": "天文望远镜",
                "required_precision": 0.005,
                "description": "天体跟踪精度", 
                "recommended_subdivision": 256,
                "chip": "MS41919 + 编码器"
            },
            {
                "name": "光束指向",
                "required_precision": 0.001,
                "description": "激光束精密控制",
                "recommended_subdivision": 256,
                "chip": "MS41919 + 闭环控制"
            }
        ]
        
        # 分析每个案例
        analysis_results = []
        
        for case in cases:
            # 计算所需步数
            subdivision = case["recommended_subdivision"]
            step_angle = self.full_step_angle / subdivision
            steps_needed = int(case["required_precision"] / step_angle)
            achievable_precision = steps_needed * step_angle if steps_needed > 0 else step_angle
            precision_error = abs(case["required_precision"] - achievable_precision)
            
            result = {
                **case,
                "step_angle": step_angle,
                "steps_needed": steps_needed, 
                "achievable_precision": achievable_precision,
                "precision_error": precision_error,
                "sufficient": precision_error < case["required_precision"] * 0.1
            }
            
            analysis_results.append(result)
        
        # 打印分析结果
        print("📊 应用案例精度分析:")
        print("-" * 80)
        print(f"{'应用':>12} {'需求精度':>10} {'推荐细分':>8} {'步长':>10} {'可达精度':>10} {'状态':>8}")
        print("-" * 80)
        
        for result in analysis_results:
            status = "✅ 满足" if result["sufficient"] else "❌ 不足"
            print(f"{result['name']:>12} {result['required_precision']:>9.3f}° "
                  f"{result['recommended_subdivision']:>6}/1 {result['step_angle']:>9.4f}° "
                  f"{result['achievable_precision']:>9.4f}° {status:>8}")
        
        # 创建精度需求对比图
        self._plot_precision_requirements(analysis_results)
        
        return analysis_results
    
    def _plot_precision_requirements(self, results):
        """绘制精度需求对比图"""
        fig, ax = plt.subplots(figsize=(12, 8))
        
        names = [r['name'] for r in results]
        required = [r['required_precision'] for r in results]
        achievable = [r['achievable_precision'] for r in results]
        
        x = np.arange(len(names))
        width = 0.35
        
        bars1 = ax.bar(x - width/2, required, width, label='需求精度', 
                      color='lightcoral', alpha=0.8)
        bars2 = ax.bar(x + width/2, achievable, width, label='可达精度',
                      color='lightblue', alpha=0.8)
        
        ax.set_xlabel('应用案例', fontsize=12)
        ax.set_ylabel('精度 (°)', fontsize=12)
        ax.set_title('不同应用的精度需求与可达精度对比', fontsize=14, fontweight='bold')
        ax.set_xticks(x)
        ax.set_xticklabels(names, rotation=45, ha='right')
        ax.legend()
        ax.grid(True, alpha=0.3)
        ax.set_yscale('log')
        
        # 添加数值标签
        for bars in [bars1, bars2]:
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height*1.1,
                       f'{height:.4f}°', ha='center', va='bottom', fontsize=9)
        
        plt.tight_layout()
        plt.savefig(os.path.join(self.output_dir, 'precision_requirements.png'), 
                   dpi=300, bbox_inches='tight')
        plt.show()
        
        print(f"✅ 精度需求对比图已保存: {self.output_dir}/precision_requirements.png")
    
    def ms41919_precision_showcase(self):
        """MS41919精度展示"""
        print("\n🌟 MS41919超精密控制展示")
        print("=" * 60)
        
        # MS41919参数
        subdivision = 256
        step_angle = self.full_step_angle / subdivision  # 0.007°/步
        
        # 精密控制演示场景
        scenarios = [
            {
                "name": "显微镜精密对焦",
                "target_angle": 0.1,
                "description": "生物样品精确定位"
            },
            {
                "name": "激光束微调",
                "target_angle": 0.05, 
                "description": "光束方向精密调节"
            },
            {
                "name": "天体跟踪",
                "target_angle": 0.01,
                "description": "恒星跟踪补偿"
            },
            {
                "name": "原子级操作",
                "target_angle": 0.008,
                "description": "MS41919理论极限"
            }
        ]
        
        print(f"MS41919精度参数:")
        print(f"  细分比例: 1/{subdivision}")
        print(f"  角度分辨率: {step_angle:.6f}°/步")
        print(f"  每圈步数: {200 * subdivision:,}步")
        print(f"  理论精度极限: {step_angle:.6f}°")
        
        print(f"\n🎯 精密控制能力演示:")
        print("-" * 50)
        
        for scenario in scenarios:
            angle = scenario["target_angle"]
            steps = int(angle / step_angle)
            achievable_angle = steps * step_angle
            error = abs(angle - achievable_angle)
            
            if steps >= 1:
                status = "✅ 可精确实现"
                color = "green"
            else:
                status = "⚠️ 接近极限"
                color = "orange"
            
            print(f"{scenario['name']:>12}: 目标{angle:>6.3f}° → {steps:>3}步 → "
                  f"实际{achievable_angle:>6.3f}° (误差{error:.6f}°) {status}")
        
        # 创建MS41919精度可视化
        self._plot_ms41919_precision(scenarios, step_angle)
        
        print(f"\n💡 MS41919适用场景:")
        suitable_apps = [
            "🔬 精密光学仪器",
            "🔭 天文观测设备", 
            "🏥 医疗诊断设备",
            "🔬 科研实验装置",
            "📹 高端摄像设备",
            "🎯 激光加工系统"
        ]
        
        for app in suitable_apps:
            print(f"  {app}")
    
    def _plot_ms41919_precision(self, scenarios, step_angle):
        """绘制MS41919精度展示图"""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
        
        # 左图：精度对比
        names = [s['name'] for s in scenarios]
        targets = [s['target_angle'] for s in scenarios]
        achievables = [int(t/step_angle) * step_angle for t in targets]
        errors = [abs(t-a) for t, a in zip(targets, achievables)]
        
        x = np.arange(len(names))
        width = 0.35
        
        bars1 = ax1.bar(x - width/2, targets, width, label='目标精度', 
                       color='red', alpha=0.7)
        bars2 = ax1.bar(x + width/2, achievables, width, label='可达精度',
                       color='blue', alpha=0.7)
        
        ax1.set_xlabel('控制场景', fontsize=12)
        ax1.set_ylabel('角度 (°)', fontsize=12)
        ax1.set_title('MS41919精密控制能力', fontsize=14, fontweight='bold')
        ax1.set_xticks(x)
        ax1.set_xticklabels(names, rotation=45, ha='right')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        ax1.set_yscale('log')
        
        # 右图：误差分析
        bars3 = ax2.bar(names, errors, color='orange', alpha=0.7)
        ax2.set_xlabel('控制场景', fontsize=12)
        ax2.set_ylabel('精度误差 (°)', fontsize=12)
        ax2.set_title('MS41919精度误差分析', fontsize=14, fontweight='bold')
        ax2.set_xticklabels(names, rotation=45, ha='right')
        ax2.grid(True, alpha=0.3)
        ax2.set_yscale('log')
        
        # 添加基准线
        ax2.axhline(y=step_angle, color='red', linestyle='--', alpha=0.8,
                   label=f'MS41919分辨率极限 ({step_angle:.6f}°)')
        ax2.legend()
        
        plt.tight_layout()
        plt.savefig(os.path.join(self.output_dir, 'ms41919_precision.png'), 
                   dpi=300, bbox_inches='tight')
        plt.show()
        
        print(f"✅ MS41919精度展示图已保存: {self.output_dir}/ms41919_precision.png")
    
    def run_complete_demo(self):
        """运行完整演示"""
        print("🚀 步进电机细分精度完整演示")
        print("=" * 80)
        
        # 1. 角度分辨率对比
        resolution_results = self.angle_resolution_comparison()
        
        # 2. 运动平滑度可视化
        smoothness_results = self.motion_smoothness_visualization()
        
        # 3. 噪音水平分析
        noise_results = self.noise_level_analysis()
        
        # 4. 精密应用案例
        application_results = self.precision_application_cases()
        
        # 5. MS41919精度展示
        self.ms41919_precision_showcase()
        
        print(f"\n🎉 完整演示已完成！")
        print(f"📁 所有图片已保存到: {self.output_dir}/")
        print(f"📋 生成文件:")
        
        output_files = [
            "microstepping_resolution.png",
            "motion_smoothness.png", 
            "noise_analysis.png",
            "precision_requirements.png",
            "ms41919_precision.png"
        ]
        
        for file in output_files:
            print(f"  - {file}")
        
        return {
            'resolution': resolution_results,
            'smoothness': smoothness_results, 
            'noise': noise_results,
            'applications': application_results
        }

def main():
    """主函数"""
    print("🎯 步进电机细分精度演示程序")
    print("=" * 50)
    
    # 创建演示实例
    demo = MicrosteppingDemo()
    
    # 运行演示
    while True:
        print("\n📋 可用演示选项:")
        print("1. 角度分辨率对比")
        print("2. 运动平滑度可视化")
        print("3. 噪音水平分析")
        print("4. 精密应用案例")
        print("5. MS41919精度展示")
        print("6. 运行完整演示")
        print("0. 退出程序")
        
        try:
            choice = input("\n请选择演示选项 (0-6): ").strip()
            
            if choice == '0':
                print("👋 演示程序已退出")
                break
            elif choice == '1':
                demo.angle_resolution_comparison()
            elif choice == '2':
                demo.motion_smoothness_visualization()
            elif choice == '3':
                demo.noise_level_analysis()
            elif choice == '4':
                demo.precision_application_cases()
            elif choice == '5':
                demo.ms41919_precision_showcase()
            elif choice == '6':
                demo.run_complete_demo()
            else:
                print("❌ 无效选择，请输入0-6之间的数字")
                
        except KeyboardInterrupt:
            print("\n\n👋 用户中断，程序退出")
            break
        except Exception as e:
            print(f"❌ 发生错误: {e}")

if __name__ == "__main__":
    main()
