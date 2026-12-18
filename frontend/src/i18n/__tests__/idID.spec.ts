import { afterEach, describe, expect, it } from 'vitest'
import zhCN from '../locales/zh-CN'
import idID from '../locales/id-ID'
import { BACKEND_EXACT_ID, BACKEND_RULES_ID } from '../backendTextId'
import { dateLocale, fw, isYoloNotice, locale, localizeBackendText, setLocale, t } from '../index'
import { formatTokenAmount } from '@/utils/quota'

const han = /[\u4e00-\u9fff]/
const placeholders = (value: string): string => (value.match(/\{\w+\}/g) ?? []).sort().join()

describe('id-ID', () => {
  afterEach(() => setLocale('zh-CN'))

  it('has the same keys as zh-CN, no empty values, and no Chinese characters', () => {
    expect(Object.keys(idID).sort()).toEqual(Object.keys(zhCN).sort())
    expect(Object.values(idID).filter((v) => typeof v !== 'string' || !v.trim())).toEqual([])
    expect(Object.values(idID).filter((v) => han.test(v))).toEqual([])
  })

  it('keeps the same placeholders as the source text', () => {
    const broken = Object.keys(zhCN).filter(
      (key) => placeholders((idID as Record<string, string>)[key]) !== placeholders((zhCN as Record<string, string>)[key]),
    )
    expect(broken).toEqual([])
  })

  it('uses no hyphen or dash between letters in visible text', () => {
    const allowed = /https?:\/\/\S+|\S+\/\S+|[a-z_]+-[a-z_]+|Ctrl\S+/g
    const offenders = Object.entries(idID).filter(([, v]) => /[A-Za-z]-[A-Za-z]|[\u2014\u2013]/.test(v.replace(allowed, ' ')))
    expect(offenders).toEqual([])
  })

  it('switches the UI, document language, and dates to Indonesian', () => {
    setLocale('id-ID')
    expect(locale.value).toBe('id-ID')
    expect(document.documentElement.lang).toBe('id-ID')
    expect(document.title).toContain('Ruang Kerja Multiagen')
    expect(t('common.10302', { count: 3 })).toBe('· 3 offline')
    expect(dateLocale()).toBe('id-ID')
    expect(formatTokenAmount(150_000_000)).toMatch(/jt|150/)
  })

  it('translates backend messages to Indonesian', () => {
    setLocale('id-ID')
    expect(localizeBackendText('用户名或密码错误')).toBe('Nama pengguna atau kata sandi salah')
    expect(localizeBackendText('排队中（第 2 位）')).toBe('Antre (nomor 2)')
    expect(localizeBackendText('任务不存在')).toBe('Tugas tidak ditemukan')
    expect(localizeBackendText('Pesan tidak dikenal')).toBe('Pesan tidak dikenal')
  })

  it('has no empty or Chinese backend translations', () => {
    expect(Object.values(BACKEND_EXACT_ID).filter((v) => !v.trim() || han.test(v))).toEqual([])
  })

  it('translates dynamic backend messages with rules', () => {
    setLocale('id-ID')
    const cases: Array<[string, string]> = [
      ['\u5f53\u524d\u7a7a\u95f2\uff0c\u4f1a\u6392\u961f\u6267\u884c', 'Saat ini senggang, tugas akan antre'],
      ['\u5f53\u524d\u79bb\u7ebf\uff0c\u4e0d\u53ef\u6d3e\u53d1', 'Saat ini offline, tidak bisa dikirimi tugas'],
      ['\u5df2\u6709 3 \u6761\u8fdb\u884c\u4e2d/\u6392\u961f\u4efb\u52a1', 'Sudah ada 3 tugas berjalan atau antre'],
      ['\u66f4\u65b0\u601d\u8003\u6df1\u5ea6\u5931\u8d25\uff1atimeout', 'Perbarui kedalaman berpikir gagal: timeout'],
      ['\u6b63\u5728\u6d4f\u89c8\u5668\u64cd\u4f5c: \u70b9\u51fb', 'Mengoperasikan peramban: Klik'],
      ['\u7b2c3\u6b65', 'Langkah 3'],
      ['\u2699\ufe0f', '\u2699\ufe0f'],
      ['\u5b9a\u65f6\u63d0\u9192\uff1a\u559d\u6c34', 'Pengingat terjadwal: \u559d\u6c34'],
    ]
    for (const [input, expected] of cases) expect(localizeBackendText(input)).toBe(expected)
    expect(localizeBackendText('Server error 500')).toBe('Server error 500')
  })

  it('leaves no Chinese in translations of every static backend message', () => {
    setLocale('id-ID')
    const leftovers = Object.keys(BACKEND_EXACT_ID).filter((key) => han.test(localizeBackendText(key)))
    expect(leftovers).toEqual([])
    expect(BACKEND_RULES_ID.length).toBeGreaterThan(50)
  })

  it('keeps the same output for zh-CN and recognises YOLO notices in any locale', () => {
    setLocale('zh-CN')
    expect(localizeBackendText('\u4efb\u52a1 7 \u4e0d\u5b58\u5728')).toBe('\u4efb\u52a1 7 \u4e0d\u5b58\u5728')
    expect(isYoloNotice('\ud83d\udee1\ufe0f YOLO \u81ea\u52a8\u653e\u884c\uff1aWebsite: example.com')).toBe(true)
    expect(isYoloNotice('Halo')).toBe(false)
  })

  it('translates the whole handshake prompt line by line and keeps URLs, tokens, and indentation', () => {
    setLocale('id-ID')
    const prompt = [
      '\u4f60\u662f @bot1\uff08Bot Satu\uff09\uff0cMuse Hub \u7684\u5916\u90e8\u667a\u80fd\u4f53\u3002',
      'API Base URL: https://hub.example.com',
      'Agent Token: tok_123',
      '',
      '\u3010\u9996\u6b21\u63e1\u624b\u3011POST https://hub.example.com/api/agent-bridge/handshake',
      '  \u957f\u8f6e\u8be2: GET https://hub.example.com/api/agent-bridge/poll?timeout=25',
    ].join('\n')
    const out = localizeBackendText(prompt)
    expect(han.test(out)).toBe(false)
    expect(out).toContain('Kamu adalah @bot1 (Bot Satu), agen eksternal Muse Hub.')
    expect(out).toContain('Agent Token: tok_123')
    expect(out).toContain('[Handshake pertama] POST https://hub.example.com/api/agent-bridge/handshake')
    expect(out).toContain('  Long polling: GET https://hub.example.com/api/agent-bridge/poll?timeout=25')
  })

  it('converts fullwidth punctuation for non Chinese UI only', () => {
    setLocale('id-ID')
    expect(fw('\uff08a\uff09\u3001b\uff1ac\u3002')).toBe(' (a), b: c.')
    setLocale('zh-CN')
    expect(fw('\uff08a\uff09\u3001b')).toBe('\uff08a\uff09\u3001b')
  })
})
