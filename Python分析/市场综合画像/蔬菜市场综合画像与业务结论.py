from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt


DATA_DIR = Path(__file__).resolve().parents[2] / "数据文件"

# 1. 读取清洗后的数据
clean_path = (DATA_DIR / "python清洗结果/python蔬菜价格_清洗后.csv")

df_clean = pd.read_csv(
    clean_path,
    encoding="utf-8-sig"
)

# 2. 读取完整价格数据
complete_path = (DATA_DIR / "python清洗结果/python蔬菜价格_完整价格数据.csv")

df_price = pd.read_csv(
    complete_path,
    encoding="utf-8-sig"
)

# 3. 转换日期
df_clean["日期"] = pd.to_datetime(df_clean["日期"])

df_price["日期"] = pd.to_datetime(df_price["日期"])

# 4. 市场整体基本情况

print("========== 市场整体基本情况 ==========")

print("清洗后数据记录数：", len(df_clean))

print("完整价格数据记录数：", len(df_price))

print("批发市场数量：",
      df_clean["批发市场id"].nunique())

print("蔬菜品种数量：",
      df_clean["品种名称"].nunique())

print("数据开始日期：",
      df_clean["日期"].min())

print("数据结束日期：",
      df_clean["日期"].max())
# 5. 市场整体价格描述性统计

price_columns = [
    "最高价(元/公斤)",
    "最低价(元/公斤)",
    "中间价(元/公斤)"
]

# 统计价格指标
price_summary = df_price[price_columns].describe().T

print("========== 市场整体价格统计 ==========")

print(price_summary.round(2))
# 6. 统计不同蔬菜品种的价格
vegetable_summary=df_price.groupby("品种名称").agg(
    平均中间价=('中间价(元/公斤)','mean'),
    中位数中间价=('中间价(元/公斤)','median'),
    记录数量=('中间价(元/公斤)','count')
).reset_index()
#7.按平均中间价从高到低排序
vegetable_summary=vegetable_summary.sort_values(["平均中间价"],ascending=False)
# 8. 查看平均价格最高的10种蔬菜
print("========== 平均价格最高的10种蔬菜 ==========")
print(vegetable_summary.head(10).round(2))
# 9. 查看平均价格最低的10种蔬菜

print("========== 平均价格最低的10种蔬菜 ==========")
print(vegetable_summary.tail(10).round(2))

#10.提取平均价格最高的10种蔬菜
top10=vegetable_summary.head(10).sort_values("平均中间价",ascending=True)
#11.提取平均价格最低的十种蔬菜
bottom10=vegetable_summary.tail(10).sort_values("平均中间价",ascending=True)
#12.设置中文字体
plt.rcParams["font.sans-serif"] = ["SimHei"]
plt.rcParams["axes.unicode_minus"] = False
#13.创建两个并排图表
fig,axes=plt.subplots(1,2,figsize=(15,7))
#14.绘制高价蔬菜
bars1=axes[0].barh(
    top10["品种名称"],
    top10['平均中间价']
)
axes[0].bar_label(
    bars1,fmt="%.2f",padding=3
)
axes[0].set_title('平均价格最高的10种蔬菜')
axes[0].set_xlabel('平均中间价(元/公斤)')
#15.绘制低价蔬菜
bars2=axes[1].barh(
    bottom10['品种名称'],
    bottom10['平均中间价']
)
axes[1].bar_label(
    bars2,fmt="%.2f",padding=3
)
axes[1].set_title('平均价格最低的10种蔬菜')
axes[1].set_xlabel('平均中间价(元/公斤)')



#16.计算每种蔬菜每日平均中间价
daily_vegetable_price=df_price.groupby(["品种名称",'日期'])["中间价(元/公斤)"].mean().reset_index()
daily_vegetable_price=daily_vegetable_price.rename(columns={"中间价(元/公斤)":"每日平均中间价"})
#17.统计每种蔬菜的价格波动指标
volatility_summary=daily_vegetable_price.groupby("品种名称").agg(
    平均价格=("每日平均中间价","mean"),
    价格标准差=("每日平均中间价","std"),
    统计天数=("每日平均中间价","count")
).reset_index()
#17.计算价格变异系数
volatility_summary["变异系数"]=(volatility_summary["价格标准差"]/volatility_summary['平均价格']*100).round(2)
#18.按变异系数从高到低排序
volatility_summary=volatility_summary.sort_values("变异系数",ascending=False)
#19.划分价格波动等级
volatility_summary["波动等级"]=pd.qcut(
    volatility_summary["变异系数"].rank(method='first'),
    q=3,
    labels=["低波动",'中波动','高波动']
)
#20.查看价格波动最大的10种蔬菜

