"""
EVSP-ALNS 测试脚本
===================
这个脚本演示如何使用ALNS框架求解电动公交车调度问题(EVSP)

使用方法:
    python test.py

作者: 基于原项目创建的测试脚本
日期: 2025-11-08
"""

import pandas as pd
import os
import sys
from EVSPModel import EVSP
from ALNS import ALNS

# ============================================================================
# 配置参数区域 - 可以根据需要修改这些参数
# ============================================================================

# 数据文件路径
DATA_FILE = 'Data/T275_Ave.xlsx'  # 可选: T20.xlsx, T40.xlsx, T80.xlsx, T100.xlsx, T275_Ave.xlsx

# 运营参数
BATTERY_LB = 0.2        # 电池电量下限 (20%)
STATION_CAP = 14        # 充电站容量（充电桩数量）, -1表示不限制
DELTA = 10              # 时间间隔（分钟）
U = 3                   # 固定充电时长 = DELTA * U = 30分钟
LINE_CHANGE = True      # 是否允许换线
NIGHT_CHARGE = False    # 是否仅夜间充电模式

# 车辆类型参数
VEHICLE_TYPES = {
    1: 100,   # Type A: 100 kWh
    2: 170,   # Type B: 170 kWh
    3: 258    # Type C: 258 kWh
}

# 成本参数
VEHICLE_COSTS = {
    1: 804.70,    # Type A 日折旧成本 (CNY/天)
    2: 907.56,    # Type B
    3: 1039.14    # Type C
}
ELECTRICITY_COST = 0.6414  # 电价 (CNY/kWh)
TIME_COST = 0.5            # 时间成本 (CNY/分钟)

# 充电函数类型
CHARGING_FUNC_TYPE = 'linear'  # 'linear' 或 'piecewise'
CHARGING_RATE = {1: 1, 2: 1, 3: 1}  # 线性充电速率 (kWh/min)

# ALNS算法参数
ITER_MAX = 15000          # 最大迭代次数
N_MAX = 10                # 每次移除的最大任务数
N_MIN = 1                 # 每次移除的最小任务数
T0 = 100                  # 模拟退火初始温度
ALPHA = 0.9997            # 温度冷却率
R = 0.5                   # 权重更新反应因子
ENE_PENALTY = 700         # 能量约束违反罚值
CAP_PENALTY = 700         # 容量约束违反罚值
CHARGE_PROB = 0.9         # 随机插入时插入充电的概率
SEG_LENGTH = 100          # 权重更新段长度
TERMINATE = True          # 是否启用早停
TERMINATE_LENGTH = 2000   # 早停检查长度
PRINT_LOG = True          # 是否打印求解日志

# 是否生成可视化结果
PLOT_RESULTS = True

# ============================================================================
# 主程序
# ============================================================================

