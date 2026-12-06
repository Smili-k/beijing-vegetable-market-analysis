from pathlib import Path
import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[2] / "数据文件"

# 1. 读取完整价格数据
file_path = (DATA_DIR / "python清洗结果/python蔬菜价格_完整价格数据.csv")
df = pd.read_csv(file_path, encoding="utf-8-sig")
# 2. 定义价格字段
price_columns = [
    "最高价(元/公斤)",
    "最低价(元/公斤)",
    "中间价(元/公斤)"
]
# 3. 描述性统计
price_summary = df[price_columns].describe().T
print("蔬菜价格描述性统计结果：")
print(price_summary)
