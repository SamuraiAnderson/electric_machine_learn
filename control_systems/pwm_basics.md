# 🔄 PWM原理详解

**PWM (Pulse Width Modulation)** = **脉冲宽度调制**

PWM是电机控制中最重要的技术之一，通过调节脉冲的宽度来控制电机的平均功率。

---

## 🔍 PWM基本概念

### 📊 **什么是PWM？**

PWM是一种**数字控制模拟输出**的技术：
- **输入**: 数字信号 (只有高电平和低电平)
- **输出**: 控制模拟量 (如电机转速、LED亮度)
- **原理**: 通过调节脉冲的**宽度比例**来改变平均输出功率

### 📈 **PWM核心参数**

#### 1. **占空比 (Duty Cycle)**
```
占空比 = 高电平时间 / 总周期时间 × 100%

例如：
- 占空比 50% = 高电平时间占一半
- 占空比 80% = 高电平时间占80%
- 占空比 20% = 高电平时间占20%
```

#### 2. **频率 (Frequency)**
```
频率 = 1 / 周期时间

常见PWM频率：
- 电机控制: 1kHz - 20kHz
- LED调光: 100Hz - 1kHz  
- 伺服控制: 50Hz (20ms周期)
```

#### 3. **平均电压**
```
平均电压 = 供电电压 × 占空比

例如：12V供电，50%占空比 → 平均6V输出
```

---

## 🌊 PWM波形分析

### 📊 **不同占空比的PWM波形**

```
占空比 10%:  ‾‾____________________‾‾____________________
               高电平(短)    低电平(长)

占空比 50%:  ‾‾‾‾‾‾‾‾‾‾____________‾‾‾‾‾‾‾‾‾‾____________
               高电平(50%)   低电平(50%)

占空比 90%:  ‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾__‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾__
               高电平(长)    低电平(短)
```

### ⚡ **PWM与平均电压的关系**

| 占空比 | 高电平时间 | 平均电压 (12V供电) | 电机转速 |
|-------|-----------|-------------------|---------|
| 0% | 0% | 0V | 停止 |
| 25% | 25% | 3V | 慢速 |
| 50% | 50% | 6V | 中速 |
| 75% | 75% | 9V | 快速 |
| 100% | 100% | 12V | 最高速 |

---

## 🎮 PWM在电机控制中的应用

### 🔵 **有刷直流电机 PWM控制**

#### 工作原理
```python
# PWM控制有刷直流电机的基本原理

def brushed_dc_pwm_control(duty_cycle_percent):
    """
    有刷直流电机PWM控制
    
    Args:
        duty_cycle_percent: 占空比百分比 (0-100)
    
    原理:
        PWM占空比 → 平均电压 → 电机转速
        duty_cycle ↑ → 平均电压 ↑ → 转速 ↑
    """
    supply_voltage = 12  # 12V供电
    average_voltage = supply_voltage * (duty_cycle_percent / 100)
    
    # 转速与平均电压近似线性关系
    # 假设12V时最大转速为3000 RPM
    max_rpm = 3000
    motor_rpm = max_rpm * (duty_cycle_percent / 100)
    
    return {
        "占空比": f"{duty_cycle_percent}%",
        "平均电压": f"{average_voltage:.1f}V", 
        "预期转速": f"{motor_rpm:.0f} RPM"
    }

# 示例计算
for duty in [0, 25, 50, 75, 100]:
    result = brushed_dc_pwm_control(duty)
    print(f"占空比{result['占空比']}: {result['平均电压']} → {result['预期转速']}")
```

#### 实际控制电路
```
MCU GPIO → PWM信号 → MOSFET驱动器 → MOSFET → 电机

PWM频率选择:
- 低频 (100Hz-1kHz): 听得到PWM噪音，但控制简单
- 中频 (1kHz-10kHz): 最常用，平衡性能和噪音
- 高频 (>10kHz): 无听觉噪音，但开关损耗增加
```

### 🟢 **无刷直流电机 PWM控制**

