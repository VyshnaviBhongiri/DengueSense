import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8080/api/v1',
  timeout: 10000,
  auth: {
    username: import.meta.env.VITE_API_USERNAME || '',
    password: import.meta.env.VITE_API_PASSWORD || '',
  },
})

export interface Metrics {
  totalEvents: number
  totalCases: number
  totalDeaths: number
  totalAggregates: number
  distinctRegions: number
}

export interface Status {
  service: string
  status: string
  version: string
  timestamp: string
  components: Record<string, unknown>
}

export interface Event {
  eventId: string
  eventDate: string
  region: string
  cases: number
  deaths: number
  source?: string
  ingestionTimestamp: string
  processingTimestamp?: string
}

export interface Aggregate {
  id: number
  region: string
  aggregateDate: string
  totalCases: number
  totalDeaths: number
  eventCount: number
  avgCases?: number
  maxCases?: number
  lastUpdatedAt: string
}

export interface PageResponse<T> {
  content: T[]
  page: number
  size: number
  totalElements: number
  totalPages: number
  first: boolean
  last: boolean
}

export async function fetchMetrics(): Promise<Metrics> {
  const { data } = await api.get<Metrics>('/metrics')
  return data
}

export async function fetchStatus(): Promise<Status> {
  const { data } = await api.get<Status>('/status')
  return data
}

export async function fetchEvents(params?: {
  region?: string
  from?: string
  to?: string
  page?: number
  size?: number
}): Promise<PageResponse<Event>> {
  const { data } = await api.get<PageResponse<Event>>('/events', { params })
  return data
}

export async function fetchAggregates(params?: {
  region?: string
  from?: string
  to?: string
  page?: number
  size?: number
}): Promise<PageResponse<Aggregate>> {
  const { data } = await api.get<PageResponse<Aggregate>>('/aggregates', { params })
  return data
}

export async function fetchRegions(): Promise<string[]> {
  const { data } = await api.get<string[]>('/regions')
  return data
}
