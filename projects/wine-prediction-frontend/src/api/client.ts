// 类型化的 API 客户端：只和 wine-backend（Flask）说话。
// 后端地址从环境变量 VITE_API_BASE_URL 读，默认 http://127.0.0.1:5000。
// 所有请求都有超时保护；网络不通 / 后端报错时抛 ApiError，
// 由调用方（Pinia store）决定显示错误还是切演示模式。

export interface PredictResponse {
  predicted_class: number
  class_name: string
  probabilities: Record<string, number>
}

export interface HistoryItem {
  id: number
  created_at: string
  features: Record<string, number>
  predicted_class: number
  probabilities: Record<string, number>
}

export interface HealthResponse {
  status: string
  model: string
  n_features: number
  features: string[]
  classes: number[]
}

export class ApiError extends Error {
  readonly status: number | null
  constructor(message: string, status: number | null = null) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

export const API_BASE_URL: string =
  import.meta.env.VITE_API_BASE_URL ?? 'http://127.0.0.1:5000'

const TIMEOUT_MS = 15000

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const controller = new AbortController()
  const timer = window.setTimeout(() => controller.abort(), TIMEOUT_MS)
  let res: Response
  try {
    res = await fetch(`${API_BASE_URL}${path}`, {
      ...init,
      signal: controller.signal,
      headers: { 'Content-Type': 'application/json', ...(init?.headers ?? {}) },
    })
  } catch (err) {
    if (err instanceof DOMException && err.name === 'AbortError') {
      throw new ApiError(`请求超时（${TIMEOUT_MS / 1000} 秒内后端没有响应）`)
    }
    throw new ApiError(
      `连不上后端（${API_BASE_URL}）：请先启动 wine-backend 服务，再刷新本页`,
    )
  } finally {
    window.clearTimeout(timer)
  }
  if (!res.ok) {
    let detail = ''
    try {
      const body = (await res.json()) as { error?: string }
      detail = body.error ?? ''
    } catch {
      detail = ''
    }
    throw new ApiError(
      detail ? `后端返回 ${res.status}：${detail}` : `后端返回错误状态 ${res.status}`,
      res.status,
    )
  }
  return (await res.json()) as T
}

export function checkHealth(): Promise<HealthResponse> {
  return request<HealthResponse>('/health')
}

export function predict(features: Record<string, number>): Promise<PredictResponse> {
  return request<PredictResponse>('/predict', {
    method: 'POST',
    body: JSON.stringify({ features }),
  })
}

export function fetchHistory(limit = 20): Promise<HistoryItem[]> {
  return request<HistoryItem[]>(`/history?limit=${limit}`)
}
