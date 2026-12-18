/// <reference types="vite/client" />

import { ref } from 'vue'
import zhCN, { type MessageKey } from './locales/zh-CN'
import enUS from './locales/en-US'
import idID from './locales/id-ID'
import { localizeBackendTextFor } from './backendText'

export type Locale = 'id-ID' | 'zh-CN' | 'en-US'
export type LocalePreference = 'auto' | Locale

const STORAGE_KEY = 'muse-locale'
const messages: Record<Locale, Record<MessageKey, string>> = {
  'id-ID': idID,
  'zh-CN': zhCN,
  'en-US': enUS,
}

export function detectLocale(): Locale {
  if (import.meta.env.MODE === 'test') return 'zh-CN'
  const saved = typeof localStorage === 'undefined' ? null : localStorage.getItem(STORAGE_KEY)
  if (saved === 'id-ID' || saved === 'zh-CN' || saved === 'en-US') return saved
  const language = typeof navigator === 'undefined' ? '' : navigator.language || ''
  const lower = language.toLowerCase()
  if (lower.startsWith('zh')) return 'zh-CN'
  return lower.startsWith('en') ? 'en-US' : 'id-ID'
}

function readPreference(): LocalePreference {
  const saved = typeof localStorage === 'undefined' ? null : localStorage.getItem(STORAGE_KEY)
  return saved === 'auto' || saved === 'id-ID' || saved === 'zh-CN' || saved === 'en-US' ? saved : 'id-ID'
}

function applyDocumentLang(value: Locale): void {
  if (typeof document === 'undefined') return
  document.documentElement.lang = value
  const titles: Record<Locale, string> = {
    'id-ID': 'Muse Hub \u00b7 Ruang Kerja Multiagen',
    'zh-CN': 'Muse Hub \u00b7 \u591a\u667a\u80fd\u4f53\u534f\u540c\u5de5\u4f5c\u53f0',
    'en-US': 'Muse Hub \u2014 Multi-Agent Workspace',
  }
  document.title = titles[value]
}

export const localePref = ref<LocalePreference>(readPreference())
export const locale = ref<Locale>(localePref.value === 'auto' ? detectLocale() : localePref.value)
applyDocumentLang(locale.value)

export function setLocale(preference: LocalePreference): void {
  localePref.value = preference
  locale.value = preference === 'auto' ? detectLocale() : preference
  try {
    localStorage.setItem(STORAGE_KEY, preference)
  } catch {
    // Storage may be unavailable in private or embedded contexts.
  }
  applyDocumentLang(locale.value)
}

export const LOCALE_LABELS: Record<Locale, string> = {
  'id-ID': 'Bahasa Indonesia',
  'zh-CN': '\u4e2d\u6587',
  'en-US': 'English',
}

/** Locale untuk Intl dan toLocale*String. Indonesia memakai id-ID, bahasa lain tetap seperti sebelumnya. */
export function dateLocale(): string {
  return locale.value === 'id-ID' ? 'id-ID' : 'zh-CN'
}

export function nextLocale(value: Locale): Locale {
  const order: Locale[] = ['zh-CN', 'en-US', 'id-ID']
  return order[(order.indexOf(value) + 1) % order.length]
}

export function toggleLocale(): void {
  setLocale(nextLocale(locale.value))
}

export function t(key: MessageKey | (string & {}), params?: Record<string, string | number>): string {
  const current = messages[locale.value] as Record<string, string>
  const template = current[key] ?? zhCN[key as MessageKey] ?? key
  if (!params) return template
  return template.replace(/\{(\w+)\}/g, (match: string, name: string) =>
    name in params ? String(params[name]) : match,
  )
}

export function localizeBackendText(text: string): string {
  return localizeBackendTextFor(text, locale.value)
}

/** Awalan pesan notifikasi YOLO dari backend (selalu Mandarin, apa pun bahasa UI). */
export const YOLO_NOTICE_PREFIX = '\u{1F6E1}\uFE0F YOLO \u81ea\u52a8\u653e\u884c'

export function isYoloNotice(content: string): boolean {
  return content.startsWith(YOLO_NOTICE_PREFIX)
}

/** Teks status "menunggu" dari backend (Mandarin). */
export const BACKEND_WAITING_TEXT = '\u7b49\u5f85'

const FULLWIDTH_MAP: Record<string, string> = {
  '\u3001': ', ',
  '\uff0c': ', ',
  '\uff1b': '; ',
  '\uff1a': ': ',
  '\uff08': ' (',
  '\uff09': ')',
  '\u3002': '.',
  '\u300c': '"',
  '\u300d': '"',
  '\uff1f': '?',
}

/** Tanda baca lebar hanya dipakai untuk Mandarin. Bahasa lain memakai padanan ASCII. */
export function fw(text: string): string {
  if (locale.value === 'zh-CN') return text
  return text.replace(/[\u3001\uff0c\uff1b\uff1a\uff08\uff09\u3002\u300c\u300d\uff1f]/g, (ch) => FULLWIDTH_MAP[ch] ?? ch)
}

export function useI18n(): {
  locale: typeof locale
  localePref: typeof localePref
  setLocale: typeof setLocale
  toggleLocale: typeof toggleLocale
  t: typeof t
} {
  return { locale, localePref, setLocale, toggleLocale, t }
}

declare module '@vue/runtime-core' {
  interface ComponentCustomProperties {
    $t: (key: string, params?: Record<string, string | number>) => string
    $bt: (text: string) => string
    $fw: (text: string) => string
  }
}