print("========== 价格波动最大的10种蔬菜 ==========")
print(volatility_summary.head(10).round(2))

# 21. 统计不同波动等级的蔬菜数量

print("========== 各波动等级蔬菜数量 ==========")

print(
    volatility_summary["波动等级"]
    .value_counts()
    .reindex(["低波动", "中波动", "高波动"])
)

#22.提取价格波动最大的10种蔬菜
top10_volatility=volatility_summary.head(10).copy()
print("价格波动最大的10种蔬菜",top10_volatility)
#23.绘制价格波动排行榜
plot_data=top10_volatility.sort_values(
    "变异系数",ascending=True
)
plt.figure(figsize=(12,7))
bars = plt.barh(
    plot_data["品种名称"],
    plot_data["变异系数"]
)

# 添加数值标签
for bar in bars:
    value = bar.get_width()

    plt.text(
        value + 0.5,
        bar.get_y() + bar.get_height() / 2,
        f"{value:.2f}%",
        va="center"
    )

plt.title("蔬菜价格波动程度TOP10")
plt.xlabel("价格变异系数")
plt.ylabel("蔬菜品种")
# 24. 批发市场价格差异分析
market_summary=df_price.groupby("批发市场id").agg(
    平均中间价=("中间价(元/公斤)","mean"),
    中间价中位数=("中间价(元/公斤)",'median'),
    价格记录数=("中间价(元/公斤)",'count'),
    蔬菜品种数=("品种名称","nunique")
).reset_index()
#25.按平均价格从高到低排序
market_summary=market_summary.sort_values("平均中间价",ascending=False)
# 26. 输出市场价格统计结果

print("========== 各批发市场价格统计 ==========")
print(market_summary.round(2))
print("批发市场数",len(market_summary))
#27. 提取市场平均价格排名数据
polt_market=market_summary.sort_values(
    "平均中间价",ascending=True
)
#28.绘制批发市场价格排名图
plt.figure(figsize=(12,7))
bars = plt.barh(
    polt_market["批发市场id"].astype(str),
    polt_market["平均中间价"]
)
#添加数值标签
for bar in bars:
    value = bar.get_width()
    plt.text(
        value + 0.5,
        bar.get_y() + bar.get_height() / 2,
        f"{value:.2f}",
        va="center"
    )
plt.title("15个批发市场平均价格对比")
plt.xlabel("平均中间价（元/公斤）")
plt.ylabel("批发市场ID")

# 29. 计算同一种蔬菜在不同市场的价格
# 先计算每个市场、每种蔬菜每天的平均中间价
daily_market_price = (
    df_price.groupby(["品种名称", "批发市场id", "日期"])
    ["中间价(元/公斤)"]
    .mean()
    .reset_index(name="当日平均中间价")
)

# 再计算每个市场、每种蔬菜在整个统计期间的平均价格
market_vegetable_price = (
    daily_market_price.groupby(["品种名称", "批发市场id"])
    .agg(
        平均中间价=("当日平均中间价", "mean"),
        统计天数=("日期", "nunique")
    )
    .reset_index()
)

# 30. 统计每种蔬菜覆盖的批发市场数量

vegetable_market_count = (
    market_vegetable_price.groupby("品种名称")["批发市场id"]
    .nunique()
    .sort_values(ascending=False)
)

print("========== 蔬菜市场覆盖情况 ==========")
print(vegetable_market_count.head(15))

# 31. 提取市场覆盖范围最广的蔬菜

best_vegetable = vegetable_market_count.index[0]

best_vegetable_data = (
    market_vegetable_price[
        market_vegetable_price["品种名称"] == best_vegetable
    ]
    .sort_values("平均中间价")
)

