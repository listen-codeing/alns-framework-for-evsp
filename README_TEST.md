# 测试脚本使用指南

本目录包含三个测试脚本，帮助你快速使用ALNS框架求解EVSP问题。

## 📋 脚本说明

### 1. `test_simple.py` - 快速开始 ⚡

**适合人群**: 初次使用，想快速看到结果

**功能**:
- 使用默认参数求解
- 最简单的使用方式
- 自动生成所有可视化结果

**使用方法**:
```bash
python test_simple.py
```

**运行时间**: 约 40-60 秒

---

### 2. `test.py` - 完整功能 🔧

**适合人群**: 需要自定义参数

**功能**:
- 详细的参数配置
- 完整的结果输出
- 可行性检查
- 车队组成分析

**使用方法**:
```bash
python test.py
```

**可配置参数** (在脚本开头修改):

#### 数据参数
```python
DATA_FILE = 'Data/T275_Ave.xlsx'  # 可选: T20, T40, T80, T100, T275_Ave
```

#### 运营参数
```python
BATTERY_LB = 0.2        # 电池下限 (20%)
STATION_CAP = 14        # 充电桩数量 (-1表示无限制)
DELTA = 10              # 时间间隔 (分钟)
U = 3                   # 充电时长 = 30分钟
LINE_CHANGE = True      # 是否允许换线
NIGHT_CHARGE = False    # 是否仅夜间充电
```

#### 车辆类型
```python
VEHICLE_TYPES = {
    1: 100,   # Type A: 100 kWh
    2: 170,   # Type B: 170 kWh
    3: 258    # Type C: 258 kWh
}
```

#### ALNS算法参数
```python
ITER_MAX = 15000        # 最大迭代次数
N_MAX = 10              # 每次移除任务数上限
T0 = 100                # 初始温度
ALPHA = 0.9997          # 冷却率
CHARGE_PROB = 0.9       # 充电插入概率
```

---

### 3. `test_comparison.py` - 场景对比 📊

**适合人群**: 需要对比不同策略效果

**功能**:
- 对比夜间充电 vs 日间充电
- 对比不同充电站容量的影响
- 生成对比图表
- 计算成本节省

**使用方法**:
```bash
python test_comparison.py
```

**对比场景**:
1. 夜间充电 (基准)
2. 日间充电 + 无容量限制
3. 日间充电 + 14个充电桩
4. 日间充电 + 8个充电桩

**运行时间**: 约 2-3 分钟 (运行4个场景)

---

## 📊 输出结果说明

### 控制台输出

所有脚本都会输出：
- 总成本 (CNY)
- 车辆数量
- 充电次数
- 求解时间
- 车队组成 (各车型数量)

### 可视化图表

运行后会显示以下图表：

1. **操作符权重变化图** (`alns.plotWeights()`)
   - 显示ALNS算法中各操作符权重的动态调整
   - 帮助理解算法的自适应过程

2. **成本收敛曲线** (`alns.plotEvaluation()`)
   - 显示迭代过程中成本的变化
   - 蓝线: 当前解成本
   - 橙线: 最优解成本

3. **调度甘特图** (`bestSchedule.plotTimetable()`)
   - 显示每辆车的任务分配和充电安排
   - 灰色: 服务任务
   - 绿色: 充电事件

4. **成本组成柱状图** (`bestSchedule.costBar()`)
   - 车辆成本
   - 电费
   - 时间成本

5. **充电站使用率** (`bestSchedule.chargerUsagePlot()`)
   - 显示充电站在不同时段的车辆数量

6. **充电功率变化** (`bestSchedule.chargingPowerPlot()`)
   - 显示充电站的总功率需求

---

## 🔍 常见问题

### Q1: 如何使用自己的数据？

**方法1**: 替换现有数据文件
- 将你的Excel文件放入 `Data/` 目录
- 确保包含以下列: `ID`, `Route`, `StartTime`, `StartTimeMin`, `TravelTimeMin`, `Consumption`
- 修改脚本中的 `DATA_FILE` 变量

**方法2**: 在代码中直接读取
```python
timetable = pd.read_excel('your_data.xlsx')
```

### Q2: 如何修改车辆类型？

在 `test.py` 中修改:
```python
VEHICLE_TYPES = {
    1: 150,   # 修改容量
    2: 200,
    # 3: 258  # 可以注释掉不需要的类型
}

# 同时需要修改对应的成本
VEHICLE_COSTS = {
    1: 850.0,
    2: 950.0,
}
```

### Q3: 如何加快求解速度？

减少迭代次数:
```python
ITER_MAX = 5000         # 从15000减少到5000
TERMINATE_LENGTH = 1000 # 从2000减少到1000
```

或关闭可视化:
```python
PLOT_RESULTS = False
```

### Q4: 如何只夜间充电？

```python
NIGHT_CHARGE = True
CHARGE_PROB = 0
```

### Q5: 出现"找不到模块"错误怎么办？

确保你在项目根目录下运行:
```bash
cd /path/to/alns-framework-for-evsp
python test.py
```

或者将项目路径添加到Python路径:
```python
import sys
sys.path.append('/path/to/alns-framework-for-evsp')
```

---

## 📈 结果解读示例

```
求解结果摘要
--------------------------------------------------------------------------------
总成本: 50104.30 CNY
车辆数量: 38 辆
充电次数: 63 次
求解时间: 40.22 秒
实际迭代次数: 6700
```

**解读**:
- **总成本 50104.30 CNY**: 一天的运营总成本
- **38辆车**: 完成所有班次任务需要的车辆数
- **63次充电**: 日间充电事件总数
- **6700次迭代**: 算法在2000次无改进后提前终止（比15000次少）

```
车队组成
--------------------------------------------------------------------------------
Type 1 (100 kWh): 30 辆 (78.9%)
Type 2 (170 kWh): 8 辆 (21.1%)
Type 3 (256 kWh): 0 辆 (0.0%)
```

**解读**:
- 主要使用小容量车型（Type 1）
- 说明日间充电策略能有效支持小容量车
- 降低了车辆购置成本

---

## 🚀 下一步

1. **探索参数影响**: 修改 `test.py` 中的参数，观察结果变化
2. **对比分析**: 运行 `test_comparison.py` 了解不同策略的效果
3. **查看原代码**: 理解ALNS算法实现细节
4. **阅读论文**: https://doi.org/10.1016/j.trd.2023.103724

---

## 📝 引用

如果使用本项目，请引用:

```bibtex
@article{chen2023cost,
  title={Cost-effective electric bus resource assignment based on optimized charging and decision robustness},
  author={Chen, Qiuzi and Niu, Chenming and Tu, Ran and Li, Tiezhu and Wang, An and He, Dengbo},
  journal={Transportation Research Part D: Transport and Environment},
  volume={118},
  pages={103724},
  year={2023},
  publisher={Elsevier}
}
```

---

## 💡 提示

- 第一次运行建议使用 `test_simple.py`
- 需要调参时使用 `test.py`
- 需要对比时使用 `test_comparison.py`
- 所有脚本都可以根据需要修改
