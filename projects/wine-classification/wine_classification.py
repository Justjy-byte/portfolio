import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import confusion_matrix, accuracy_score, classification_report


matplotlib.rcParams['font.family'] = 'SimHei'
plt.rcParams['axes.unicode_minus'] = False


df = pd.read_csv(r'C:\Users\ALEX\Desktop\wine_data.csv')
print(f"数据集形状: {df.shape}")
print(f"类别分布:")
print(df['Target'].value_counts().sort_index())

feature_names = ['alcohol','malic_acid','ash','alcalinity_of_ash','magnesium',
                 'total_phenols','flavanoids','nonflavanoid_phenols','proanthocyanins',
                 'color_intensity','hue','od280_od315','proline']

x = df[feature_names]
y = df['Target']

x_train, x_test, y_train, y_test = train_test_split(x, y, test_size=0.2, random_state=42)
print(f"训练集: {x_train.shape}, 测试集: {x_test.shape}")

print("")
print("=" * 50)
print("SVM(线性核)模型")
print("=" * 50)

ss = StandardScaler()
x_train_svm = ss.fit_transform(x_train)
x_test_svm = ss.transform(x_test)

svm_model = SVC(kernel='linear', C=1.0, random_state=42)
svm_model.fit(x_train_svm, y_train)

y_pred_svm = svm_model.predict(x_test_svm)
acc_svm = accuracy_score(y_test, y_pred_svm)
confusion_svm = confusion_matrix(y_test, y_pred_svm)

print(f"准确率: {acc_svm:.2%}")
print(f"混淆矩阵:")
print(confusion_svm)
print(classification_report(y_test, y_pred_svm, target_names=['class_0','class_1','class_2']))

weights = svm_model.coef_
for class_i in range(3):
    idxs = np.argsort(weights[class_i])
    top_f = [(feature_names[i], weights[class_i][i]) for i in idxs[-3:]]
    print(f"类别{class_i}最重要的3个特征: {top_f}")

print("")
print("=" * 50)
print("决策树(预剪枝)模型")
print("=" * 50)

dt_model = DecisionTreeClassifier(
    criterion='entropy',
    max_depth=5,
    min_samples_split=10,
    min_samples_leaf=5,
    max_leaf_nodes=20,
    min_impurity_decrease=0.01,
    random_state=42
)
dt_model.fit(x_train, y_train)

y_pred_dt_train = dt_model.predict(x_train)
y_pred_dt_test = dt_model.predict(x_test)
acc_dt_train = accuracy_score(y_train, y_pred_dt_train)
acc_dt_test = accuracy_score(y_test, y_pred_dt_test)
confusion_dt = confusion_matrix(y_test, y_pred_dt_test)

print(f"训练集准确率: {acc_dt_train:.2%}")
print(f"测试集准确率: {acc_dt_test:.2%}")
print(f"混淆矩阵:")
print(confusion_dt)

print("")
print("=" * 50)
print("随机森林模型")
print("=" * 50)

rf_model = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)
rf_model.fit(x_train, y_train)

y_pred_rf = rf_model.predict(x_test)
acc_rf = accuracy_score(y_test, y_pred_rf)
confusion_rf = confusion_matrix(y_test, y_pred_rf)

print(f"准确率: {acc_rf:.2%}")
print(f"混淆矩阵:")
print(confusion_rf)

print("")
print("特征重要性(前5个):")
importances = rf_model.feature_importances_
idx_sorted = np.argsort(importances)[::-1]
for i in range(5):
    print(f"  {feature_names[idx_sorted[i]]}: {importances[idx_sorted[i]]:.4f}")

print("")
print("=" * 30)
print("三种算法结果对比")
print("=" * 30)
print(f"{'算法':<16} {'测试集准确率':<12}")
print(f"{'SVM(线性核)':<16} {acc_svm:.2%}")
print(f"{'决策树(预剪枝)':<16} {acc_dt_test:.2%}")
print(f"{'随机森林':<16} {acc_rf:.2%}")