print("========== 跨市场价格对比 ==========")
print("对比蔬菜：", best_vegetable)
print(best_vegetable_data.round(2))

# 32. 绘制同一种蔬菜在不同市场的价格对比

plt.figure(figsize=(12, 7))

bars = plt.barh(
    best_vegetable_data["批发市场id"].astype(str),
    best_vegetable_data["平均中间价"]
)

# 添加价格标签
for bar in bars:
    value = bar.get_width()

    plt.text(
        value + 0.05,
        bar.get_y() + bar.get_height() / 2,
        f"{value:.2f}",
        va="center"
    )

plt.title(f"{best_vegetable}在不同批发市场的平均价格对比")
plt.xlabel("平均中间价（元/公斤）")
plt.ylabel("批发市场ID")

# 33. 计算市场间价格差距

max_price = best_vegetable_data["平均中间价"].max()
min_price = best_vegetable_data["平均中间价"].min()

price_difference = max_price - min_price

price_difference_rate = (
    price_difference / min_price * 100
)

print("========== 市场价格差距分析 ==========")

print("分析蔬菜：", best_vegetable)
print("最高市场价格：", round(max_price, 2))
print("最低市场价格：", round(min_price, 2))
print("价格差距：", round(price_difference, 2))
print("相对价差：", round(price_difference_rate, 2), "%")

# 34. 找出价格最高和最低的市场

cheapest_market = best_vegetable_data.iloc[0]
most_expensive_market = best_vegetable_data.iloc[-1]

print("最便宜的市场：")
print(cheapest_market)

print("最贵的市场：")
print(most_expensive_market)
# 35. 提取蔬菜上市量数据

# 自动识别上市量字段，避免列名末尾空格造成报错
volume_col = next(
    col for col in df_clean.columns
    if "上市量" in str(col)
)

df_supply = df_clean[
    ["批发市场id", "日期", "品种名称", volume_col]
].copy()

# 转换数据类型
df_supply[volume_col] = pd.to_numeric(
    df_supply[volume_col],
    errors="coerce"
)

df_supply["日期"] = pd.to_datetime(
    df_supply["日期"],
    errors="coerce"
)

# 检查上市量数据质量
print("========== 上市量数据质量检查 ==========")

print("上市量缺失数量：", df_supply[volume_col].isna().sum())

print("上市量为0的数量：", (df_supply[volume_col] == 0).sum())

print("上市量小于0的数量：", (df_supply[volume_col] < 0).sum())

# 36. 筛选有效上市量数据

df_supply_valid = df_supply.dropna(
    subset=[volume_col, "日期"]
)

df_supply_valid = df_supply_valid[
    df_supply_valid[volume_col] >= 0
]

# 计算每个市场每天的总上市量
market_daily_supply = (
    df_supply_valid.groupby(["批发市场id", "日期"])[volume_col]
    .sum()
    .reset_index(name="当日上市总量")
)

# 统计各市场供应能力
market_supply_summary = (
    market_daily_supply.groupby("批发市场id")
    .agg(
        累计上市量=("当日上市总量", "sum"),
        日均上市量=("当日上市总量", "mean"),
        统计天数=("日期", "nunique")
    )
)

# 统计各市场有上市量的蔬菜品种数量
market_variety_count = (
    df_supply_valid[df_supply_valid[volume_col] > 0]
    .groupby("批发市场id")["品种名称"]
    .nunique()
    .rename("蔬菜品种数量")
)

market_supply_summary = (
    market_supply_summary
    .join(market_variety_count)
    .fillna({"蔬菜品种数量": 0})
    .reset_index()
)

# 按日均上市量排序
market_supply_summary = market_supply_summary.sort_values(
    "日均上市量",
    ascending=False
)

print("========== 批发市场供应能力排名 ==========")
print(market_supply_summary.round(2))

print("批发市场数量：", len(market_supply_summary))

# 37. 提取日均上市量排名
plot_supply=market_supply_summary.sort_values(
    "日均上市量",
    ascending=True
)
# 38. 绘制批发市场日均上市量排名
plt.figure(figsize=(12,7))
bars = plt.barh(
    plot_supply["批发市场id"].astype(str),
    plot_supply["日均上市量"]
)
#添加数值标签
for bar in bars:
    value = bar.get_width()
    plt.text(
        value+plot_supply["日均上市量"].max()*0.01,
        bar.get_y() + bar.get_height() / 2,
        f"{value:.0f}",
        va="center"
    )
