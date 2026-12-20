import { BACKEND_EXACT_ID, BACKEND_LABELS_ID, BACKEND_RULES_ID } from './backendTextId'

/** Translate dynamic backend Chinese status/alert/error phrases when UI is in en-US or id-ID. */

const EXACT_MAP: Record<string, string> = {
  '\u7b49\u5f85\u4eba\u5de5\u5ba1\u6279': 'Awaiting approval',
  '\u6b63\u5728\u5904\u7406\u4e2d': 'Processing...',
  '\u7b49\u5f85\u5904\u7406': 'Waiting...',
  '\u6b63\u5728\u601d\u8003\u56de\u590d': 'Thinking...',
  '\u5df2\u8f6c\u6d3e\uff0c\u7b49\u5f85\u65b0\u8d1f\u8d23\u4eba\u63a5\u5355': 'Reassigned — waiting for new assignee',
  '\u7b49\u5f85\u4e3b\u4eba\u9a8c\u6536\u4ea4\u4ed8': 'Awaiting owner review',
  'Muse Cookie \u5df2\u8fc7\u671f\uff0c\u8bf7\u6267\u884c\u4e91\u7aef\u91cd\u767b\u540e\u6062\u590d\u6d3e\u53d1':
    'Muse cookie expired — re-login via Cloud Login to resume dispatch',
  '\u4efb\u52a1\u6267\u884c\u5931\u8d25\uff0c\u8bf7\u524d\u5f80\u9891\u9053\u68c0\u67e5':
    'Scheduled job failed — open the channel to inspect',
  'LLM Base URL \u4e0d\u80fd\u5305\u542b\u63a7\u5236\u5b57\u7b26': 'LLM Base URL cannot contain control characters',
  'LLM Base URL \u53ea\u652f\u6301 http:// \u6216 https://': 'LLM Base URL must start with http:// or https://',
  '\u8bf7\u586b\u5199 LLM Base URL': 'Please enter an LLM Base URL',
  '\u672a\u914d\u7f6e API Base URL': 'API Base URL is not configured',
  '\u8fde\u63a5\u8d85\u65f6\uff0c\u8bf7\u68c0\u67e5 Base URL \u6216\u7f51\u7edc': 'Connection timed out — check Base URL or network',
  '\u8fde\u63a5\u5931\u8d25\uff0c\u8bf7\u68c0\u67e5 Base URL \u6216\u7f51\u7edc': 'Connection failed — check Base URL or network',
}

const PATTERN_RULES: Array<[RegExp, (...args: string[]) => string]> = [
  [/^\u6392\u961f\u4e2d\uff08\u7b2c\s*(\d+)\s*\u4f4d\uff09$/, (_m, n) => `Queued (#${n})`],
  [/^(.+?)\s*\u767b\u5f55\u5df2\u5931\u6548$/, (_m, name) => `${name} session expired`],
  [/^(.+?)\s*\u989d\u5ea6\u544a\u6025$/, (_m, name) => `${name} quota critically low`],
  [
    /^\u5468\u5269\u4f59\u989d\u5ea6\u4ec5\s*([\d.]+)%\uff0c\u4e14\u6ca1\u6709\u989d\u5916\u8bcd\u5143$/,
    (_m, pct) => `Only ${pct}% weekly quota left with no extra tokens`,
  ],
  [/^\u5b9a\u65f6\u4efb\u52a1\u300c(.+?)\u300d\u6267\u884c\u5931\u8d25$/, (_m, title) => `Job "${title}" failed`],
  [/^(@\S+)\s*\u8fd0\u884c\u7591\u4f3c\u5361\u4f4f$/, (_m, handle) => `${handle} appears stalled`],
  [
    /^\u5df2\u8d85\u8fc7\s*(\d+)\s*\u79d2\u6ca1\u6709\u65b0\u8fdb\u5c55\uff0c\u5efa\u8bae\u6253\u5f00 VM \u63a5\u7ba1$/,
    (_m, sec) => `No progress for over ${sec}s — open Live VM to take over`,
  ],
  [/^API Key \u65e0\u6548\u6216\u4f59\u989d\u4e0d\u8db3 \(HTTP (\d+)\)$/, (_m, code) => `Invalid API key or insufficient balance (HTTP ${code})`],
  [/^\u4e0a\u6e38\u89e6\u53d1\u9650\u6d41 \(HTTP 429\)$/, () => 'Upstream rate limit reached (HTTP 429)'],
  [/^\u4e0a\u6e38\u670d\u52a1\u9519\u8bef \(HTTP (\d+)\)$/, (_m, code) => `Upstream service error (HTTP ${code})`],
  [/^\u4e0a\u6e38\u8bf7\u6c42\u5931\u8d25 \(HTTP (\d+)\)$/, (_m, code) => `Upstream request failed (HTTP ${code})`],
]

