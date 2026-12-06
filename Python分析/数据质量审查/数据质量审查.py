from pathlib import Path
import numpy as np
import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[2] / "数据文件"

# 1.读取数据
file_path = (DATA_DIR / "vegetable_market_clean.csv")
df = pd.read_csv(file_path, encoding="utf-8-sig")

#2.检查各字段缺失值
print("各字段缺失值数量",df.isna().sum())

#3.检查完全重复记录
print('完全重复记录数',df.duplicated().sum())

#4.检查重复记录占比
#3中可知，重复记录为0，所以占比为0

#5.检查零值和负值
lingzhi=((df["最高价(元/公斤)"]==0)|(df["最低价(元/公斤)"]==0)|(df["中间价(元/公斤)"]==0)|(df["上市量(公斤）"]==0)).sum()
print("零值数量",lingzhi)
fuzhi=((df["最高价(元/公斤)"]<0)|(df["最低价(元/公斤)"]<0)|(df["中间价(元/公斤)"]<0)|(df["上市量(公斤）"]<0)).sum()
print("负值数量",fuzhi)

#6.分别统计各字段零值数量
print("最高价",(df["最高价(元/公斤)"]==0).sum())
print("中间价",(df["中间价(元/公斤)"]==0).sum())
print("最低价",(df["最低价(元/公斤)"]==0).sum())
print("上市量",(df["上市量(公斤）"]==0).sum())

# 7. 提取存在零价格的记录

price_columns = [
    "最高价(元/公斤)",
    "最低价(元/公斤)",
    "中间价(元/公斤)"
]
zero_mask = df[price_columns].eq(0).any(axis=1)
zero_records = df.loc[
    zero_mask,
    ["批发市场id", "日期", "品种名称"] + price_columns
]
print("零价格记录前20条")
print(zero_records.head(20))

# 8. 检查价格逻辑关系

high = df["最高价(元/公斤)"]
low = df["最低价(元/公斤)"]
middle = df["中间价(元/公斤)"]

# 判断价格是否违反逻辑关系
error_mask = (
    (low > middle) |
    (middle > high)
)

# 统计异常数量
print("价格逻辑异常记录数", error_mask.sum())

# 提取异常记录
error_records = df.loc[
    error_mask,
    ["批发市场id", "日期", "品种名称",
     "最高价(元/公斤)", "最低价(元/公斤)", "中间价(元/公斤)"]
]

print("价格逻辑异常记录")
print(error_records)

# 9.检查上市量为0的记录

# 筛选上市量为0的数据
zero_volume_mask = df["上市量(公斤）"] == 0

# 统计数量
print("上市量为0的记录数", zero_volume_mask.sum())

# 提取异常记录
zero_volume_records = df.loc[
    zero_volume_mask,
    [
        "批发市场id",
        "日期",
        "品种名称",
        "最高价(元/公斤)",
        "最低价(元/公斤)",
        "中间价(元/公斤)",
        "上市量(公斤）"
    ]
]

# 查看前20条
print("上市量为0的记录")
print(zero_volume_records.head(20))

# 10. 分析零上市量记录中的价格情况

# 提取上市量为0的数据
zero_volume_df = df.loc[zero_volume_mask]

# 选择三个价格字段
price_columns = [
    "最高价(元/公斤)",
    "最低价(元/公斤)",
    "中间价(元/公斤)"
]

# 三个价格都大于0
all_positive = zero_volume_df[price_columns].gt(0).all(axis=1)

# 三个价格都等于0
all_zero = zero_volume_df[price_columns].eq(0).all(axis=1)

# 部分价格为0，部分价格大于0
part_zero = (
    zero_volume_df[price_columns].eq(0).any(axis=1)
    &
    zero_volume_df[price_columns].gt(0).any(axis=1)
)

print("上市量为0的记录中")
print("三个价格都大于0", all_positive.sum())
print("三个价格都为0", all_zero.sum())
print("部分价格为0", part_zero.sum())

# 11. 提取上市量为0且部分价格为0的记录

partial_zero_records = zero_volume_df.loc[
    part_zero,
    [
        "批发市场id",
        "日期",
        "品种名称",
        "最高价(元/公斤)",
        "最低价(元/公斤)",
        "中间价(元/公斤)",
        "上市量(公斤）"
    ]
]

print("部分价格为0的具体记录")
print(partial_zero_records)

# 12. 分析最低价为0的记录分布

# 提取最低价为0的记录
zero_low_records = df.loc[
    df["最低价(元/公斤)"] == 0
]

# 统计总数量
print("最低价为0的记录数：", len(zero_low_records))

# 按批发市场统计
print("各市场最低价为0的记录数量")

print(
    zero_low_records.groupby("批发市场id")
    .size()
    .sort_values(ascending=False)
)

# 按蔬菜品种统计
print("各品种最低价为0的记录数量")

print(
    zero_low_records.groupby("品种名称")
    .size()
    .sort_values(ascending=False)
    .head(20)
)
