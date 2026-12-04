"""训练脚本：按原项目的做法训练随机森林，保存为 model.pkl。

步骤：
1. 读 wine_data.csv（178 行，13 个特征 + Target 列，0/1/2 三类）。
2. 按原项目同样的划分（test_size=0.2, random_state=42）算一次
   测试集准确率，打印出来——这是离线评估，供 README 引用。
3. 用全部 178 行数据重新训练同一个模型并保存，供 app.py 使用。
   这样线上服务用的模型见过全部样本；测试集准确率只代表
   “这个模型配置在留出数据上的表现”，不是接口的线上准确率。

注意：原项目里 StandardScaler 只用在 SVM 上，随机森林是在原始
特征上训练的，这里沿用这一点，不做标准化。
"""
import os

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "wine_data.csv")
MODEL_PATH = os.path.join(BASE_DIR, "model.pkl")

FEATURES = [
    "alcohol",
    "malic_acid",
    "ash",
    "alcalinity_of_ash",
    "magnesium",
    "total_phenols",
    "flavanoids",
    "nonflavanoid_phenols",
    "proanthocyanins",
    "color_intensity",
    "hue",
    "od280_od315",
    "proline",
]


def make_model():
    return RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)


def train_and_save():
    df = pd.read_csv(DATA_PATH)
    X = df[FEATURES]
    y = df["Target"].astype(int)
    print(f"数据集形状: {df.shape}，类别分布: {y.value_counts().sort_index().to_dict()}")

    # 1) 离线评估：与原项目相同的划分，验证模型配置的表现
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    eval_model = make_model()
    eval_model.fit(X_train, y_train)
    acc = accuracy_score(y_test, eval_model.predict(X_test))
    print(f"测试集准确率（20% 留出，random_state=42）: {acc:.2%}")
    print(f"训练集: {X_train.shape}，测试集: {X_test.shape}")

    # 2) 用全部数据重新训练，保存为服务用的模型
    model = make_model()
    model.fit(X, y)
    joblib.dump(model, MODEL_PATH)
    print(f"已保存模型到 {MODEL_PATH}（用全部 {len(df)} 行训练）")
    return model, acc


if __name__ == "__main__":
    train_and_save()