def main():
    """主函数：求解EVSP问题"""

    print("=" * 80)
    print("电动公交车调度问题 (EVSP) - ALNS求解器")
    print("=" * 80)
    print()

    # 检查数据文件是否存在
    if not os.path.exists(DATA_FILE):
        print(f"错误: 找不到数据文件 '{DATA_FILE}'")
        print("请确保数据文件在正确的路径下")
        sys.exit(1)

    # ========================================================================
    # 步骤 1: 读取时刻表数据
    # ========================================================================
    print("步骤 1/5: 读取时刻表数据...")
    print(f"  数据文件: {DATA_FILE}")

    try:
        timetable = pd.read_excel(DATA_FILE)
        print(f"  成功读取 {len(timetable)} 个班次任务")
        print(f"  数据列: {list(timetable.columns)}")
        print()
    except Exception as e:
        print(f"错误: 无法读取数据文件 - {e}")
        sys.exit(1)

    # ========================================================================
    # 步骤 2: 初始化EVSP对象并设置参数
    # ========================================================================
    print("步骤 2/5: 初始化EVSP模型...")

    # 创建EVSP对象
    evsp = EVSP(
        timetable=timetable,
        batteryLB=BATTERY_LB,
        stationCap=STATION_CAP,
        delta=DELTA,
        U=U,
        lineChange=LINE_CHANGE,
        nightCharge=NIGHT_CHARGE
    )
    print("  ✓ EVSP对象创建成功")

    # 设置车辆类型
    evsp.setVehTypes(E_k=VEHICLE_TYPES)
    print(f"  ✓ 设置车辆类型: {len(VEHICLE_TYPES)} 种")

    # 设置成本参数
    evsp.setCosts(
        calVehCost=True,
        calElecCost=True,
        calTimeCost=True,
        c_k=VEHICLE_COSTS,
        c_e=ELECTRICITY_COST,
        c_t=TIME_COST
    )
    print("  ✓ 设置成本参数")

    # 设置充电函数
    evsp.setChargingFunc(
        chargingFuncType=CHARGING_FUNC_TYPE,
        chargingRate=CHARGING_RATE
    )
    print(f"  ✓ 设置充电函数: {CHARGING_FUNC_TYPE}")

    # 创建模型（生成网络图）
    evsp.createModel()
    print("  ✓ 网络模型创建成功")
    print()

    # 打印模型参数
    print("-" * 80)
    evsp.printParams()
    print("-" * 80)
    print()

    # ========================================================================
    # 步骤 3: 创建ALNS求解器
    # ========================================================================
    print("步骤 3/5: 创建ALNS求解器...")

    alns = ALNS(
        evsp=evsp,
        iterMax=ITER_MAX,
        nMax=N_MAX,
        nMin=N_MIN,
        T0=T0,
        alpha=ALPHA,
        r=R,
        enePenalty=ENE_PENALTY,
        capPenalty=CAP_PENALTY,
        chargeProb=CHARGE_PROB,
        segLength=SEG_LENGTH,
        terminate=TERMINATE,
        terminateLength=TERMINATE_LENGTH,
        printLog=PRINT_LOG
    )
    print("  ✓ ALNS求解器创建成功")
    print()

    # ========================================================================
    # 步骤 4: 求解问题
    # ========================================================================
    print("步骤 4/5: 开始求解...")
    print("=" * 80)

    alns.solve()

    print("=" * 80)
    print()

    # ========================================================================
    # 步骤 5: 输出和可视化结果
    # ========================================================================
    print("步骤 5/5: 结果分析...")
    print()

    # 获取最优解
    bestSchedule = alns.bestSchedule
    bestCost = alns.bestCost

    # 打印详细结果
    print("-" * 80)
    print("求解结果摘要")
    print("-" * 80)
    print(f"总成本: {bestCost:.2f} CNY")
    print(f"车辆数量: {len(bestSchedule.schedule)} 辆")
    print(f"充电次数: {len(bestSchedule.R)} 次")
    print(f"求解时间: {alns.runTime:.2f} 秒")
    print(f"实际迭代次数: {alns.totalIter}")
    print()

    # 成本分解
    bestSchedule.calCost()
    print("-" * 80)
    print("成本组成")
    print("-" * 80)
    print(f"车辆成本: {bestSchedule.vehicleCost:.2f} CNY ({bestSchedule.vehicleCost/bestCost*100:.1f}%)")
    print(f"电费: {bestSchedule.chargingCost:.2f} CNY ({bestSchedule.chargingCost/bestCost*100:.1f}%)")
    print(f"时间成本: {bestSchedule.timeCost:.2f} CNY ({bestSchedule.timeCost/bestCost*100:.1f}%)")
    print()

    # 车型统计
    vehicle_type_count = {k: 0 for k in VEHICLE_TYPES.keys()}
    for duty in bestSchedule.schedule:
        vehicle_type_count[duty.K] += 1

    print("-" * 80)
    print("车队组成")
    print("-" * 80)
    for veh_type, count in vehicle_type_count.items():
        capacity = VEHICLE_TYPES[veh_type]
        percentage = count / len(bestSchedule.schedule) * 100
        print(f"Type {veh_type} ({capacity} kWh): {count} 辆 ({percentage:.1f}%)")
    print()

    # 可行性检查
    energy_feasible = bestSchedule.checkEnergyFeasibility()
    capacity_feasible = bestSchedule.checkCapacityFeasibility()

    print("-" * 80)
    print("可行性检查")
    print("-" * 80)
    print(f"能量约束: {'✓ 满足' if energy_feasible else '✗ 违反'}")
    print(f"容量约束: {'✓ 满足' if capacity_feasible else '✗ 违反'}")
    print()

    # 生成可视化
    if PLOT_RESULTS:
        print("-" * 80)
        print("生成可视化结果...")
        print("-" * 80)

        try:
            print("  1. 操作符权重变化图...")
            alns.plotWeights()
            print("     ✓ 完成")

            print("  2. 成本收敛曲线...")
            alns.plotEvaluation()
            print("     ✓ 完成")

            print("  3. 调度甘特图...")
            bestSchedule.plotTimetable()
            print("     ✓ 完成")

            print("  4. 成本组成柱状图...")
            bestSchedule.costBar()
            print("     ✓ 完成")

            print("  5. 充电站使用率...")
            bestSchedule.chargerUsagePlot()
            print("     ✓ 完成")

            print("  6. 充电功率变化...")
            bestSchedule.chargingPowerPlot()
            print("     ✓ 完成")

        except Exception as e:
            print(f"  警告: 可视化过程中出现错误 - {e}")
            print("  (这可能是由于matplotlib配置问题，不影响求解结果)")

        print()

    # ========================================================================
    # 完成
    # ========================================================================
    print("=" * 80)
    print("求解完成！")
    print("=" * 80)
    print()
    print("提示:")
    print("  - 如需调整参数，请修改脚本开头的配置区域")
    print("  - 如需更换数据集，请修改 DATA_FILE 变量")
    print("  - 如需关闭可视化，请设置 PLOT_RESULTS = False")
    print()

    return alns, bestSchedule


if __name__ == "__main__":
    try:
        alns, bestSchedule = main()
    except KeyboardInterrupt:
        print("\n\n用户中断执行")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
