#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
消费电子电机控制代码模板

本模块提供消费电子产品中常见电机的控制代码模板和示例：
- 有刷直流电机控制 (PWM调速)
- 无刷直流电机控制 (PWM+换向)  
- 步进电机控制 (脉冲序列)
- 舵机控制 (PWM脉宽调制)

支持硬件平台：
- 树莓派 (Raspberry Pi)
- Arduino (通过串口通信)
- 通用GPIO控制器

作者: AI Assistant
日期: 2024年
用途: 电机控制学习和项目开发
"""

import time
import math
try:
    import RPi.GPIO as GPIO
    RPI_AVAILABLE = True
except ImportError:
    print("警告: 未检测到树莓派GPIO库，将使用模拟模式")
    RPI_AVAILABLE = False

class MotorController:
    """消费电子电机控制器基类"""
    
    def __init__(self, simulation_mode=False):
        """
        初始化电机控制器
        
        Args:
            simulation_mode (bool): 是否启用仿真模式 (用于无硬件环境)
        """
        self.simulation_mode = simulation_mode or (not RPI_AVAILABLE)
        
        if not self.simulation_mode and RPI_AVAILABLE:
            GPIO.setmode(GPIO.BCM)
            GPIO.setwarnings(False)
            print("树莓派GPIO控制模式已启用")
        else:
            print("仿真模式已启用 - 所有GPIO操作将被模拟")
    
    def cleanup(self):
        """清理GPIO资源"""
        if not self.simulation_mode and RPI_AVAILABLE:
            GPIO.cleanup()
            print("GPIO资源已清理")

class BrushedDCMotorController(MotorController):
    """有刷直流电机控制器"""
    
    def __init__(self, pwm_pin, dir_pin=None, simulation_mode=False):
        """
        初始化有刷直流电机控制器
        
        Args:
            pwm_pin (int): PWM控制引脚
            dir_pin (int, optional): 方向控制引脚
            simulation_mode (bool): 仿真模式
        """
        super().__init__(simulation_mode)
        self.pwm_pin = pwm_pin
        self.dir_pin = dir_pin
        self.pwm = None
        
        self._setup_pins()
    
    def _setup_pins(self):
        """设置GPIO引脚"""
        if not self.simulation_mode:
            GPIO.setup(self.pwm_pin, GPIO.OUT)
            if self.dir_pin:
                GPIO.setup(self.dir_pin, GPIO.OUT)
            
            # 创建PWM对象 (1kHz频率)
            self.pwm = GPIO.PWM(self.pwm_pin, 1000)
            self.pwm.start(0)
        else:
            print(f"模拟设置: PWM引脚={self.pwm_pin}, 方向引脚={self.dir_pin}")
    
    def set_speed(self, speed_percent):
        """
        设置电机转速
        
        Args:
            speed_percent (float): 转速百分比 (-100 到 100)
                                  正值为正转，负值为反转
        """
        # 限制速度范围
        speed_percent = max(-100, min(100, speed_percent))
        
        # 确定方向和速度
        direction = 1 if speed_percent >= 0 else 0
        abs_speed = abs(speed_percent)
        
        if not self.simulation_mode:
            # 设置方向
            if self.dir_pin:
                GPIO.output(self.dir_pin, direction)
            
            # 设置PWM占空比
            self.pwm.ChangeDutyCycle(abs_speed)
        else:
            print(f"模拟控制: 方向={'正转' if direction else '反转'}, 速度={abs_speed}%")
    
    def stop(self):
        """停止电机"""
        if not self.simulation_mode:
            self.pwm.ChangeDutyCycle(0)
        else:
            print("模拟控制: 电机已停止")
    
    def toy_motor_control(self, target_speed_percent):
        """
        玩具电机简单控制示例
        
        Args:
            target_speed_percent (float): 目标速度百分比 (0-100)
            
        Returns:
            float: 等效控制电压
        """
        voltage = target_speed_percent * 0.01 * 6  # 6V供电
        self.set_speed(target_speed_percent)
        return voltage

class StepperMotorController(MotorController):
    """步进电机控制器"""
    
    def __init__(self, pins, steps_per_revolution=200, simulation_mode=False):
        """
        初始化步进电机控制器
        
        Args:
            pins (list): 四个控制引脚 [A+, A-, B+, B-]
            steps_per_revolution (int): 每转步数 (典型值200)
            simulation_mode (bool): 仿真模式
        """
        super().__init__(simulation_mode)
        self.pins = pins
        self.steps_per_revolution = steps_per_revolution
        self.current_position = 0  # 当前位置 (步数)
        
        # 四相步进序列 (全步驱动)
        self.step_sequence = [
            [1, 0, 0, 1],  # Step 1
            [1, 1, 0, 0],  # Step 2  
            [0, 1, 1, 0],  # Step 3
            [0, 0, 1, 1]   # Step 4
        ]
        
        self._setup_pins()
    
    def _setup_pins(self):
        """设置GPIO引脚"""
        if not self.simulation_mode:
            for pin in self.pins:
                GPIO.setup(pin, GPIO.OUT)
                GPIO.output(pin, 0)
        else:
            print(f"模拟设置: 步进电机引脚={self.pins}")
    
    def step(self, steps, delay=0.001, clockwise=True):
        """
        执行步进运动
        
        Args:
            steps (int): 步数
            delay (float): 步间延时 (秒)
            clockwise (bool): 顺时针方向
        """
        direction = 1 if clockwise else -1
        
        for i in range(abs(steps)):
            # 计算当前步序列索引
            step_index = (self.current_position * direction) % 4
            sequence = self.step_sequence[step_index]
            
            if not self.simulation_mode:
                # 输出步进序列
                for j, pin in enumerate(self.pins):
                    GPIO.output(pin, sequence[j])
            else:
                if i < 5:  # 只显示前5步的模拟信息
                    print(f"模拟步进: 步{i+1}, 序列={sequence}")
            
            time.sleep(delay)
            self.current_position += direction
    
    def move_to_position(self, target_position, speed_rpm=60):
        """
        移动到指定位置
        
        Args:
            target_position (int): 目标位置 (步数)
            speed_rpm (float): 转速 (RPM)
        """
        steps_needed = target_position - self.current_position
        delay = 60 / (self.steps_per_revolution * speed_rpm * 4)  # 四相延时
        
        if steps_needed != 0:
            self.step(abs(steps_needed), delay, steps_needed > 0)
    
    def printer_motor_control(self, target_position_mm, steps_per_mm=80):
        """
        3D打印机电机控制示例
        
        Args:
            target_position_mm (float): 目标位置 (毫米)
            steps_per_mm (int): 每毫米步数
            
        Returns:
            int: 需要的步数
        """
        steps_needed = int(target_position_mm * steps_per_mm)
        target_position = self.current_position + steps_needed
        self.move_to_position(target_position)
        return steps_needed

class ServoMotorController(MotorController):
    """舵机控制器"""
    
    def __init__(self, pwm_pin, min_angle=0, max_angle=180, simulation_mode=False):
        """
        初始化舵机控制器
        
        Args:
            pwm_pin (int): PWM控制引脚
            min_angle (float): 最小角度
            max_angle (float): 最大角度  
            simulation_mode (bool): 仿真模式
        """
        super().__init__(simulation_mode)
        self.pwm_pin = pwm_pin
        self.min_angle = min_angle
        self.max_angle = max_angle
        self.current_angle = 90  # 初始中位
        self.pwm = None
        
        self._setup_pins()
    
    def _setup_pins(self):
        """设置GPIO引脚"""
        if not self.simulation_mode:
            GPIO.setup(self.pwm_pin, GPIO.OUT)
            # 创建50Hz PWM (舵机标准频率)
            self.pwm = GPIO.PWM(self.pwm_pin, 50)
            self.pwm.start(0)
        else:
            print(f"模拟设置: 舵机PWM引脚={self.pwm_pin}")
    
    def set_angle(self, angle):
        """
        设置舵机角度
        
        Args:
            angle (float): 目标角度 (度)
        """
        # 限制角度范围
        angle = max(self.min_angle, min(self.max_angle, angle))
        
        # 计算PWM占空比 (1-2ms脉宽对应0-180度)
        pulse_width = 1.0 + (angle / 180.0) * 1.0  # 1-2ms
        duty_cycle = (pulse_width / 20.0) * 100     # 50Hz = 20ms周期
        
        if not self.simulation_mode:
            self.pwm.ChangeDutyCycle(duty_cycle)
        else:
            print(f"模拟控制: 舵机角度={angle}°, 占空比={duty_cycle:.1f}%")
        
        self.current_angle = angle
    
    def servo_control_demo(self, target_angle_deg):
        """
        舵机角度控制示例
        
        Args:
            target_angle_deg (float): 目标角度
            
        Returns:
            float: PWM脉宽 (ms)
        """
        pulse_width = 1.5 + (target_angle_deg / 180) * 1.0  # 1.5-2.5ms脉宽
        self.set_angle(target_angle_deg)
        return pulse_width
    
    def sweep_demo(self, cycles=3, delay=0.02):
        """舵机摆动演示"""
        print("开始舵机摆动演示...")
        
        for cycle in range(cycles):
            print(f"摆动周期 {cycle + 1}/{cycles}")
            
            # 0度到180度
            for angle in range(0, 181, 5):
                self.set_angle(angle)
                time.sleep(delay)
            
            # 180度到0度
            for angle in range(180, -1, -5):
                self.set_angle(angle)
                time.sleep(delay)
        
        # 回到中位
        self.set_angle(90)
        print("摆动演示完成")

class BleDCMotorController(MotorController):
    """无刷直流电机控制器 (简化版)"""
    
    def __init__(self, pwm_pins, hall_pins=None, simulation_mode=False):
        """
        初始化无刷直流电机控制器
        
        Args:
            pwm_pins (list): 三相PWM引脚 [U, V, W]
            hall_pins (list, optional): 霍尔传感器引脚
            simulation_mode (bool): 仿真模式
        """
        super().__init__(simulation_mode)
        self.pwm_pins = pwm_pins
        self.hall_pins = hall_pins
        self.pwm_objects = []
        
        self._setup_pins()
    
    def _setup_pins(self):
        """设置GPIO引脚"""
        if not self.simulation_mode:
            for pin in self.pwm_pins:
                GPIO.setup(pin, GPIO.OUT)
                pwm = GPIO.PWM(pin, 1000)  # 1kHz PWM
                pwm.start(0)
                self.pwm_objects.append(pwm)
        else:
            print(f"模拟设置: 无刷电机PWM引脚={self.pwm_pins}")
    
    def drone_motor_control(self, target_rpm):
        """
        无人机电机控制示例
        
        Args:
            target_rpm (float): 目标转速 (RPM)
            
        Returns:
            float: PWM占空比
        """
        max_rpm = 8000
        pwm_duty = min(target_rpm / max_rpm, 1.0)
        
        if not self.simulation_mode:
            # 简化的三相控制 (实际需要换向逻辑)
            for pwm in self.pwm_objects:
                pwm.ChangeDutyCycle(pwm_duty * 100)
        else:
            print(f"模拟控制: 无刷电机转速={target_rpm}RPM, 占空比={pwm_duty*100:.1f}%")
        
        return pwm_duty

def demo_all_motors():
    """演示所有电机控制"""
    print("消费电子电机控制演示")
    print("=" * 40)
    
    # 有刷直流电机演示
    print("\n1. 有刷直流电机演示:")
    brushed_motor = BrushedDCMotorController(pwm_pin=18, dir_pin=19, simulation_mode=True)
    brushed_motor.set_speed(50)
    time.sleep(1)
    brushed_motor.set_speed(-30)
    time.sleep(1)
    brushed_motor.stop()
    
    # 步进电机演示
    print("\n2. 步进电机演示:")
    stepper = StepperMotorController(pins=[20, 21, 22, 23], simulation_mode=True)
    stepper.step(100, delay=0.001)  # 前进100步
    stepper.printer_motor_control(10)  # 移动10mm
    
    # 舵机演示
    print("\n3. 舵机演示:")
    servo = ServoMotorController(pwm_pin=24, simulation_mode=True)
    servo.set_angle(0)
    time.sleep(0.5)
    servo.set_angle(90)
    time.sleep(0.5)
    servo.set_angle(180)
    
    # 无刷电机演示
    print("\n4. 无刷直流电机演示:")
    bldc = BleDCMotorController(pwm_pins=[25, 26, 27], simulation_mode=True)
    bldc.drone_motor_control(3000)  # 3000 RPM
    
    print("\n演示完成!")

def main():
    """主函数"""
    demo_all_motors()

if __name__ == "__main__":
    main()
