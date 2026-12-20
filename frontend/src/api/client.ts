import { localizeBackendText, t as i18nText } from '@/i18n'
export class ApiError extends Error {
  status: number
  constructor(message: string, status: number) {
    super(message)
    this.status = status
  }
}

export function translateApiMessage(message: string): string {
  return localizeBackendText(message)
}

type UnauthorizedHandler = () => void
let onUnauthorized: UnauthorizedHandler | null = null

export function setUnauthorizedHandler(fn: UnauthorizedHandler): void {
  onUnauthorized = fn
}

const TOKEN_KEY = 'muse_access_token_v2'
const LEGACY_TOKEN_KEY = 'muse_access_token'

export function getStoredToken(): string {
  // Sesi lama sengaja tidak dimigrasi. Semua user masuk ulang sekali dengan akunnya sendiri.
  sessionStorage.removeItem(LEGACY_TOKEN_KEY)
  localStorage.removeItem(LEGACY_TOKEN_KEY)
  return sessionStorage.getItem(TOKEN_KEY) || ''
}

export function setStoredToken(token: string): void {
  if (token) {
    sessionStorage.setItem(TOKEN_KEY, token)
  } else {
    sessionStorage.removeItem(TOKEN_KEY)
    sessionStorage.removeItem(LEGACY_TOKEN_KEY)
    localStorage.removeItem(TOKEN_KEY)
    localStorage.removeItem(LEGACY_TOKEN_KEY)
  }
}

export async function apiRequest<T>(path: string, init: RequestInit = {}): Promise<T> {
  const headers = new Headers(init.headers)
  if (!headers.has('Content-Type') && init.body && !(init.body instanceof FormData)) {
    headers.set('Content-Type', 'application/json')
  }
  const token = getStoredToken()
  if (token && !headers.has('Authorization')) {
    headers.set('Authorization', `Bearer ${token}`)
  }

  const res = await fetch(path, { ...init, headers })
  let payload: Record<string, unknown> = {}
  try {
    payload = (await res.json()) as Record<string, unknown>
  } catch {
    payload = {}
  }

  if (res.status === 401) {
    if (onUnauthorized && !path.startsWith('/api/auth/login')) {
      onUnauthorized()
    }
    throw new ApiError(translateApiMessage(String(payload.detail || i18nText("settings.0063"))), 401)
  }
  if (!res.ok) {
    throw new ApiError(translateApiMessage(String(payload.detail || i18nText("settings.0064", { "0": res.status }))), res.status)
  }
  return payload.data as T
}