const API_ERROR_RULES: Array<[RegExp, string]> = [
  [/\u7528\u6237\u540d\u6216\u5bc6\u7801\u9519\u8bef/, 'Invalid username or password'],
  [/\u767b\u5f55\u8bf7\u6c42\u8fc7\u4e8e\u9891\u7e41|\u8bf7\u6c42\u8fc7\u4e8e\u9891\u7e41/, 'Too many requests — please try again later'],
  [/\u5f53\u524d\u4e0d\u53ef\u7528\uff0c\u65e0\u6cd5\u8f6c\u6d3e/, 'This agent is currently unavailable and cannot be reassigned'],
  [/\u9891\u9053\u5df2\u9759\u97f3/, 'Channel is muted'],
  [/\u5df2\u5728\u9891\u9053\u4e2d/, 'Agent is already in this channel'],
  [/\u5df2\u88ab\u5360\u7528/, 'Identifier is already in use'],
  [/\u6743\u9650\u4e0d\u8db3/, 'Permission denied'],
  [/\u4e0d\u5b58\u5728/, 'Resource not found'],
]

const EXACT_ID_EXTRA: Record<string, string> = {
  '\u7b49\u5f85\u4eba\u5de5\u5ba1\u6279': 'Menunggu persetujuan',
  '\u6b63\u5728\u5904\u7406\u4e2d': 'Memproses...',
  '\u7b49\u5f85\u5904\u7406': 'Menunggu...',
  '\u6b63\u5728\u601d\u8003\u56de\u590d': 'Berpikir...',
  '\u5df2\u8f6c\u6d3e\uff0c\u7b49\u5f85\u65b0\u8d1f\u8d23\u4eba\u63a5\u5355': 'Dialihkan, menunggu penanggung jawab baru',
  '\u7b49\u5f85\u4e3b\u4eba\u9a8c\u6536\u4ea4\u4ed8': 'Menunggu penerimaan Pemilik',
  '\u4efb\u52a1\u6267\u884c\u5931\u8d25\uff0c\u8bf7\u524d\u5f80\u9891\u9053\u68c0\u67e5': 'Tugas terjadwal gagal. Buka kanal untuk memeriksa',
}

const PATTERN_RULES_ID: Array<[RegExp, (...args: string[]) => string]> = [
  [/^\u6392\u961f\u4e2d\uff08\u7b2c\s*(\d+)\s*\u4f4d\uff09$/, (_m, n) => `Antre (nomor ${n})`],
  [/^(.+?)\s*\u767b\u5f55\u5df2\u5931\u6548$/, (_m, name) => `Sesi ${name} berakhir`],
  [/^(.+?)\s*\u989d\u5ea6\u544a\u6025$/, (_m, name) => `Kuota ${name} kritis`],
  [
    /^\u5468\u5269\u4f59\u989d\u5ea6\u4ec5\s*([\d.]+)%\uff0c\u4e14\u6ca1\u6709\u989d\u5916\u8bcd\u5143$/,
    (_m, pct) => `Sisa kuota mingguan hanya ${pct}% dan tanpa token ekstra`,
  ],
  [/^\u5b9a\u65f6\u4efb\u52a1\u300c(.+?)\u300d\u6267\u884c\u5931\u8d25$/, (_m, title) => `Tugas terjadwal "${title}" gagal`],
  [/^(@\S+)\s*\u8fd0\u884c\u7591\u4f3c\u5361\u4f4f$/, (_m, handle) => `${handle} diduga macet`],
  [
    /^\u5df2\u8d85\u8fc7\s*(\d+)\s*\u79d2\u6ca1\u6709\u65b0\u8fdb\u5c55\uff0c\u5efa\u8bae\u6253\u5f00 VM \u63a5\u7ba1$/,
    (_m, sec) => `Tidak ada kemajuan lebih dari ${sec} detik. Buka VM Langsung untuk mengambil alih`,
  ],
  [/^API Key \u65e0\u6548\u6216\u4f59\u989d\u4e0d\u8db3 \(HTTP (\d+)\)$/, (_m, code) => `API Key tidak valid atau saldo kurang (HTTP ${code})`],
  [/^\u4e0a\u6e38\u89e6\u53d1\u9650\u6d41 \(HTTP 429\)$/, () => 'Upstream membatasi laju permintaan (HTTP 429)'],
  [/^\u4e0a\u6e38\u670d\u52a1\u9519\u8bef \(HTTP (\d+)\)$/, (_m, code) => `Layanan upstream error (HTTP ${code})`],
  [/^\u4e0a\u6e38\u8bf7\u6c42\u5931\u8d25 \(HTTP (\d+)\)$/, (_m, code) => `Permintaan ke upstream gagal (HTTP ${code})`],
]

