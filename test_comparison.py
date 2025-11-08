"""
EVSP-ALNS 对比测试脚本
=======================
对比不同充电策略和充电站容量的影响

使用方法:
    python test_comparison.py
"""

import pandas as pd
import matplotlib.pyplot as plt
from EVSPModel import EVSP
from ALNS import ALNS

print("=" * 80)
print("EVSP对比测试: 日间充电 vs 夜间充电")
print("=" * 80)
print()

# 读取数据
timetable = pd.read_excel('Data/T275_Ave.xlsx')
print(f"数据: {len(timetable)} 个班次任务\n")

# 定义测试场景
scenarios = [
    {
        'name': '夜间充电',
        'nightCharge': True,
        'stationCap': -1,
        'chargeProb': 0
    },
    {
        'name': '日间充电 (30分钟, 容量不限)',
        'nightCharge': False,
        'stationCap': -1,
        'chargeProb': 0.9
    },
    {
        'name': '日间充电 (30分钟, 14个充电桩)',
        'nightCharge': False,
        'stationCap': 14,
        'chargeProb': 0.9
    },
    {
        'name': '日间充电 (30分钟, 8个充电桩)',
        'nightCharge': False,
        'stationCap': 8,
        'chargeProb': 0.9
    }
]

results = []

# 运行所有场景
for i, scenario in enumerate(scenarios, 1):
    print("-" * 80)
    print(f"场景 {i}/{len(scenarios)}: {scenario['name']}")
    print("-" * 80)

    # 创建EVSP对象
    evsp = EVSP(
        timetable=timetable,
        stationCap=scenario['stationCap'],
        nightCharge=scenario['nightCharge']
    )
    evsp.setVehTypes()
    evsp.setCosts()
    evsp.setChargingFunc()
    evsp.createModel()

    # 求解
    alns = ALNS(
        evsp,
        chargeProb=scenario['chargeProb'],
        iterMax=10000,      # 为了快速对比，减少迭代次数
        printLog=False      # 不打印详细日志
    )

    print("求解中...")
    alns.solve()

    bestS = alns.bestSchedule

    # 统计车型
    vehicle_types = {1: 0, 2: 0, 3: 0}
    for duty in bestS.schedule:
        vehicle_types[duty.K] += 1

    # 保存结果
    result = {
        'scenario': scenario['name'],
        'cost': alns.bestCost,
        'vehicles': len(bestS.schedule),
        'charging_events': len(bestS.R),
        'type_A': vehicle_types[1],
        'type_B': vehicle_types[2],
        'type_C': vehicle_types[3],
        'time': alns.runTime,
        'alns': alns,
        'schedule': bestS
    }
    results.append(result)

    print(f"✓ 完成 - 成本: {result['cost']:.2f} CNY, 车辆: {result['vehicles']}辆, 时间: {result['time']:.2f}秒")
    print()

# 打印对比结果
print("=" * 80)
print("对比结果汇总")
print("=" * 80)
print()

print(f"{'场景':<40} {'成本(CNY)':<12} {'车辆数':<8} {'充电次数':<10} {'Type A':<8} {'Type B':<8} {'Type C':<8}")
print("-" * 110)

for result in results:
    print(f"{result['scenario']:<40} "
          f"{result['cost']:<12.2f} "
          f"{result['vehicles']:<8} "
          f"{result['charging_events']:<10} "
          f"{result['type_A']:<8} "
          f"{result['type_B']:<8} "
          f"{result['type_C']:<8}")

print()

# 计算成本节省
baseline_cost = results[0]['cost']  # 夜间充电作为基准
print("相对夜间充电的成本节省:")
for result in results[1:]:
    saving = baseline_cost - result['cost']
    saving_pct = (saving / baseline_cost) * 100
    print(f"  {result['scenario']}: {saving:.2f} CNY ({saving_pct:+.2f}%)")

print()

# 可视化对比
print("生成对比图表...")

# 1. 成本对比柱状图
fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# 成本对比
ax1 = axes[0, 0]
scenario_names = [r['scenario'] for r in results]
costs = [r['cost'] for r in results]
colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A']
ax1.bar(range(len(results)), costs, color=colors[:len(results)])
ax1.set_xticks(range(len(results)))
ax1.set_xticklabels([f"场景{i+1}" for i in range(len(results))], rotation=0)
ax1.set_ylabel('总成本 (CNY)', fontsize=12)
ax1.set_title('不同场景的总成本对比', fontsize=14, weight='bold')
ax1.grid(axis='y', alpha=0.3)

# 车型组成对比
ax2 = axes[0, 1]
x = range(len(results))
width = 0.25
ax2.bar([i-width for i in x], [r['type_A'] for r in results], width, label='Type A (100kWh)', color='#95E1D3')
ax2.bar(x, [r['type_B'] for r in results], width, label='Type B (170kWh)', color='#F38181')
ax2.bar([i+width for i in x], [r['type_C'] for r in results], width, label='Type C (256kWh)', color='#AA96DA')
ax2.set_xticks(x)
ax2.set_xticklabels([f"场景{i+1}" for i in range(len(results))])
ax2.set_ylabel('车辆数量', fontsize=12)
ax2.set_title('车队组成对比', fontsize=14, weight='bold')
ax2.legend()
ax2.grid(axis='y', alpha=0.3)

# 充电次数对比
ax3 = axes[1, 0]
charging_events = [r['charging_events'] for r in results]
ax3.bar(range(len(results)), charging_events, color=colors[:len(results)])
ax3.set_xticks(range(len(results)))
ax3.set_xticklabels([f"场景{i+1}" for i in range(len(results))])
ax3.set_ylabel('充电次数', fontsize=12)
ax3.set_title('日间充电次数对比', fontsize=14, weight='bold')
ax3.grid(axis='y', alpha=0.3)

# 车辆总数对比
ax4 = axes[1, 1]
vehicles = [r['vehicles'] for r in results]
ax4.bar(range(len(results)), vehicles, color=colors[:len(results)])
ax4.set_xticks(range(len(results)))
ax4.set_xticklabels([f"场景{i+1}" for i in range(len(results))])
ax4.set_ylabel('车辆总数', fontsize=12)
ax4.set_title('所需车辆数量对比', fontsize=14, weight='bold')
ax4.grid(axis='y', alpha=0.3)

plt.tight_layout()
plt.show()

print("✓ 完成")
print()

print("=" * 80)
print("测试结束")
print("=" * 80)
