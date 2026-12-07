// Pinia store：前端的全部状态都集中在这里，组件只负责展示。
// 状态机很明确：
//   mode: 'live'（调真实后端）| 'mock'（演示模式，明确标注）
//   status: 'idle' | 'loading' | 'success' | 'error'
// 历史记录有自己独立的 loading / empty / error 三态。
import { defineStore } from 'pinia'
import {
  ApiError,
  checkHealth,
  fetchHistory,
  predict,
  type HistoryItem,
  type PredictResponse,
} from '../api/client'
import { defaultFeatureValues, type FeatureValues } from '../data/features'
import { MOCK_HISTORY, MOCK_PREDICT } from '../data/mock'

export type Mode = 'live' | 'mock'
export type PredictStatus = 'idle' | 'loading' | 'success' | 'error'

export const usePredictionStore = defineStore('prediction', {
  state: () => ({
    features: defaultFeatureValues() as FeatureValues,
    mode: 'live' as Mode,
    status: 'idle' as PredictStatus,
    result: null as PredictResponse | null,
    error: '' as string,
    backendOk: null as boolean | null,
    backendModel: '' as string,
    history: [] as HistoryItem[],
    historyStatus: 'idle' as 'idle' | 'loading' | 'success' | 'error',
    historyError: '' as string,
  }),
  getters: {
    // 历史为空且已加载完：显示空态，而不是把空白当成出错
    historyEmpty(state): boolean {
      return state.historyStatus === 'success' && state.history.length === 0
    },
  },
  actions: {
    async checkBackend(): Promise<void> {
      try {
        const health = await checkHealth()
        this.backendOk = health.status === 'ok'
        this.backendModel = health.model
        this.mode = 'live'
      } catch (err) {
        this.backendOk = false
        this.error =
          err instanceof ApiError
            ? err.message
            : '连不上后端，请先启动 wine-backend 服务'
      }
    },

    async submitPrediction(): Promise<void> {
      if (this.mode === 'mock') {
        // 演示模式：不发请求，直接用标注过的示例结果走同一套 UI
        this.status = 'loading'
        await new Promise((resolve) => window.setTimeout(resolve, 600))
        this.result = MOCK_PREDICT
        this.status = 'success'
        this.error = ''
        return
      }
      this.status = 'loading'
      this.error = ''
      this.result = null
      try {
        this.result = await predict(this.features)
        this.status = 'success'
        // 预测成功后顺手刷新历史，让新记录出现
        void this.loadHistory()
      } catch (err) {
        this.status = 'error'
        this.error =
          err instanceof ApiError ? err.message : '预测失败，请检查后端是否在运行'
      }
    },

    async loadHistory(): Promise<void> {
      if (this.mode === 'mock') {
        this.historyStatus = 'loading'
        await new Promise((resolve) => window.setTimeout(resolve, 300))
        this.history = MOCK_HISTORY
        this.historyStatus = 'success'
        return
      }
      this.historyStatus = 'loading'
      this.historyError = ''
      try {
        this.history = await fetchHistory(20)
        this.historyStatus = 'success'
      } catch (err) {
        this.historyStatus = 'error'
        this.historyError =
          err instanceof ApiError ? err.message : '历史记录加载失败'
      }
    },

    useDemoMode(): void {
      this.mode = 'mock'
      this.status = 'idle'
      this.result = null
      this.error = ''
      this.history = []
      this.historyStatus = 'idle'
    },

    backToLive(): void {
      this.mode = 'live'
      this.status = 'idle'
      this.result = null
      this.error = ''
      void this.checkBackend()
      void this.loadHistory()
    },

    resetForm(): void {
      this.features = defaultFeatureValues()
      this.result = null
      this.status = 'idle'
      this.error = ''
    },
  },
})