const API_ERROR_RULES_ID: Array<[RegExp, string]> = [
  [/\u7528\u6237\u540d\u6216\u5bc6\u7801\u9519\u8bef/, 'Nama pengguna atau kata sandi salah'],
  [/\u767b\u5f55\u8bf7\u6c42\u8fc7\u4e8e\u9891\u7e41|\u8bf7\u6c42\u8fc7\u4e8e\u9891\u7e41/, 'Terlalu banyak permintaan. Coba lagi nanti'],
  [/\u5f53\u524d\u4e0d\u53ef\u7528\uff0c\u65e0\u6cd5\u8f6c\u6d3e/, 'Agen ini sedang tidak tersedia dan tidak bisa dialihkan'],
  [/\u9891\u9053\u5df2\u9759\u97f3/, 'Kanal dibisukan'],
  [/\u5df2\u5728\u9891\u9053\u4e2d/, 'Agen sudah ada di kanal ini'],
  [/\u5df2\u88ab\u5360\u7528/, 'Pengenal sudah dipakai'],
  [/\u6743\u9650\u4e0d\u8db3/, 'Izin tidak cukup'],
  [/\u4e0d\u5b58\u5728/, 'Sumber daya tidak ditemukan'],
]

type BackendLocale = 'zh-CN' | 'en-US' | 'id-ID'

const HAN = /[\u4e00-\u9fff\u3000-\u303f\uff00-\uffef]/
const COMPILED_RULES_ID: Array<[RegExp, string]> = BACKEND_RULES_ID.map(([pattern, template]) => [new RegExp(pattern), template])
const PUNCTUATION_ID: Array<[RegExp, string]> = [
  [/\u3001/g, ', '],
  [/\uff1b/g, '; '],
  [/\uff0c/g, ', '],
  [/\u3002/g, '. '],
  [/\uff1a/g, ': '],
  [/\uff08/g, ' ('],
  [/\uff09/g, ')'],
]

function normalizePunctuationId(text: string): string {
  let out = text
  for (const [pattern, replacement] of PUNCTUATION_ID) out = out.replace(pattern, replacement)
  return out.replace(/\s{2,}/g, ' ').replace(/\s+([,;:)])/g, '$1').replace(/\s+\.(?!\.)/g, '.').trim()
}

function localizeToIndonesian(text: string, depth = 0): string {
  const trimmed = text.trim()
  if (!trimmed || !HAN.test(trimmed) || depth > 4) return text
  if (BACKEND_EXACT_ID[trimmed]) return BACKEND_EXACT_ID[trimmed]
  if (EXACT_ID_EXTRA[trimmed]) return EXACT_ID_EXTRA[trimmed]
  for (const [pattern, formatter] of PATTERN_RULES_ID) {
    const match = trimmed.match(pattern)
    if (match) return formatter(...match)
  }
  for (const [pattern, template] of COMPILED_RULES_ID) {
    const match = trimmed.match(pattern)
    if (!match) continue
    const filled = template.replace(/([$@%])(\d)/g, (_m: string, kind: string, index: string) => {
      const part = match[Number(index)] ?? ''
      if (kind === '$') return part
      const translated = localizeToIndonesian(part, depth + 1)
      return kind === '%' ? translated.toLowerCase() : translated
    })
    const cleaned = normalizePunctuationId(filled)
    return /^[@%]/.test(template) ? cleaned.charAt(0).toUpperCase() + cleaned.slice(1) : cleaned
  }
  for (const [pattern, replacement] of API_ERROR_RULES_ID) {
    if (pattern.test(trimmed)) return replacement
  }
  if (trimmed.includes('\n') && depth < 2) {
    const mapped = text
      .split('\n')
      .map((line) => {
        const indent = line.match(/^\s*/)?.[0] ?? ''
        return indent + localizeToIndonesian(line.trim(), depth + 2)
      })
      .join('\n')
    if (mapped !== text) return BACKEND_LABELS_ID.reduce((acc, [from, to]) => acc.split(from).join(to), mapped)
  }
  let replaced = trimmed
  for (const [from, to] of BACKEND_LABELS_ID) replaced = replaced.split(from).join(to)
  if (replaced !== trimmed && !HAN.test(replaced)) return replaced
  // Pesan status atau error pendek yang belum punya padanan tidak boleh tampil Mandarin.
  // Konten panjang dari user atau agen tetap dipertahankan apa adanya.
  if (trimmed.length <= 160) return 'Terjadi kesalahan. Coba lagi'
  return replaced === trimmed ? text : replaced
}

export function localizeBackendTextFor(text: string, currentLocale: BackendLocale): string {
  if (currentLocale === 'zh-CN' || !text) return text
  if (currentLocale === 'id-ID') return localizeToIndonesian(text)
  const trimmed = text.trim()
  if (EXACT_MAP[trimmed]) return EXACT_MAP[trimmed]
  for (const [pattern, formatter] of PATTERN_RULES) {
    const match = trimmed.match(pattern)
    if (match) return formatter(...match)
  }
  for (const [pattern, replacement] of API_ERROR_RULES) {
    if (pattern.test(trimmed)) return replacement
  }
  return text
}
