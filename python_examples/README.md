# Python示例代码

本目录包含消费电子电机学习的Python代码示例。

## 📁 文件结构

- `motor_analysis.py` - 电机特性分析与工程计算 🎨 **核心功能**
- `motor_controller.py` - 直接GPIO电机控制模板 🎮 **基础接口**
- `stepper_driver_demo.py` - 步进电机驱动芯片控制 🔌 **任务导向**
- `microstepping_demo.py` - 步进电机细分精度演示 ⚙️ **技术深度**
- `stepper_physics_demo.py` - 步进电机物理原理演示 🔬 **原理解析**
- `pwm_demo.py` - PWM原理演示与可视化 🔄 **基础原理**
- `requirements.txt` - Python依赖包列表
- `outputs/` - 生成的图片输出目录 📊 **自动生成**
- `.gitignore` - Git忽略文件配置

## 💡 **代码设计原则**

遵循"代码黄金定位"原则：
- ✅ **可视化抽象概念** - 让用户"看到"电机特性
- ✅ **自动化繁琐计算** - 让用户"算出"工程参数  
- ✅ **提供实用模板** - 让用户"拿去就用"
- ❌ **避免纯文字演示** - 文档已能说清楚的不用代码重复

## 🚀 快速开始

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 运行电机特性分析
```bash
python motor_analysis.py
```
**双重功能：**
- **可视化展示**: 生成启动/运行/制动特性图
- **工程计算**: 负载转矩计算、电机选型指导

**生成的图表文件：**
- `motor_startup.png` - 启动特性对比图
- `motor_running.png` - 运行特性对比图  
- `motor_braking.png` - 制动特性对比图

### 3. 运行直接GPIO电机控制
```bash
python motor_controller.py
```
基础的GPIO直接控制电机模板 (四线步进电机等)

### 4. 运行步进电机驱动芯片演示 
```bash
python stepper_driver_demo.py
```

### **细分精度演示**
```bash
python microstepping_demo.py
```

### **物理原理演示**
```bash
python stepper_physics_demo.py
```
**任务导向的实际应用演示：**
- 3D打印机XYZ轴控制
- CNC精密主轴进给
- 相机云台Pan/Tilt控制
- 驱动芯片接口对比 (STEP/DIR, SPI, UART)

### 5. 运行PWM原理演示
```bash
python pwm_demo.py
```
演示PWM波形、占空比效果、电机控制关系等 (配合PWM基础教程)

## 📊 输出文件说明

所有Python脚本生成的图片文件会自动保存到 `outputs/` 目录：
- 🎨 **电机特性图表**: `motor_startup.png`, `motor_running.png`, `motor_braking.png`
- 🔄 **PWM波形图**: `pwm_waveforms_comparison.png`, `servo_pwm_control.png`
- 📈 **关系分析图**: `motor_speed_pwm_relationship.png`, `pwm_efficiency_analysis.png`

## 🔧 **工程计算工具使用**

### 负载转矩估算
```python
from motor_analysis import MotorEngineering

# 计算1kg负载，5cm半径的转矩需求
torque = MotorEngineering.estimate_load_torque(1.0, 0.05)
print(f"负载转矩: {torque:.3f} N⋅m")
```

### 电机选型指导
```python
# 基于计算结果获得选型建议
motor_type, power = MotorEngineering.motor_selection_guide(0.05)
print(f"推荐: {motor_type}, 功率范围: {power}")
```

### 综合工程计算
```python
# 完整的电机需求分析
result = MotorEngineering.calculate_motor_requirements(
    load_mass_kg=1.0,      # 1kg负载
    radius_m=0.05,         # 5cm半径
    max_acceleration=10    # 10 rad/s²角加速度
)
for key, value in result.items():
    print(f"{key}: {value}")
```

**注意**: `outputs/` 目录已加入 `.gitignore`，不会提交到版本控制。

## 🎯 使用说明

### 硬件模式 (树莓派)
```python
from motor_controller import BrushedDCMotorController

# 真实硬件控制
motor = BrushedDCMotorController(pwm_pin=18, simulation_mode=False)
motor.set_speed(50)  # 50%转速
```

### 仿真模式 (学习演示)
```python
from motor_controller import BrushedDCMotorController

# 仿真模式，无需硬件
motor = BrushedDCMotorController(pwm_pin=18, simulation_mode=True)
motor.set_speed(50)  # 输出控制信息
```

## 🔧 代码特点

- **完整注释**: 详细的中文注释和文档字符串
- **模拟支持**: 无硬件环境也可运行学习
- **实用导向**: 可直接用于项目开发
- **教学友好**: 清晰的演示和示例
- **操作指导**: 提供具体的操作步骤和注意事项
