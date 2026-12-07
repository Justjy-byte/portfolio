// 演示模式（Mock）数据：后端连不上时，界面不白屏、不撒谎，
// 而是明确标注“演示数据”，用同一套界面走一遍完整流程。
// 这里的结果是按默认样本写死的示例，不是模型算出来的，
// 前端会始终标明来源，绝不冒充真实预测。
import type { HistoryItem, PredictResponse } from '../api/client'

export const MOCK_PREDICT: PredictResponse = {
  predicted_class: 0,
  class_name: 'class_0',
  probabilities: { class_0: 0.89, class_1: 0.07, class_2: 0.04 },
}

export const MOCK_HISTORY: HistoryItem[] = [
  {
    id: 3,
    created_at: '2026-12-07T07:00:00+00:00',
    features: { alcohol: 13.25, malic_acid: 2.59, proline: 542 },
    predicted_class: 0,
    probabilities: { class_0: 0.89, class_1: 0.07, class_2: 0.04 },
  },
  {
    id: 2,
    created_at: '2026-12-07T06:30:00+00:00',
    features: { alcohol: 12.5, malic_acid: 1.8, proline: 720 },
    predicted_class: 1,
    probabilities: { class_0: 0.12, class_1: 0.81, class_2: 0.07 },
  },
  {
    id: 1,
    created_at: '2026-12-07T06:00:00+00:00',
    features: { alcohol: 14.1, malic_acid: 3.4, proline: 1100 },
    predicted_class: 2,
    probabilities: { class_0: 0.05, class_1: 0.2, class_2: 0.75 },
  },
]
