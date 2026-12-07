// 葡萄酒 13 个化学特征的元数据：中文名、合理范围、默认值。
// 默认值取自 wine_data.csv 第 1 行（真实样本，类别为 class_0），
// 不是编造的数字；范围按整份数据的分布给了一个宽松区间。
export interface FeatureMeta {
  key: string
  label: string
  unit: string
  min: number
  max: number
  step: number
  defaultValue: number
}

export const FEATURES: FeatureMeta[] = [
  { key: 'alcohol', label: '酒精含量', unit: '%', min: 11, max: 15, step: 0.01, defaultValue: 13.25 },
  { key: 'malic_acid', label: '苹果酸', unit: 'g/L', min: 0.7, max: 6, step: 0.01, defaultValue: 2.59 },
  { key: 'ash', label: '灰分', unit: 'g/L', min: 1.3, max: 3.3, step: 0.01, defaultValue: 2.76 },
  { key: 'alcalinity_of_ash', label: '灰分碱度', unit: '', min: 10, max: 31, step: 0.1, defaultValue: 23.36 },
  { key: 'magnesium', label: '镁', unit: 'mg/L', min: 70, max: 165, step: 1, defaultValue: 70 },
  { key: 'total_phenols', label: '总酚类', unit: '', min: 0.9, max: 3.9, step: 0.01, defaultValue: 1.79 },
  { key: 'flavanoids', label: '黄酮类', unit: '', min: 0.3, max: 5.1, step: 0.01, defaultValue: 1.99 },
  { key: 'nonflavanoid_phenols', label: '非黄酮酚类', unit: '', min: 0.1, max: 0.7, step: 0.01, defaultValue: 0.36 },
  { key: 'proanthocyanins', label: '原花青素', unit: '', min: 0.4, max: 3.6, step: 0.01, defaultValue: 1.2 },
  { key: 'color_intensity', label: '颜色强度', unit: '', min: 1.2, max: 13, step: 0.1, defaultValue: 4.67 },
  { key: 'hue', label: '色调', unit: '', min: 0.4, max: 1.7, step: 0.01, defaultValue: 1.01 },
  { key: 'od280_od315', label: 'OD280/OD315', unit: '', min: 1.2, max: 4, step: 0.01, defaultValue: 3.35 },
  { key: 'proline', label: '脯氨酸', unit: 'mg/L', min: 278, max: 1680, step: 1, defaultValue: 542 },
]

export type FeatureValues = Record<string, number>

export function defaultFeatureValues(): FeatureValues {
  const values: FeatureValues = {}
  for (const f of FEATURES) values[f.key] = f.defaultValue
  return values
}