#### 三相PWM控制
```python
def bldc_three_phase_pwm():
    """
    无刷直流电机三相PWM控制原理
    
    无刷电机需要三路PWM信号控制三相绕组:
    - PWM_U: U相控制
    - PWM_V: V相控制  
    - PWM_W: W相控制
    
    通过改变三相PWM的相位和幅值来控制:
    1. 转速 (所有相的PWM占空比)
    2. 转向 (三相PWM的相序)
    """
    
    import math
    
    # 电角度 (0-360度)
    electrical_angles = list(range(0, 361, 60))
    
    print("无刷电机三相PWM控制序列:")
    print("电角度  U相PWM  V相PWM  W相PWM")
    print("-" * 35)
    
    for angle in electrical_angles:
        # 三相正弦PWM (简化)
        u_pwm = 50 + 40 * math.sin(math.radians(angle))
        v_pwm = 50 + 40 * math.sin(math.radians(angle - 120))
        w_pwm = 50 + 40 * math.sin(math.radians(angle - 240))
        
        print(f"{angle:3d}°    {u_pwm:5.1f}%   {v_pwm:5.1f}%   {w_pwm:5.1f}%")

bldc_three_phase_pwm()
```

### 🔴 **舵机 PWM控制**

#### 脉宽调制控制角度
```python
def servo_pwm_control(target_angle):
    """
    舵机PWM控制 - 通过脉宽控制角度
    
    舵机PWM特点:
    - 固定频率: 50Hz (20ms周期)
    - 控制参数: 脉冲宽度 (不是占空比)
    - 脉宽范围: 1ms-2ms (对应0°-180°)
    
    Args:
        target_angle: 目标角度 (0-180度)
        
    Returns:
        dict: 控制参数
    """
    
    # 舵机PWM参数
    pwm_frequency = 50  # 50Hz
    period_ms = 1000 / pwm_frequency  # 20ms周期
    
    # 脉宽计算 (1ms对应0°, 2ms对应180°)
    pulse_width_ms = 1.0 + (target_angle / 180.0) * 1.0  # 1-2ms
    
    # 占空比计算
    duty_cycle = (pulse_width_ms / period_ms) * 100
    
    return {
        "目标角度": f"{target_angle}°",
        "脉冲宽度": f"{pulse_width_ms:.2f}ms",
        "占空比": f"{duty_cycle:.1f}%",
        "PWM频率": f"{pwm_frequency}Hz"
    }

# 舵机角度控制示例
print("舵机PWM控制参数:")
for angle in [0, 45, 90, 135, 180]:
    result = servo_pwm_control(angle)
    print(f"{result['目标角度']}: {result['脉冲宽度']} (占空比{result['占空比']})")
```

---

## 🛠️ PWM硬件实现

### 🔌 **树莓派 PWM实现**

```python
import RPi.GPIO as GPIO
import time

def raspberry_pi_pwm_demo():
    """树莓派PWM控制演示"""
    
    # GPIO设置
    GPIO.setmode(GPIO.BCM)
    pwm_pin = 18
    GPIO.setup(pwm_pin, GPIO.OUT)
    
    # 创建PWM对象 (1kHz频率)
    pwm = GPIO.PWM(pwm_pin, 1000)
    pwm.start(0)  # 0%占空比开始
    
    print("PWM调速演示:")
    
    try:
        # 逐步增加PWM占空比
        for duty_cycle in range(0, 101, 10):
            pwm.ChangeDutyCycle(duty_cycle)
            print(f"占空比: {duty_cycle}%")
            time.sleep(1)
            
        # 逐步减少PWM占空比  
        for duty_cycle in range(100, -1, -10):
            pwm.ChangeDutyCycle(duty_cycle)
            print(f"占空比: {duty_cycle}%")
            time.sleep(1)
            
    finally:
        pwm.stop()
        GPIO.cleanup()
        
# 注意：这个函数需要在树莓派上运行
```

### 🎯 **Arduino PWM实现**

