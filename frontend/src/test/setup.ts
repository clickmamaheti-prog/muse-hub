import { config } from '@vue/test-utils'
import { fw, localizeBackendText, setLocale, t } from '@/i18n'

// Tes lama memakai teks zh-CN. Default aplikasi id-ID diuji terpisah.
setLocale('zh-CN')

config.global.mocks = {
  ...(config.global.mocks ?? {}),
  $t: t,
  $bt: localizeBackendText,
  $fw: fw,
}
