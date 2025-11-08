"""
EVSP-ALNS 简化测试脚本
======================
使用默认参数快速求解EVSP问题

使用方法:
    python test_simple.py
"""

import pandas as pd
from EVSPModel import EVSP
from ALNS import ALNS

# 读取时刻表
print("读取数据...")
timetable = pd.read_excel('Data/T275_Ave.xlsx')
print(f"✓ 读取了 {len(timetable)} 个班次任务\n")

# 初始化EVSP对象（使用默认参数）
print("初始化EVSP模型...")
evsp = EVSP(timetable)
evsp.setVehTypes()       # 默认3种车型: 100, 170, 258 kWh
evsp.setCosts()          # 默认成本参数
evsp.setChargingFunc()   # 默认线性充电
evsp.createModel()
print("✓ 模型创建完成\n")

# 打印模型参数
evsp.printParams()
print()

# 创建ALNS求解器并求解
print("开始求解...\n")
print("=" * 60)
alns = ALNS(evsp)
alns.solve()
print("=" * 60)
print()

# 输出结果
bestS = alns.bestSchedule
print(f"总成本: {alns.bestCost:.2f} CNY")
print(f"车辆数: {len(bestS.schedule)} 辆")
print(f"充电次数: {len(bestS.R)} 次")
print(f"求解时间: {alns.runTime:.2f} 秒")
print()

# 可视化（可选，如果不需要可以注释掉）
print("生成可视化结果...")
alns.plotWeights()          # 权重变化
alns.plotEvaluation()       # 成本收敛
bestS.plotTimetable()       # 调度甘特图
bestS.costBar()             # 成本组成
bestS.chargerUsagePlot()    # 充电站使用
bestS.chargingPowerPlot()   # 充电功率
print("✓ 完成")