```cpp
// Arduino PWM控制示例
void setup() {
    Serial.begin(9600);
    // PWM引脚 (3, 5, 6, 9, 10, 11 支持PWM)
    pinMode(9, OUTPUT);
}

void loop() {
    // PWM值范围: 0-255 (对应0-100%占空比)
    
    // 渐亮
    for(int pwm_value = 0; pwm_value <= 255; pwm_value += 5) {
        analogWrite(9, pwm_value);
        
        // 计算占空比百分比
        float duty_cycle = (pwm_value / 255.0) * 100;
        Serial.print("PWM: ");
        Serial.print(pwm_value);
        Serial.print(" (");
        Serial.print(duty_cycle);
        Serial.println("%)");
        
        delay(100);
    }
    
    // 渐暗
    for(int pwm_value = 255; pwm_value >= 0; pwm_value -= 5) {
        analogWrite(9, pwm_value);
        delay(100);
    }
}
```

---

## 📊 PWM性能参数

### ⚡ **频率选择指南**

| 应用场景 | 推荐频率 | 原因 | 注意事项 |
|---------|---------|------|---------|
| **有刷直流电机** | 1kHz-10kHz | 平衡效率和噪音 | 太低有噪音，太高开关损耗大 |
| **无刷直流电机** | 10kHz-50kHz | 高效率，低噪音 | 需要快速开关器件 |
| **舵机控制** | 50Hz | 标准协议 | 固定频率，改变脉宽 |
| **LED调光** | 100Hz-1kHz | 避免闪烁 | 人眼感知阈值 |

### 🔋 **PWM效率分析**

```python
def pwm_efficiency_analysis():
    """PWM效率分析"""
    
    print("PWM控制效率分析:")
    print("占空比  理论效率  实际效率  主要损耗")
    print("-" * 45)
    
    duty_cycles = [10, 25, 50, 75, 90]
    
    for duty in duty_cycles:
        # 理论效率 (忽略开关损耗)
        theoretical_eff = duty
        
        # 实际效率 (考虑开关损耗、导通损耗等)
        switching_loss = 2  # 2%开关损耗
        conduction_loss = (100 - duty) * 0.05  # 导通损耗
        actual_eff = theoretical_eff - switching_loss - conduction_loss
        
        main_loss = "开关损耗" if duty > 70 else "导通损耗"
        
        print(f"{duty:3d}%    {theoretical_eff:3d}%      {actual_eff:5.1f}%    {main_loss}")

pwm_efficiency_analysis()
```

---

## 🎯 PWM常见问题解答

### ❓ **Q1: PWM频率如何选择？**

**A:** 根据应用选择：
- **电机控制**: 1kHz-20kHz (听不到噪音，效率高)
- **舵机控制**: 50Hz (固定协议)
- **LED调光**: 100Hz-1kHz (避免闪烁)

### ❓ **Q2: PWM占空比和电机转速是线性关系吗？**

**A:** 近似线性，但不完全线性：
```
低占空比 (0-20%): 可能无法启动 (死区)
中等占空比 (20-80%): 近似线性关系
高占空比 (80-100%): 增长趋缓 (饱和区)
```

### ❓ **Q3: 为什么不直接用模拟电压控制？**

**A:** PWM的优势：
- **效率高**: 开关损耗小，线性调压损耗大
- **精度高**: 数字控制，不受温度漂移影响
- **成本低**: 数字电路比精密模拟电路便宜
- **抗干扰**: 数字信号抗干扰能力强

### ❓ **Q4: PWM信号如何转换为平滑电压？**

**A:** 通过**低通滤波**：
```
PWM信号 → 低通滤波器 (电感+电容) → 平滑直流电压

滤波器设计:
- 截止频率 << PWM频率
- 常用: LC滤波器或RC滤波器
```

---

## 💡 PWM实用技巧

### 🔧 **软件PWM vs 硬件PWM**

| 特性 | 软件PWM | 硬件PWM |
|------|---------|---------|
| **精度** | 受CPU负载影响 | 精度高，稳定 |
| **数量** | 任意GPIO | 有限的PWM通道 |
| **CPU占用** | 高 | 几乎为0 |
| **应用场景** | 简单控制 | 精密控制 |

### ⚙️ **PWM调试技巧**

