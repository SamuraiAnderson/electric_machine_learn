#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MS41919启动延时计算器
根据负载、精度、响应、应用等因子计算最优启动延时参数
"""

def calculate_startup_delay(load_factor, precision_factor, response_factor, application_factor):
    """
    启动延时近似计算函数
    
    DT_optimal = f(负载, 精度, 响应, 应用)
    
    Args:
        load_factor: 负载因子 (1.0-3.0)
            1.0 = 轻负载 (小云台头)
            2.0 = 中负载 (标准摄像头) 
            3.0 = 重负载 (大镜头+齿轮)
            
        precision_factor: 精度因子 (1.0-4.0)  
            1.0 = 基础精度 (±1°)
            2.0 = 标准精度 (±0.5°)
            3.0 = 高精度 (±0.1°)
            4.0 = 超高精度 (±0.05°)
            
        response_factor: 响应因子 (0.5-2.0)
            0.5 = 超快响应要求
            1.0 = 标准响应要求
            2.0 = 响应不敏感
            
        application_factor: 应用因子 (1.0-2.5)
            1.0 = 一般定位应用
            1.5 = 摄像头跟踪
            2.0 = 专业摄像头云台
            2.5 = 科研精密仪器
    
    Returns:
        dict: {"DT1": value, "DT2A": value, "DT2B": value}
    """
    
    # 参数验证
    load_factor = max(1.0, min(3.0, load_factor))
    precision_factor = max(1.0, min(4.0, precision_factor))
    response_factor = max(0.5, min(2.0, response_factor))
    application_factor = max(1.0, min(2.5, application_factor))
    
    # 基础延时 (最小可用值)
    base_dt1 = 10
    base_dt2 = 5
    
    # 复合因子计算
    composite_factor = (load_factor * precision_factor * application_factor) / response_factor
    
    # DT1 (系统延时) = 基础值 × 复合因子
    dt1 = int(base_dt1 * composite_factor)
    
    # DT2A/B (电机延时) = DT1 的 50-70%
    dt2_ratio = 0.5 + (precision_factor - 1) * 0.05  # 精度越高，电机延时占比越大
    dt2a = int(dt1 * dt2_ratio)
    dt2b = dt2a  # 通常保持一致
    
    # 边界限制
    dt1 = max(10, min(200, dt1))
    dt2a = max(5, min(150, dt2a))
    dt2b = max(5, min(150, dt2b))
    
    return {
        "DT1": dt1,
        "DT2A": dt2a, 
        "DT2B": dt2b,
        "composite_factor": round(composite_factor, 2),
        "estimated_delay_ms": round(dt1 * 0.5, 1),  # 粗略时间估算
        "factors": {
            "load": load_factor,
            "precision": precision_factor,
            "response": response_factor,
            "application": application_factor
        }
    }

def preset_configurations():
    """预设的常见配置"""
    
    presets = {
        "摄像头云台_轻载": {
            "description": "手机摄像头、小型运动相机",
            "factors": (1.0, 2.0, 1.0, 1.5),
            "expected": "平滑启动，响应快"
        },
        "摄像头云台_标准": {
            "description": "标准摄像头，直播设备",
            "factors": (2.0, 2.0, 1.0, 2.0),
            "expected": "极其平滑，适合录像 ⭐推荐"
        },
        "摄像头云台_重载": {
            "description": "大镜头摄像头，专业设备",
            "factors": (2.5, 3.0, 1.5, 2.0),
            "expected": "绝对无振动，专业级"
        },
        "快速游戏云台": {
            "description": "游戏设备，快速跟踪",
            "factors": (1.5, 1.5, 0.5, 1.0),
            "expected": "快速响应，适度平滑"
        },
        "精密科研设备": {
            "description": "科研仪器，超高精度",
            "factors": (2.5, 4.0, 2.0, 2.5),
            "expected": "超精密，极其稳定"
        },
        "工业自动化": {
            "description": "工业设备，可靠性优先",
            "factors": (2.0, 2.5, 1.5, 2.0),
            "expected": "可靠稳定，中等响应"
        }
    }
    
    return presets

def display_preset_results():
    """显示预设配置的计算结果"""
    
    print("🧮 MS41919启动延时预设配置计算结果:")
    print("=" * 70)
    
    presets = preset_configurations()
    
    for preset_name, preset_info in presets.items():
        factors = preset_info["factors"]
        result = calculate_startup_delay(*factors)
        
        print(f"📋 {preset_name}:")
        print(f"   应用场景: {preset_info['description']}")
        print(f"   输入因子: 负载={factors[0]}, 精度={factors[1]}, 响应={factors[2]}, 应用={factors[3]}")
        print(f"   推荐配置: DT1={result['DT1']}, DT2A={result['DT2A']}, DT2B={result['DT2B']}")
        print(f"   复合因子: {result['composite_factor']}")
        print(f"   预估延时: ~{result['estimated_delay_ms']}ms")
        print(f"   预期效果: {preset_info['expected']}")
        print()

def interactive_calculator():
    """交互式计算器"""
    
    print("🎛️ MS41919启动延时交互式计算器")
    print("=" * 45)
    print("请输入各项因子 (直接回车使用默认值):")
    print()
    
    try:
        # 负载因子
        load_input = input("负载因子 (1.0-3.0, 默认2.0): ").strip()
        load_factor = float(load_input) if load_input else 2.0
        
        # 精度因子
        precision_input = input("精度因子 (1.0-4.0, 默认2.0): ").strip()
        precision_factor = float(precision_input) if precision_input else 2.0
        
        # 响应因子
        response_input = input("响应因子 (0.5-2.0, 默认1.0): ").strip()
        response_factor = float(response_input) if response_input else 1.0
        
        # 应用因子
        application_input = input("应用因子 (1.0-2.5, 默认2.0): ").strip()
        application_factor = float(application_input) if application_input else 2.0
        
        print("\n🔧 计算结果:")
        print("=" * 30)
        
        result = calculate_startup_delay(load_factor, precision_factor, response_factor, application_factor)
        
        print(f"输入因子: 负载={result['factors']['load']}, 精度={result['factors']['precision']}, 响应={result['factors']['response']}, 应用={result['factors']['application']}")
        print(f"推荐配置: DT1={result['DT1']}, DT2A={result['DT2A']}, DT2B={result['DT2B']}")
        print(f"复合因子: {result['composite_factor']}")
        print(f"预估延时: ~{result['estimated_delay_ms']}ms")
        
        # 提供配置建议
        if result['estimated_delay_ms'] < 15:
            print("💡 配置建议: 快速响应配置，适合游戏和快速跟踪")
        elif result['estimated_delay_ms'] < 40:
            print("💡 配置建议: 标准配置，适合大多数摄像头云台")
        elif result['estimated_delay_ms'] < 80:
            print("💡 配置建议: 精密配置，适合专业摄像设备")
        else:
            print("💡 配置建议: 超精密配置，适合科研和工业应用")
            
    except ValueError:
        print("❌ 输入格式错误，请输入有效的数字")
    except KeyboardInterrupt:
        print("\n👋 退出计算器")

def compare_configurations(configs):
    """比较多个配置"""
    
    print("📊 配置对比分析:")
    print("=" * 80)
    print(f"{'配置名称':<15} {'DT1':<4} {'DT2A':<5} {'DT2B':<5} {'延时(ms)':<8} {'复合因子':<6} {'适用场景'}")
    print("-" * 80)
    
    for config_name, factors in configs.items():
        if isinstance(factors, tuple):
            result = calculate_startup_delay(*factors)
            
            # 确定适用场景
            delay_ms = result['estimated_delay_ms']
            if delay_ms < 15:
                scenario = "快速响应"
            elif delay_ms < 40:
                scenario = "标准应用"
            elif delay_ms < 80:
                scenario = "精密控制"
            else:
                scenario = "超精密"
                
            print(f"{config_name:<15} {result['DT1']:<4} {result['DT2A']:<5} {result['DT2B']:<5} {result['estimated_delay_ms']:<8} {result['composite_factor']:<6} {scenario}")

def generate_c_code(dt1, dt2a, dt2b):
    """生成C代码配置"""
    
    c_code = f"""
