from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates


DATA_DIR = Path(__file__).resolve().parents[2] / "数据文件"

# 1. 读取完整价格数据
file_path = (DATA_DIR / "python清洗结果/python蔬菜价格_完整价格数据.csv")

df = pd.read_csv(file_path, encoding="utf-8-sig")



# 2. 按日期统计中间价
daily_price = df.groupby("日期")["中间价(元/公斤)"].agg(
    ["mean", "median", "count"]
).reset_index()
daily_price["日期"] = pd.to_datetime(daily_price["日期"])
# 3. 修改列名
daily_price.columns = [
    "日期",
    "每日平均中间价",
    "每日中间价中位数",
    "记录数量"
]

# 4. 按日期排序
daily_price = daily_price.sort_values("日期")

# 7. 查看结果
print(daily_price.head(10))
print("日期统计记录数", len(daily_price))

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False

# 8. 绘制价格时间趋势图
plt.figure(figsize=(14, 6))
# 绘制每日平均价格
plt.plot(
    daily_price["日期"],
    daily_price["每日平均中间价"],
    label="每日平均中间价"
)
# 绘制每日中位数价格
plt.plot(
    daily_price["日期"],
    daily_price["每日中间价中位数"],
    label="每日中间价中位数"
)
# 设置标题和坐标轴
plt.title("蔬菜市场每日价格变化趋势")
plt.xlabel("日期")
plt.ylabel("价格（元/公斤）")
# 显示图例
plt.legend()
# 添加网格
plt.grid(alpha=0.3)
# 设置横坐标每个月显示一次
ax = plt.gca()

ax.xaxis.set_major_locator(
    mdates.MonthLocator(interval=1)
)

# 设置日期显示格式
ax.xaxis.set_major_formatter(
    mdates.DateFormatter("%Y-%m")
)

# 日期标签旋转45度
plt.xticks(rotation=45)
# 自动调整布局
plt.tight_layout()
# 显示图表
plt.show()
