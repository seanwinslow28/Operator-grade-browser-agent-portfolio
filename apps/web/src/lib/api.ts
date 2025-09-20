// API client for FastAPI backend
import { QueryClient } from '@tanstack/react-query'

export const API_BASE = process.env.NEXT_PUBLIC_API_BASE || 'http://127.0.0.1:8787'
export const USE_MOCK = process.env.NEXT_PUBLIC_USE_MOCK === '1'

export interface Approval {
  id: string
  description: string
  amount_usd?: number
  status: 'pending' | 'approved' | 'rejected'
  reason?: string
  created_at: string
  updated_at?: string
}

export interface Run {
  id: string
  name: string
  scenario: string
  created_at: string
  screenshots: number
  videos: number
  status: string
}

export interface Metrics {
  groundedness: number
  tool_precision: number
  tool_recall: number
  latency_p95_ms: number
  cost_per_task_usd: number
  tool_error_rate: number
}

export interface Policy {
  domains: {
    allowlist: string[]
  }
  risk: {
    purchase_threshold_usd: number
    sensitive_keywords: string[]
  }
}

class APIClient {
  private baseURL: string

  constructor() {
    this.baseURL = API_BASE
  }

  private async fetch(path: string, options?: RequestInit) {
    const response = await fetch(`${this.baseURL}${path}`, {
      ...options,
      credentials: 'include', // Include cookies
      headers: {
        'Content-Type': 'application/json',
        ...options?.headers,
      },
    })

    if (!response.ok) {
      throw new Error(`API error: ${response.status} ${response.statusText}`)
    }

    return response
  }

  // Approvals
  async getApprovals(status?: string): Promise<Approval[]> {
    const params = status ? `?status=${status}` : ''
    const res = await this.fetch(`/approvals${params}`)
    return res.json()
  }

  async approveRequest(id: string): Promise<void> {
    await this.fetch(`/approvals/${id}/approve`, { method: 'POST' })
  }

  async rejectRequest(id: string, reason: string): Promise<void> {
    await this.fetch(`/approvals/${id}/reject`, {
      method: 'POST',
      body: JSON.stringify({ reason }),
    })
  }

  // Runs
  async getRuns(): Promise<Run[]> {
    const res = await this.fetch('/runs')
    return res.json()
  }

  async getRun(id: string): Promise<any> {
    const res = await this.fetch(`/runs/${id}`)
    return res.json()
  }

  // Policy
  async getPolicy(): Promise<Policy> {
    const res = await this.fetch('/policy')
    return res.json()
  }

  async lintPolicy(content: string): Promise<any> {
    const res = await this.fetch('/policy/lint', {
      method: 'POST',
      body: JSON.stringify({ content }),
    })
    return res.json()
  }

  async reloadPolicy(): Promise<void> {
    await this.fetch('/policy/reload', { method: 'POST' })
  }

  // Metrics
  async getMetrics(): Promise<Metrics> {
    const res = await this.fetch('/metrics')
    return res.json()
  }

  // Portfolio
  async buildPortfolio(): Promise<{ path: string }> {
    const res = await this.fetch('/portfolio/build', { method: 'POST' })
    return res.json()
  }

  // Doctor/System
  async getSystemInfo(): Promise<any> {
    const res = await this.fetch('/system/doctor')
    return res.json()
  }
}

export const api = new APIClient()

// React Query client
export const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 5 * 60 * 1000, // 5 minutes
      gcTime: 10 * 60 * 1000, // 10 minutes
      refetchOnWindowFocus: false,
    },
  },
})

// Mock data for development
export const mockData = {
  runs: [
    { id: 'run-001', name: 'E-commerce Data', scenario: 'Shopping', created_at: new Date().toISOString(), screenshots: 12, videos: 2, status: 'running' },
    { id: 'run-002', name: 'Social Media Analysis', scenario: 'Twitter', created_at: new Date().toISOString(), screenshots: 8, videos: 1, status: 'completed' },
  ],
  approvals: [
    { id: 'appr-1', description: 'Purchase item for $12.34', amount_usd: 12.34, status: 'pending' as const, created_at: new Date().toISOString() },
  ],
  metrics: {
    groundedness: 0.92,
    tool_precision: 0.95,
    tool_recall: 0.85,
    latency_p95_ms: 900,
    cost_per_task_usd: 0.004,
    tool_error_rate: 0.02,
  },
  policy: {
    domains: { allowlist: ['file://', 'https://example.com'] },
    risk: { purchase_threshold_usd: 1.0, sensitive_keywords: ['ssn', 'password'] },
  },
}

// Helper for artifact URLs
export const artifactUrl = (path: string) => `${API_BASE}/artifacts/${path.replace(/^\//, '')}`