// MS41919启动延时配置 (自动生成)
#define MS41919_DT1_VALUE    {dt1}     // 系统启动延时
#define MS41919_DT2A_VALUE   {dt2a}     // α电机启动延时  
#define MS41919_DT2B_VALUE   {dt2b}     // β电机启动延时

// 寄存器配置函数
void ms41919_configure_startup_delay(void) {{
    // 配置系统延时 (0x20寄存器)
    ms41919_write_register(0x20, MS41919_DT1_VALUE);
    
    // 配置α电机延时 (0x22寄存器)  
    ms41919_write_register(0x22, MS41919_DT2A_VALUE);
    
    // 配置β电机延时 (0x27寄存器)
    ms41919_write_register(0x27, MS41919_DT2B_VALUE);
    
    printf("启动延时配置完成: DT1=%d, DT2A=%d, DT2B=%d\\n", 
           MS41919_DT1_VALUE, MS41919_DT2A_VALUE, MS41919_DT2B_VALUE);
}}
"""
    return c_code

def main():
    """主程序"""
    
    print("🎯 MS41919启动延时选择计算器")
    print("=" * 40)
    print()
    
    while True:
        print("请选择操作:")
        print("1. 查看预设配置")
        print("2. 交互式计算")
        print("3. 配置对比分析")
        print("4. 生成C代码")
        print("0. 退出")
        print()
        
        choice = input("请输入选择 (0-4): ").strip()
        
        if choice == "1":
            print()
            display_preset_results()
            
        elif choice == "2":
            print()
            interactive_calculator()
            
        elif choice == "3":
            print()
            presets = preset_configurations()
            configs = {name: info["factors"] for name, info in presets.items()}
            compare_configurations(configs)
            
        elif choice == "4":
            print()
            print("请先计算配置参数:")
            try:
                load = float(input("负载因子 (1.0-3.0): "))
                precision = float(input("精度因子 (1.0-4.0): "))
                response = float(input("响应因子 (0.5-2.0): "))
                application = float(input("应用因子 (1.0-2.5): "))
                
                result = calculate_startup_delay(load, precision, response, application)
                print("\n生成的C代码:")
                print(generate_c_code(result['DT1'], result['DT2A'], result['DT2B']))
                
            except ValueError:
                print("❌ 输入格式错误")
                
        elif choice == "0":
            print("👋 再见！")
            break
            
        else:
            print("❌ 无效选择，请重试")
            
        print("\n" + "="*50 + "\n")

if __name__ == "__main__":
    # 可以直接运行显示预设结果
    display_preset_results()
    
    # 或者运行交互式主程序
    # main()
