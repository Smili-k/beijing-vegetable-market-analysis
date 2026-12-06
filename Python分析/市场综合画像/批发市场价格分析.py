from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt


DATA_DIR = Path(__file__).resolve().parents[2] / "数据文件"

#1. 读取完整价格记录
file_path=(DATA_DIR / "python清洗结果/python蔬菜价格_完整价格数据.csv")
df=pd.read_csv(file_path,encoding="utf-8-sig")

#2.按批发市场统计价格
market_price=df.groupby('批发市场id').agg(记录数量=('批发市场id','count'),蔬菜品种数量=("品种名称", "nunique"),
    平均最高价=("最高价(元/公斤)", "mean"),
    平均最低价=("最低价(元/公斤)", "mean"),
    平均中间价=("中间价(元/公斤)", "mean")).reset_index()

#3.按平均中间价从高到低排序
market_price=market_price.sort_values("平均中间价",
    ascending=False)

#4.查看结果
print("批发市场价格统计",market_price.head(15).round(2))
print("参与统计的批发市场数量",len(market_price))

# 5. 按平均中间价从低到高排序
market_plot = market_price.sort_values(
    "平均中间价",
    ascending=True
)

# 6. 设置中文字体
plt.rcParams["font.sans-serif"] = ["SimHei"]
plt.rcParams["axes.unicode_minus"] = False

# 7. 绘制横向柱状图
plt.figure(figsize=(10, 6))

bars = plt.barh(
    market_plot["批发市场id"].astype(str),
    market_plot["平均中间价"]
)

# 8. 显示价格数值
plt.bar_label(bars, fmt="%.2f", padding=3)

# 9. 设置图表信息
plt.xlabel("平均中间价（元/公斤）")
plt.ylabel("批发市场ID")
plt.title("不同批发市场平均价格对比")

plt.tight_layout()


#10.每个市场每种蔬菜的平均价格
market_vegetable=df.groupby(["批发市场id","品种名称"]).agg(平均中间价=('中间价(元/公斤)',"mean"),记录数量=('中间价(元/公斤)','count')).reset_index()
#11.筛选掉记录数小于10的
market_vegetable=market_vegetable[(market_vegetable["记录数量"]>=10)]
#12.统计每种蔬菜在不同市场的价格差异
market_diff=market_vegetable.groupby("品种名称").agg(市场数量=("批发市场id", "nunique"),
    最高市场均价=("平均中间价", "max"),
    最低市场均价=("平均中间价", "min")).reset_index()
#13.计算市场价格差
market_diff["价格差"]=market_diff["最高市场均价"]-market_diff["最低市场均价"]
#14.只保留至少在两个市场有记录的蔬菜
market_diff = market_diff[
    market_diff["市场数量"] >= 2
]
# 15. 按价格差从大到小排序,并查看最大的15种蔬菜
print(market_diff.sort_values("价格差",ascending=False).head(15))

#16. 找出每种蔬菜价格最高的市场
highest_market = market_vegetable.loc[
    market_vegetable.groupby("品种名称")["平均中间价"].idxmax(),
    ["品种名称", "批发市场id", "平均中间价"]
].rename(columns={
    "批发市场id": "最高价市场ID",
    "平均中间价": "最高市场均价"
})

#17.找出每种蔬菜价格最低的市场
lowest_market = market_vegetable.loc[
    market_vegetable.groupby("品种名称")["平均中间价"].idxmin(),
    ["品种名称", "批发市场id", "平均中间价"]
].rename(columns={
    "批发市场id": "最低价市场ID",
    "平均中间价": "最低市场均价"
})

#18.合并
# 19. 合并最高价和最低价市场信息
market_compare = market_diff.merge(
    highest_market[["品种名称", "最高价市场ID"]],
    on="品种名称"
).merge(
    lowest_market[["品种名称", "最低价市场ID"]],
    on="品种名称"
)
#19.查看价格差异最大的15种蔬菜
market_compare = market_compare.sort_values(
    "价格差",
    ascending=False
)
print("价格差异最大的15种蔬菜",
    market_compare[
        [
            "品种名称",
            "最高价市场ID",
            "最高市场均价",
            "最低价市场ID",
            "最低市场均价",
            "价格差"
        ]
    ].head(15).round(2)
)

# 20. 提取价格差异最大的15种蔬菜
market_plot = market_compare.sort_values(
    "价格差",
    ascending=False
).head(15)

market_plot = market_plot.sort_values(
    "价格差",
    ascending=True
)

# 21. 绘制横向柱状图
plt.figure(figsize=(11, 7))

bars = plt.barh(
    market_plot["品种名称"],
    market_plot["价格差"]
)

# 22. 显示具体价格差
plt.bar_label(bars, fmt="%.2f", padding=3)

# 23. 设置标题和坐标轴
plt.xlabel("价格差（元/公斤）")
plt.ylabel("蔬菜品种")
plt.title("不同批发市场蔬菜价格差异排名（前15名）")

plt.tight_layout()


#24.统计品种覆盖率
# 23. 读取Python清洗后的数据

df_coverage = pd.read_csv(
    (DATA_DIR / "python清洗结果/python蔬菜价格_清洗后.csv"),
    encoding="utf-8-sig"
)

# 24. 统计各批发市场蔬菜品种数量

market_coverage = df_coverage.groupby("批发市场id").agg(
    蔬菜品种数量=("品种名称", "nunique"),
    记录数量=("品种名称", "count")
).reset_index()

# 25. 计算全部蔬菜品种数量

total_vegetables = df_coverage["品种名称"].nunique()

# 26. 计算品种覆盖率

market_coverage["品种覆盖率(%)"] = (
    market_coverage["蔬菜品种数量"]
    / total_vegetables * 100
)

# 27. 排序

market_coverage = market_coverage.sort_values(
    "蔬菜品种数量",
    ascending=False
)

print(market_coverage.round(2))
print("全部蔬菜品种数量：", total_vegetables)

# 28. 提取蔬菜品种数量最多的15个市场

top15_market = market_coverage.head(15).sort_values(
    "蔬菜品种数量",
    ascending=True
)

# 29. 绘制横向柱状图

plt.figure(figsize=(10, 7))

bars = plt.barh(
    top15_market["批发市场id"].astype(str),
    top15_market["蔬菜品种数量"]
)

# 30. 显示具体数量

plt.bar_label(bars, padding=3)

# 31. 设置标题和坐标轴

plt.xlabel("蔬菜品种数量")
plt.ylabel("批发市场ID")
plt.title("蔬菜品种覆盖数量最多的15个批发市场")

plt.tight_layout()
plt.show()
