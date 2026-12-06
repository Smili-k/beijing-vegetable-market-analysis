from pathlib import Path
import pandas as pd
import numpy as np

DATA_DIR = Path(__file__).resolve().parents[2] / "数据文件"

# 1. 设置文件路径
file_path = (DATA_DIR / "vegetable_market_clean.csv")

# 2. 读取CSV文件
df = pd.read_csv(file_path, encoding="utf-8-sig")

# 3. 复制数据文件
df_clean=df.copy()

#4. 转换前日期类型
print('转换前类型',df_clean['日期'].dtypes)

#5. 转换日期类型
df_clean['日期']=pd.to_datetime(df_clean['日期'])
print('转换后类型',df_clean.dtypes)

#6. 查看日期
print(df_clean['日期'])

#7.提取年份
df_clean['年份']=df_clean['日期'].dt.year
print('提取的年份',df_clean['年份'])

#8.提取月份
df_clean['月份']=df_clean['日期'].dt.month
print('提取的月份',df_clean['月份'])

#9.提取年月
df_clean["年月"] = df_clean["日期"].dt.to_period("M").astype(str)
print("提取的年月",df_clean['年月'])

# 10. 定义价格字段
price_columns = [
    "最高价(元/公斤)",
    "最低价(元/公斤)",
    "中间价(元/公斤)"
]

#11.检查价格为0的记录
df_zero_price=(df_clean[price_columns]==0).any(axis=1)
print("价格存在0的记录",df_zero_price.sum())

#12.检查上市量为0的记录
df_zero_volume=(df_clean["上市量(公斤）"]==0)
print("上市量为0的记录",df_zero_volume.sum())

#13.检查负数
df_fu=(df_clean[price_columns]<0).any(axis=1)
print("价格为负数的记录",df_fu.sum())

# 14. 提取价格为0的记录
zero_price_records = df_clean.loc[
    df_zero_price,
    ["批发市场id", "日期", "品种名称"] + price_columns
]

print("价格异常记录")
print(zero_price_records.head(20))

# 15. 提取上市量为0的记录
zero_volume_records = df_clean.loc[
    df_zero_volume
]
print("上市量为0的记录：")
print(zero_volume_records.head(20))

# 15. 检查价格逻辑是否异常

# 三个价格都大于0的记录
valid_price_mask = (df_clean[price_columns] > 0).all(axis=1)

# 检查价格关系
price_error_mask = valid_price_mask & (
    (df_clean["最高价(元/公斤)"] < df_clean["中间价(元/公斤)"]) |
    (df_clean["中间价(元/公斤)"] < df_clean["最低价(元/公斤)"])
)

# 统计异常数量
print("价格逻辑异常记录数", price_error_mask.sum())

# 提取异常记录
price_error_records = df_clean.loc[
    price_error_mask,
    ["批发市场id", "日期", "品种名称"] + price_columns
]

print(price_error_records.head(20))

# 16. 查看文本字段
text_columns = df_clean.select_dtypes(
    include=["object", "string"]
).columns
print("文本字段")
print(text_columns.tolist())

# 17. 检查文本字段首尾空格
for col in text_columns:
    space_count = df_clean[col].str.contains(
        r'^\s|\s$',
        na=False
    ).sum()

    print(col, "首尾空格记录数", space_count)

# 18. 统计各价格字段的零值数量
three=(zero_price_records[price_columns]==0).all(axis=1).sum()
print('全为0',three)
onetwo=(zero_price_records[price_columns]==0).any(axis=1).sum()-three
print('部分为0',onetwo)

#19. 提取价格全为0的记录
all_zero=(df_clean[price_columns]==0).all(axis=1)
all_zero_record=df_clean.loc[all_zero,["批发市场id",'日期','品种名称']+price_columns]
print('价格全为0的记录',all_zero_record)
print('记录数',three)

#20. 分析异常价格记录分布情况
market_count=all_zero_record["批发市场id"].value_counts()
print("批发市场异常记录数",market_count)
vegetable_count=all_zero_record["品种名称"].value_counts()
print('蔬菜异常记录数',vegetable_count)

# 21. 检查价格全为0记录的上市量
all_zero_volume = df_clean.loc[
    all_zero,
    ["批发市场id", "日期", "品种名称", "上市量(公斤）"]
]
print("价格全为0记录的上市量情况")
print("上市量为0",
      (all_zero_volume["上市量(公斤）"] == 0).sum())
print("上市量大于0",
      (all_zero_volume["上市量(公斤）"] > 0).sum())
print(all_zero_volume.head(20))

#22.处理48条异常记录，改为NA
df_clean.loc[all_zero,price_columns]=np.nan
print("处理后价格字段缺失数量",df_clean[price_columns].isna().sum())
print("处理后数据总行数",len(df_clean))

#23.提取部分价格为0的记录
part_zero=(df_clean[price_columns]==0).any(axis=1)
part_zero_record=df_clean.loc[part_zero,['批发市场id','日期','品种名称']+price_columns]
print('部分价格为0的记录',part_zero_record)
print("数量",len(part_zero_record))

#24.统计各价格字段为零的数量
print('各价格字段为0的数量',(part_zero_record[price_columns]==0).sum())