```python
def pwm_debugging_tips():
    """PWM调试技巧"""
    
    tips = [
        {
            "问题": "电机不转",
            "可能原因": "占空比太低，死区",
            "解决方法": "增加最小占空比到20%以上"
        },
        {
            "问题": "PWM噪音大", 
            "可能原因": "频率太低",
            "解决方法": "提高PWM频率到1kHz以上"
        },
        {
            "问题": "电机发热严重",
            "可能原因": "PWM频率太高，开关损耗大",
            "解决方法": "降低频率或改用更快的开关器件"
        },
        {
            "问题": "转速不稳定",
            "可能原因": "PWM精度不够",
            "解决方法": "使用硬件PWM或提高分辨率"
        }
    ]
    
    print("PWM常见问题调试指南:")
    for i, tip in enumerate(tips, 1):
        print(f"\n{i}. {tip['问题']}")
        print(f"   原因: {tip['可能原因']}")
        print(f"   解决: {tip['解决方法']}")

pwm_debugging_tips()
```

---

## 🚀 PWM进阶应用

### 🎛️ **多相PWM控制**

用于无刷电机、步进电机的精确控制：
```python
def multi_phase_pwm():
    """多相PWM控制示例"""
    
    import math
    
    # 三相120度分布
    phases = ['U', 'V', 'W']
    phase_angles = [0, 120, 240]  # 度
    
    print("三相PWM控制时序:")
    print("时间  U相   V相   W相")
    print("-" * 25)
    
    for t in range(0, 360, 30):
        pwm_values = []
        for angle in phase_angles:
            # 正弦PWM调制
            sin_value = math.sin(math.radians(t + angle))
            pwm = 50 + 40 * sin_value  # 50%基础 + 40%调制
            pwm_values.append(max(0, min(100, pwm)))
        
        print(f"{t:3d}°  {pwm_values[0]:4.1f}% {pwm_values[1]:4.1f}% {pwm_values[2]:4.1f}%")

multi_phase_pwm()
```

### 📈 **自适应PWM控制**

根据负载自动调整PWM参数：
```python
def adaptive_pwm_control(target_speed, current_speed, load_current):
    """
    自适应PWM控制算法
    
    根据速度误差和负载电流自动调整PWM
    """
    
    # PID控制器参数
    kp = 0.5  # 比例系数
    ki = 0.1  # 积分系数
    kd = 0.05 # 微分系数
    
    # 速度误差
    speed_error = target_speed - current_speed
    
    # 基础PWM (根据目标速度)
    base_pwm = (target_speed / 100) * 100  # 简化线性关系
    
    # 负载补偿 (负载越大，需要更大PWM)
    load_compensation = load_current * 5  # 每A电流补偿5%PWM
    
    # PID调节
    pid_output = kp * speed_error  # 简化版，实际需要积分和微分项
    
    # 最终PWM
    final_pwm = base_pwm + load_compensation + pid_output
    final_pwm = max(0, min(100, final_pwm))  # 限制在0-100%
    
    return {
        "目标速度": f"{target_speed}%",
        "当前速度": f"{current_speed}%", 
        "速度误差": f"{speed_error}%",
        "负载电流": f"{load_current}A",
        "基础PWM": f"{base_pwm:.1f}%",
        "负载补偿": f"{load_compensation:.1f}%",
        "PID调节": f"{pid_output:.1f}%",
        "最终PWM": f"{final_pwm:.1f}%"
    }

# 自适应控制示例
result = adaptive_pwm_control(
    target_speed=80,   # 目标80%速度
    current_speed=75,  # 当前75%速度
    load_current=1.5   # 负载电流1.5A
)

print("\n自适应PWM控制结果:")
for key, value in result.items():
    print(f"{key}: {value}")
```

---

## 🎯 总结

### ✅ **PWM核心要点**

1. **基本原理**: 通过改变脉冲宽度比例控制平均功率
2. **关键参数**: 占空比、频率、平均电压
3. **电机应用**: 转速控制的主要方法
4. **优势**: 高效率、高精度、低成本
5. **选择依据**: 根据应用场景选择合适的频率和分辨率

### 🚀 **实际应用建议**

- **入门项目**: 先用软件PWM理解原理
- **性能要求高**: 使用硬件PWM
- **多电机控制**: 考虑专用PWM控制芯片
- **调试过程**: 从低频开始，逐步优化参数

**PWM就是电机控制的"油门踏板"** - 踩得越深(占空比越大)，电机转得越快！🎮