plt.title("15个批发市场日均上市量排名")
plt.xlabel("日均上市量（公斤）")
plt.ylabel("批发市场ID")

#39.分析市场供应能力
max_supply_market=market_supply_summary.iloc[0]
min_supply_market=market_supply_summary.iloc[-1]
print("========== 市场供应能力分析 ==========")

print("供应能力最强的市场：")
print(max_supply_market)

print("供应能力最弱的市场：")
print(min_supply_market)
print("日均上市量差距",round(max_supply_market["日均上市量"]-min_supply_market["日均上市量"],2))

# 40. 统计各市场不同蔬菜的累计上市量
market_vegetable_supply = (
    df_supply_valid[df_supply_valid[volume_col] > 0].groupby(
        ["批发市场id","品种名称"]
    )[volume_col].sum().reset_index()

)
market_vegetable_supply.rename(
    columns={volume_col:"累计上市量"},
    inplace=True
)
print("市场蔬菜供应结构",market_vegetable_supply.head(10))

#41.提取供应能力最强的市场
top_market_id=max_supply_market["批发市场id"]
top_market_data=market_vegetable_supply[
    market_vegetable_supply["批发市场id"] == top_market_id
].copy()

# 按累计上市量排序
top_market_data = top_market_data.sort_values(
    "累计上市量",
    ascending=False
)

# 计算各蔬菜供应占比
total_volume = top_market_data["累计上市量"].sum()

top_market_data["供应占比(%)"] = (
    top_market_data["累计上市量"] / total_volume * 100
).round(2)

print("========== 最大供应市场的蔬菜结构 ==========")
print(top_market_data.head(15))

# 42. 提取供应量最大的10种蔬菜

top10_supply_vegetable = top_market_data.head(10)

print("供应量TOP10蔬菜：")
print(top10_supply_vegetable)

# 43. 绘制市场蔬菜供应量TOP10

plot_top10_supply = top10_supply_vegetable.sort_values(
    "累计上市量",
    ascending=True
)

plt.figure(figsize=(12, 7))

bars = plt.barh(
    plot_top10_supply["品种名称"],
    plot_top10_supply["累计上市量"]
)

# 添加数值标签
for bar in bars:
    value = bar.get_width()

    plt.text(
        value + top10_supply_vegetable["累计上市量"].max() * 0.01,
        bar.get_y() + bar.get_height() / 2,
        f"{value:,.0f}",
        va="center"
    )

plt.title(f"批发市场{top_market_id}蔬菜供应量TOP10")
plt.xlabel(f"累计上市量（{volume_col}）")
plt.ylabel("蔬菜品种")

# 44. 计算前10种蔬菜供应占比

top10_ratio = top10_supply_vegetable["供应占比(%)"].sum()

print("========== 市场供应结构分析 ==========")

print("分析市场：", top_market_id)

print("供应量TOP10蔬菜占比：", round(top10_ratio, 2), "%")

print(
    "其他蔬菜供应占比：",
    round(100 - top10_ratio, 2),
    "%"
)
# 45. 创建项目成果输出目录

import os

output_dir = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "项目成果输出"
)

os.makedirs(output_dir, exist_ok=True)

# 46. 导出市场价格汇总
market_summary.to_csv(
    os.path.join(output_dir, "批发市场价格汇总.csv"),
    encoding="utf-8-sig"
)

# 47. 导出市场供应能力汇总
market_supply_summary.to_csv(
    os.path.join(output_dir, "市场供应能力汇总.csv"),
    encoding="utf-8-sig"
)

# 48. 导出主要蔬菜供应结构
top10_supply_vegetable.to_csv(
    os.path.join(output_dir, "主要蔬菜供应TOP10.csv"),
    encoding="utf-8-sig",
    index=False
)

print("项目分析结果导出完成！")
print("成果保存位置：", output_dir)
#  调整布局
plt.tight_layout()
plt.show()
