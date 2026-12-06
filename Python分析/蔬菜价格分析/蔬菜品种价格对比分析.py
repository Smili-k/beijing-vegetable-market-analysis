from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

DATA_DIR = Path(__file__).resolve().parents[2] / "数据文件"

# 1. 读取完整价格数据
file_path = (DATA_DIR / "python清洗结果/python蔬菜价格_完整价格数据.csv")

df = pd.read_csv(file_path, encoding="utf-8-sig")

# 2. 按蔬菜品种统计价格
vegetable_price = df.groupby("品种名称")["中间价(元/公斤)"].agg(
    ["mean", "median", "count"]
).reset_index()

# 3. 修改列名
vegetable_price.columns = [
    "品种名称",
    "平均中间价",
    "中位数中间价",
    "记录数量"
]

# 4. 按平均价格从高到低排序
vegetable_price = vegetable_price.sort_values("平均中间价",
    ascending=False
)

# 5. 查看价格最高的15种蔬菜
print("平均价格最高的15种蔬菜")
print(vegetable_price.head(15))

# 6. 查看价格最低的15种蔬菜
print("平均价格最低的15种蔬菜")
print(vegetable_price.tail(15))

# 7. 提取平均价格最高的15种蔬菜
top15 = vegetable_price.head(15).sort_values(
    "平均中间价",
    ascending=True
)

# 8. 设置中文字体
plt.rcParams["font.sans-serif"] = ["SimHei"]
plt.rcParams["axes.unicode_minus"] = False

# 9. 绘制横向柱状图
plt.figure(figsize=(10, 7))

bars = plt.barh(
    top15["品种名称"],
    top15["平均中间价"]
)

# 10. 显示具体价格
plt.bar_label(bars, fmt="%.2f", padding=3)

# 11. 设置图表标题和坐标轴
plt.xlabel("平均中间价（元/公斤）")
plt.ylabel("蔬菜品种")
plt.title("平均价格最高的15种蔬菜")

plt.tight_layout()

#12.计算每种蔬菜每日平均价格
daily_vegetable_price=df.groupby(["品种名称",'日期'])["中间价(元/公斤)"].mean().reset_index()
#13.按蔬菜品种统计波动情况
volatility=daily_vegetable_price.groupby('品种名称')["中间价(元/公斤)"].agg(["mean", "std",'min','max','count']).reset_index()
#14.计算价格波动幅度
volatility['价格波动幅度']=(volatility['max']-volatility['min'])
#15.计算变异系数
volatility['变异系数']=(volatility['std']/volatility['mean']*100)
#16.保留至少有30天记录的蔬菜
volatility=volatility[volatility['count']>=30].copy()
#17.按变异系数从高到低排序
volatility=volatility.sort_values("变异系数",ascending=False)
#18.查看波动最大的15种蔬菜
print("价格波动最大的15种蔬菜",volatility.head(15).round(2))
# 19. 提取价格波动最大的15种蔬菜
top15_volatility = volatility.head(15).sort_values(
    "变异系数",
    ascending=True
)

# 20. 绘制价格波动对比图
plt.figure(figsize=(10, 7))

bars = plt.barh(
    top15_volatility["品种名称"],
    top15_volatility["变异系数"]
)

# 21. 显示具体数值
plt.bar_label(bars, fmt="%.2f%%", padding=3)

# 22. 设置标题和坐标轴
plt.xlabel("变异系数")
plt.ylabel("蔬菜品种")
plt.title("价格波动最大的15种蔬菜")

plt.tight_layout()

# 23. 蔬菜价格稳定性分级

# 计算每种蔬菜的变异系数百分位排名
volatility["波动百分位"] = volatility["变异系数"].rank(
    pct=True
)

# 划分三个波动等级
volatility["波动等级"] = pd.cut(
    volatility["波动百分位"],
    bins=[0, 1/3, 2/3, 1],
    labels=["低波动", "中波动", "高波动"],
    include_lowest=True
)

# 24. 查看分级结果
print("蔬菜价格稳定性分级：")

print(
    volatility[
        ["品种名称", "变异系数", "波动等级"]
    ].head(20).round(2)
)

# 25. 统计各等级蔬菜数量
print("各波动等级蔬菜数量：")

print(volatility["波动等级"].value_counts())
plt.show()
