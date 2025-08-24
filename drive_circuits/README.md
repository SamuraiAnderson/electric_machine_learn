# 🔌 电机驱动电路

本目录包含步进电机驱动芯片和相关硬件设计内容。

## 📚 **文档目录**

- [`stepper_driver_interfaces.md`](./stepper_driver_interfaces.md) - 步进电机驱动芯片接口类型详解
- [`ms41919_analysis.md`](./ms41919_analysis.md) - MS41919双路SPI驱动芯片详解  
- [`dual_channel_concept.md`](./dual_channel_concept.md) - 双路步进电机驱动概念解析
- [`microstepping_explained.md`](./microstepping_explained.md) - 步进电机细分精度详解
- [`ms41919_spi_registers.md`](./ms41919_spi_registers.md) - MS41919 SPI寄存器详解
- [`startup_delay_selection.md`](./startup_delay_selection.md) - 启动延时选择指南 🎯 **实用指南**

## 🎯 **学习路径**

### **1. 基础概念**
先阅读 [`stepper_driver_interfaces.md`](./stepper_driver_interfaces.md) 了解各种驱动芯片接口类型

### **2. 具体芯片**  
通过 [`ms41919_analysis.md`](./ms41919_analysis.md) 深入了解MS41919的SPI控制方式

### **3. 双路原理**
学习 [`dual_channel_concept.md`](./dual_channel_concept.md) 理解双路驱动的优势和应用

### **4. 细分技术**
通过 [`microstepping_explained.md`](./microstepping_explained.md) 深入理解细分精度的原理和应用

### **5. SPI寄存器**
学习 [`ms41919_spi_registers.md`](./ms41919_spi_registers.md) 理解芯片内部寄存器和SPI通信原理

### **6. 实用配置指南**
阅读 [`startup_delay_selection.md`](./startup_delay_selection.md) 掌握启动延时参数的选择方法 🎯

## 🔧 **实践代码**
相关的Python演示代码位于 [`../python_examples/stepper_driver_demo.py`](../python_examples/stepper_driver_demo.py)
