from pathlib import Path
import pandas as pd
import numpy as np

DATA_DIR = Path(__file__).resolve().parents[2] / "数据文件"

# 1. 设置文件路径
file_path = (DATA_DIR / "vegetable_market_clean.csv")

# 2. 读取CSV文件
df = pd.read_csv(file_path, encoding="utf-8-sig")

# 3. 查看前5行
print("数据前5行：")
print(df.head())

# 4.查看数据行数和列数
print("\n数据规模：", df.shape)

# 5.查看所有字段名称
print("\n字段名称：")
print(df.columns.tolist())

# 6.查看数据类型、非空数量
print("\n数据基本信息：")
df.info()

# 7.查看数值字段的统计信息
print(df.describe())
