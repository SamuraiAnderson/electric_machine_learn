#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
步进电机驱动芯片控制演示

本脚本演示如何通过驱动芯片控制步进电机，相比直接GPIO控制的优势：
- 更少的GPIO占用 (从4个减少到2-3个)
- 更大的驱动电流和电压
- 内置保护功能
- 支持微步细分

支持的驱动芯片接口类型：
- STEP/DIR接口 (最常用)
- SPI配置接口 (高级功能)
- UART通信接口 (多设备控制)

作者: AI Assistant  
日期: 2024年
用途: 步进电机驱动芯片学习和实际应用
"""

import time
import math

try:
    import RPi.GPIO as GPIO
    RPI_AVAILABLE = True
except ImportError:
    print("警告: 未检测到树莓派GPIO库，将使用模拟模式")
    RPI_AVAILABLE = False

class StepperDriverController:
    """
    基于驱动芯片的步进电机控制器
    
    符合"代码黄金定位"原则：提供实用模板，让用户"拿去就用"
    """
    
    def __init__(self, step_pin, dir_pin, en_pin=None, 
                 microsteps=16, steps_per_rev=200, simulation_mode=False):
        """
        初始化步进电机驱动控制器
        
        Args:
            step_pin: STEP脉冲控制引脚
            dir_pin: DIR方向控制引脚
            en_pin: EN使能控制引脚 (可选)
            microsteps: 微步细分数 (1, 2, 4, 8, 16, 32...)
            steps_per_rev: 电机每转步数 (通常200)
            simulation_mode: 仿真模式开关
        """
        self.step_pin = step_pin
        self.dir_pin = dir_pin
        self.en_pin = en_pin
        self.microsteps = microsteps
        self.steps_per_rev = steps_per_rev
        self.simulation_mode = simulation_mode or (not RPI_AVAILABLE)
        
        # 计算实际分辨率
        self.total_steps_per_rev = steps_per_rev * microsteps
        self.degrees_per_step = 360.0 / self.total_steps_per_rev
        
        # 位置追踪
        self.current_position = 0  # 以微步为单位
        self.current_angle = 0.0   # 当前角度
        
        self._setup_pins()
        print(f"步进电机驱动器初始化完成:")
        print(f"  微步细分: 1/{microsteps}")
        print(f"  每转总步数: {self.total_steps_per_rev}")
        print(f"  角度分辨率: {self.degrees_per_step:.4f}°/步")
    
    def _setup_pins(self):
        """初始化GPIO引脚"""
        if not self.simulation_mode:
            GPIO.setmode(GPIO.BCM)
            GPIO.setwarnings(False)
            GPIO.setup(self.step_pin, GPIO.OUT)
            GPIO.setup(self.dir_pin, GPIO.OUT)
            if self.en_pin:
                GPIO.setup(self.en_pin, GPIO.OUT)
                GPIO.output(self.en_pin, 0)  # 低电平使能
            print(f"GPIO初始化: STEP={self.step_pin}, DIR={self.dir_pin}")
        else:
            print(f"模拟设置: STEP={self.step_pin}, DIR={self.dir_pin}, EN={self.en_pin}")
    
    def enable(self, enabled=True):
        """
        使能/禁用电机
        
        Args:
            enabled: True=使能电机, False=禁用电机
        """
        if self.en_pin:
            if not self.simulation_mode:
                GPIO.output(self.en_pin, 0 if enabled else 1)  # 通常低电平使能
            else:
                print(f"模拟控制: 电机{'使能' if enabled else '禁用'}")
        else:
            print("提示: 未配置使能引脚，电机始终使能")
    
    def set_direction(self, clockwise=True):
        """
        设置旋转方向
        
        Args:
            clockwise: True=顺时针, False=逆时针
        """
        if not self.simulation_mode:
            GPIO.output(self.dir_pin, 1 if clockwise else 0)
        else:
            print(f"模拟控制: 方向={'顺时针' if clockwise else '逆时针'}")
    
    def step_once(self, delay=0.001):
        """
        执行单步
        
        Args:
            delay: 步间延时 (秒)
        """
        if not self.simulation_mode:
            GPIO.output(self.step_pin, 1)
            time.sleep(delay / 2)
            GPIO.output(self.step_pin, 0)
            time.sleep(delay / 2)
        else:
            time.sleep(delay)
        
        self.current_position += 1
        self.current_angle = (self.current_position * self.degrees_per_step) % 360
    
    def move_steps(self, steps, speed_hz=1000, clockwise=True):
        """
        移动指定步数
        
        Args:
            steps: 移动步数 (正数)
            speed_hz: 步进频率 (Hz)
            clockwise: 旋转方向
        """
        if steps <= 0:
            print("警告: 步数必须为正数")
            return
        
        self.set_direction(clockwise)
        delay = 1.0 / speed_hz
        direction_multiplier = 1 if clockwise else -1
        
        print(f"开始移动: {steps}步, {speed_hz}Hz, {'顺时针' if clockwise else '逆时针'}")
        
        for i in range(steps):
            self.step_once(delay)
            
            # 更新位置追踪
            self.current_position += direction_multiplier
            
            # 每100步显示一次进度 (仅在仿真模式)
            if self.simulation_mode and (i + 1) % 100 == 0:
                progress = (i + 1) / steps * 100
                print(f"  进度: {progress:.1f}% ({i+1}/{steps})")
        
        angle_moved = steps * self.degrees_per_step * direction_multiplier
        print(f"移动完成: 转过角度 {angle_moved:.2f}°")
    
    def move_angle(self, angle_deg, speed_hz=1000):
        """
        移动指定角度
        
        Args:
            angle_deg: 目标角度 (度，正数=顺时针，负数=逆时针)
            speed_hz: 移动速度 (Hz)
        """
        steps_needed = int(abs(angle_deg) / self.degrees_per_step)
        clockwise = angle_deg > 0
        
        print(f"目标角度: {angle_deg:.2f}°, 需要步数: {steps_needed}")
        self.move_steps(steps_needed, speed_hz, clockwise)
    
    def move_revolutions(self, revolutions, speed_rpm=60):
        """
        移动指定圈数
        
        Args:
            revolutions: 圈数 (正数=顺时针，负数=逆时针)
            speed_rpm: 转速 (RPM)
        """
        total_steps = int(abs(revolutions) * self.total_steps_per_rev)
        clockwise = revolutions > 0
        
        # 计算步进频率: RPM → Hz
        speed_hz = (speed_rpm * self.total_steps_per_rev) / 60
        
        print(f"目标圈数: {revolutions:.2f}转, 转速: {speed_rpm}RPM")
        self.move_steps(total_steps, int(speed_hz), clockwise)
    
    def move_distance_linear(self, distance_mm, steps_per_mm=80, speed_mm_min=100):
        """
        直线移动指定距离 (用于线性执行器/丝杆传动)
        
        Args:
            distance_mm: 移动距离 (mm，正数=前进，负数=后退)
            steps_per_mm: 每毫米步数 (取决于丝杆螺距和微步设置)
            speed_mm_min: 移动速度 (mm/min)
        """
        total_steps = int(abs(distance_mm) * steps_per_mm)
        clockwise = distance_mm > 0
        
        # 计算步进频率: mm/min → Hz
        speed_hz = (speed_mm_min * steps_per_mm) / 60
        
        print(f"直线移动: {distance_mm:.2f}mm, 速度: {speed_mm_min}mm/min")
        print(f"步数: {total_steps}, 频率: {speed_hz:.1f}Hz")
        self.move_steps(total_steps, int(speed_hz), clockwise)
    
    def get_position_info(self):
        """
        获取当前位置信息
        
        Returns:
            dict: 位置信息字典
        """
        return {
            "总步数": self.current_position,
            "圈数": self.current_position / self.total_steps_per_rev,
            "角度": self.current_angle,
            "每转步数": self.total_steps_per_rev,
            "微步细分": self.microsteps
        }
    
    def cleanup(self):
        """清理GPIO资源"""
        if not self.simulation_mode and RPI_AVAILABLE:
            GPIO.cleanup()
            print("GPIO资源已清理")

class StepperDriverDemos:
    """步进电机驱动芯片应用演示"""
    
    @staticmethod
    def demo_3d_printer_axis():
        """3D打印机轴控制演示"""
        print("\n🖨️ 3D打印机XYZ轴控制演示")
        print("=" * 40)
        
        # 创建三个轴的驱动器 (不同微步设置)
        x_axis = StepperDriverController(
            step_pin=18, dir_pin=19, en_pin=20, 
            microsteps=16, simulation_mode=True
        )
        y_axis = StepperDriverController(
            step_pin=21, dir_pin=22, en_pin=23,
            microsteps=16, simulation_mode=True  
        )
        z_axis = StepperDriverController(
            step_pin=24, dir_pin=25, en_pin=26,
            microsteps=32, simulation_mode=True  # Z轴更高精度
        )
        
        # 使能所有轴
        print("\n1. 初始化和使能各轴:")
        for name, axis in [("X轴", x_axis), ("Y轴", y_axis), ("Z轴", z_axis)]:
            axis.enable(True)
            print(f"   {name}: 已使能")
        
        # 归零操作
        print("\n2. 执行归零操作:")
        moves = [
            ("X轴回零", lambda: x_axis.move_distance_linear(-50, speed_mm_min=2000)),
            ("Y轴回零", lambda: y_axis.move_distance_linear(-50, speed_mm_min=2000)), 
            ("Z轴上升", lambda: z_axis.move_distance_linear(5, steps_per_mm=1600, speed_mm_min=300))
        ]
        
        for desc, move_func in moves:
            print(f"   {desc}...")
            move_func()
        
        # 绘制测试图案
        print("\n3. 绘制10x10mm方形测试:")
        square_path = [
            (10, 0, "X+10mm"),
            (0, 10, "Y+10mm"),
            (-10, 0, "X-10mm"),
            (0, -10, "Y-10mm")
        ]
        
        for dx, dy, desc in square_path:
            print(f"   {desc}")
            if dx != 0:
                x_axis.move_distance_linear(dx, speed_mm_min=1500)
            if dy != 0:
                y_axis.move_distance_linear(dy, speed_mm_min=1500)
            time.sleep(0.1)
        
        print("✅ 3D打印机演示完成")
        return [x_axis, y_axis, z_axis]
    
    @staticmethod  
    def demo_cnc_spindle():
        """CNC雕刻机主轴控制演示"""
        print("\n🔧 CNC主轴Z轴精密进给演示")
        print("=" * 40)
        
        # 创建高精度Z轴控制器
        z_spindle = StepperDriverController(
            step_pin=27, dir_pin=28, en_pin=29,
            microsteps=64,  # 超高细分
            simulation_mode=True
        )
        z_spindle.enable(True)
        
        print("高精度主轴配置:")
        print(f"  微步细分: 1/{z_spindle.microsteps}")
        print(f"  理论精度: {1/1600:.6f}mm/步 (1.6mm螺距)")
        
        # 精密加工流程
        print("\n精密加工进给流程:")
        
        operations = [
            {
                "name": "快速接近", 
                "depth": -5.0, 
                "speed": 800,
                "desc": "快速下降到工件附近"
            },
            {
                "name": "轻触定位",
                "depth": -0.5,
                "speed": 100, 
                "desc": "慢速接触工件表面"
            },
            {
                "name": "第一次进给",
                "depth": -0.2,
                "speed": 50,
                "desc": "第一次切削进给"
            },
            {
                "name": "精加工进给", 
                "depth": -0.05,
                "speed": 20,
                "desc": "精密切削"
            },
            {
                "name": "快速退刀",
                "depth": 5.75,
                "speed": 1000,
                "desc": "加工完成，快速退刀"
            }
        ]
        
        for i, op in enumerate(operations, 1):
            print(f"\n{i}. {op['name']}: {op['desc']}")
            print(f"   进给深度: {op['depth']}mm, 速度: {op['speed']}mm/min")
            
            z_spindle.move_distance_linear(
                distance_mm=op['depth'],
                steps_per_mm=1600,  # 高精度: 0.000625mm/步
                speed_mm_min=op['speed']
            )
            
            # 显示当前位置
            pos_info = z_spindle.get_position_info()
            print(f"   当前位置: 步数{pos_info['总步数']}, 角度{pos_info['角度']:.2f}°")
            
            time.sleep(0.3)
        
        print("\n✅ CNC精密加工演示完成")
        return z_spindle
    
    @staticmethod
    def demo_camera_gimbal():
        """相机云台控制演示"""
        print("\n📷 相机云台Pan/Tilt控制演示")
        print("=" * 40)
        
        # 创建Pan(水平)和Tilt(垂直)控制器
        pan_motor = StepperDriverController(
            step_pin=30, dir_pin=31, en_pin=32,
            microsteps=32, simulation_mode=True
        )
        tilt_motor = StepperDriverController(
            step_pin=33, dir_pin=34, en_pin=35, 
            microsteps=32, simulation_mode=True
        )
        
        # 使能电机
        pan_motor.enable(True)
        tilt_motor.enable(True)
        
        print("云台初始化完成，开始跟踪演示:")
        
        # 模拟目标跟踪序列
        tracking_sequence = [
            {"pan": 45, "tilt": 10, "desc": "目标出现在右前方"},
            {"pan": 90, "tilt": 15, "desc": "目标继续向右移动"},
            {"pan": 45, "tilt": 30, "desc": "目标上升"}, 
            {"pan": 0, "tilt": 20, "desc": "目标回到中央"},
            {"pan": -30, "tilt": 5, "desc": "目标移向左侧"},
            {"pan": 0, "tilt": 0, "desc": "回到初始位置"}
        ]
        
        for i, target in enumerate(tracking_sequence, 1):
            print(f"\n{i}. {target['desc']}")
            print(f"   目标方向: Pan={target['pan']}°, Tilt={target['tilt']}°")
            
            # 同时移动两个轴
            pan_motor.move_angle(target['pan'], speed_hz=800)
            tilt_motor.move_angle(target['tilt'], speed_hz=600)
            
            time.sleep(0.5)
        
        print("\n✅ 相机云台演示完成")
        return [pan_motor, tilt_motor]

def demo_driver_interfaces():
    """演示不同驱动芯片接口的特点"""
    print("\n🔌 驱动芯片接口对比演示")
    print("=" * 40)
    
    interfaces = [
        {
            "name": "STEP/DIR接口",
            "chips": ["A4988", "DRV8825", "TMC2208"],
            "pins": 3,
            "features": ["简单易用", "成本低", "兼容性好"],
            "applications": ["3D打印机", "CNC雕刻机", "一般自动化"]
        },
        {
            "name": "SPI接口", 
            "chips": ["TMC2130", "TMC5160"],
            "pins": 6,  # STEP/DIR + SPI(4线)
            "features": ["可编程配置", "实时状态", "高级功能"],
            "applications": ["高端设备", "精密控制", "状态监控"]
        },
        {
            "name": "UART接口",
            "chips": ["TMC2209", "TMC2226"],
            "pins": 3,  # STEP/DIR + UART(1线)
            "features": ["单线配置", "多设备连接", "静音驱动"],
            "applications": ["空间受限", "多轴系统", "静音要求"]
        }
    ]
    
    print("接口类型对比:")
    print("-" * 60)
    for interface in interfaces:
        print(f"\n🔸 {interface['name']}:")
        print(f"   代表芯片: {', '.join(interface['chips'])}")
        print(f"   所需引脚: {interface['pins']}个GPIO")
        print(f"   主要特点: {', '.join(interface['features'])}")
        print(f"   适用场景: {', '.join(interface['applications'])}")

def main():
    """主演示函数"""
    print("🎯 步进电机驱动芯片控制完整演示")
    print("=" * 50)
    
    try:
        # 接口类型介绍
        demo_driver_interfaces()
        
        # 实际应用演示
        demos = StepperDriverDemos()
        
        # 3D打印机演示
        printer_axes = demos.demo_3d_printer_axis()
        
        # CNC雕刻机演示
        cnc_spindle = demos.demo_cnc_spindle()
        
        # 相机云台演示
        gimbal_motors = demos.demo_camera_gimbal()
        
        # 显示总结
        print("\n📊 演示总结:")
        print("=" * 30)
        print("✅ 演示了STEP/DIR接口的基本控制方法")
        print("✅ 展示了3种典型应用场景:")
        print("   • 3D打印机XYZ轴控制")  
        print("   • CNC精密主轴进给")
        print("   • 相机云台Pan/Tilt控制")
        print("✅ 对比了不同驱动芯片接口特点")
        
        print("\n💡 关键优势:")
        print("• GPIO占用减少: 从4个减少到2-3个")
        print("• 驱动能力增强: 支持更大电流和电压")
        print("• 控制精度提升: 微步细分提供更高分辨率")
        print("• 保护功能完善: 过流、过温等保护")
        
    except KeyboardInterrupt:
        print("\n\n演示被用户中断")
    except Exception as e:
        print(f"\n演示过程中出现错误: {e}")
    finally:
        # 清理资源
        if not RPI_AVAILABLE:
            print("\n模拟模式演示完成")
        else:
            print("\n正在清理GPIO资源...")
            GPIO.cleanup()

if __name__ == "__main__":
    main()