#25. 统计每条记录有几个价格字段为零
zero_count=(part_zero_record[price_columns]==0).sum(axis=1)
print("每条记录价格为0的字段数量分布",zero_count.value_counts().sort_index())

# 26. 分析价格为0的具体组合

zero_flags = part_zero_record[price_columns] == 0

zero_pattern = zero_flags.apply(
    lambda row: "、".join(row.index[row].tolist()),
    axis=1
)

print("价格异常组合分布：")
print(zero_pattern.value_counts())

# 27. 提取两个价格字段为0的记录

two_zero_records = part_zero_record.loc[
    zero_count == 2
]

print("两个价格为0的记录：")
print(two_zero_records)

#28。将剩余字段中的0替换为缺失值
df_clean[price_columns]=df_clean[price_columns].replace(0,np.nan)
print("处理后的价格字段缺失数量",df_clean[price_columns].isna().sum())
print('剩余价格为0的数量',(df_clean[price_columns]==0).sum())
print('数据总行数',len(df_clean))

#29.检查三个字段全部缺失记录
all_missing=df_clean[price_columns].isna().all(axis=1)
all_missing_record=df_clean.loc[all_missing]
print('三个字段全部缺失记录数',len(all_missing_record))

#30.检查部分价格缺失记录
part_missing=(df_clean[price_columns].isna().any(axis=1)&~all_missing)
part_missing_record=df_clean.loc[part_missing]
print('部分字段缺失记录数',len(part_missing_record))

#31.存在缺失的总记录数
print("价格存在缺失的记录数",df_clean[price_columns].isna().any(axis=1).sum())

# 32. 创建价格分析数据集
#排除价格全为0的记录
df_price = df_clean.dropna(
    subset=price_columns,
    how="all"
).copy()

# 33. 检查处理结果
print("原始数据总行数", len(df_clean))
print("价格分析数据总行数", len(df_price))
print("排除的记录数量", len(df_clean) - len(df_price))
print("价格字段缺失情况",df_price[price_columns].isna().sum())

#34. 排除已经提取的5条价格逻辑异常记录
df_price = df_price.loc[
    ~df_price.index.isin(price_error_records.index)
].copy()
print("排除异常记录后数据总行数", len(df_price))

#35.检查完全重复的记录
rdata=df_price.duplicated(keep=False)
print('涉及重复的记录行数',rdata.sum())

#36.检查业务字段重复
key_redata=df_price.duplicated(subset=["批发市场id",'日期','品种名称'],keep=False)
print('业务字段重复记录数',key_redata.sum())

#37.检查价格字段是否还存在0
print("价格字段残留0的数量",(df_price[price_columns] == 0).sum())
print("各价格字段缺失数量",df_price[price_columns].isna().sum())
print("部分价格缺失记录数",df_price[price_columns].isna().any(axis=1).sum())

# 37. 创建三个价格字段均完整的数据集
df_price_complete = df_price.dropna(
    subset=price_columns,
    how="any"
).copy()
# 检查处理结果
print("原始价格数据行数", len(df_price))
print("部分价格缺失记录数",
      df_price[price_columns].isna().any(axis=1).sum())
print("处理后完整价格数据行数",
      len(df_price_complete))
print("剩余价格缺失值数量",
      df_price_complete[price_columns].isna().sum().sum())

# 38. 最终数据质量验证

# 1. 数据规模
print("最终数据规模：", df_price_complete.shape)
# 2. 检查缺失值
print("价格字段缺失数量：")
print(df_price_complete[price_columns].isna().sum())
# 3. 检查是否残留0
print("价格字段残留0的数量：")
print((df_price_complete[price_columns] == 0).sum())
# 4. 检查价格逻辑
final_error = (
    (df_price_complete["最高价(元/公斤)"] <
     df_price_complete["中间价(元/公斤)"]) |
    (df_price_complete["中间价(元/公斤)"] <
     df_price_complete["最低价(元/公斤)"])
)
print("剩余价格逻辑异常：", final_error.sum())
# 5. 检查重复数据
print("完全重复记录：",
      df_price_complete.duplicated().sum())

# 39. 保存清洗后的数据

import os

# 创建保存目录
output_dir = (DATA_DIR / "python清洗结果")

os.makedirs(output_dir, exist_ok=True)

# 保存保留部分缺失值的数据
df_price.to_csv(
    os.path.join(output_dir, "python蔬菜价格_清洗后.csv"),
    index=False,
    encoding="utf-8-sig"
)

# 保存完整价格数据
df_price_complete.to_csv(
    os.path.join(output_dir, "python蔬菜价格_完整价格数据.csv"),
    index=False,
    encoding="utf-8-sig"
)

print("数据保存完成！")
# 40. 重新读取保存的数据，验证文件

df_saved = pd.read_csv(
    os.path.join(output_dir, "python蔬菜价格_清洗后.csv"),
    encoding="utf-8-sig"
)

df_complete_saved = pd.read_csv(
    os.path.join(output_dir, "python蔬菜价格_完整价格数据.csv"),
    encoding="utf-8-sig"
)

print("清洗后数据规模：", df_saved.shape)
print("完整价格数据规模：", df_complete_saved.shape)

print("完整价格数据缺失值：")
print(df_complete_saved[price_columns].isna().sum())

print("完整价格数据重复记录：",
      df_complete_saved.duplicated().sum())
