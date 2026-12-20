<script setup lang="ts">import { LOCALE_LABELS, nextLocale, t as i18nText, useI18n } from '@/i18n'

import { onMounted, ref } from 'vue'
import { Lock, User, ArrowRight } from 'lucide-vue-next'
import { useAuthStore } from '@/stores/auth'
import { ApiError } from '@/api/client'
import { authApi } from '@/api/auth'
import catMascot from '@/assets/cat-mascot.png'

const auth = useAuthStore()
const { locale, toggleLocale } = useI18n()
const mode = ref<'login' | 'register'>('login')
const username = ref('')
const confirmPassword = ref('')
const password = ref('')
const loading = ref(false)
const errorMsg = ref('')
const passwordless = ref(false)

onMounted(async () => {
  try {
    passwordless.value = (await authApi.loginOptions()).passwordless
  } catch {
    passwordless.value = false
  }
})

function switchMode(next: 'login' | 'register') {
  mode.value = next
  password.value = ''
  confirmPassword.value = ''
  errorMsg.value = ''
}

async function onSubmit() {
  if (!username.value.trim() || !password.value) {
    errorMsg.value = i18nText("layout.0056")
    return
  }
  if (mode.value === 'register' && password.value !== confirmPassword.value) {
    errorMsg.value = i18nText("layout.0085")
    return
  }
  loading.value = true
  errorMsg.value = ''
  try {
    if (mode.value === 'register') {
      await auth.register(username.value.trim(), password.value, confirmPassword.value)
    } else {
      await auth.login(username.value.trim(), password.value)
    }
  } catch (err) {
    errorMsg.value = err instanceof ApiError ? err.message : i18nText(mode.value === 'register' ? "layout.0086" : "layout.0057")
  } finally {
    loading.value = false
  }
}

async function onPasswordless() {
  loading.value = true
  errorMsg.value = ''
  try {
    await auth.passwordlessLogin()
  } catch (err) {
    errorMsg.value = err instanceof ApiError ? err.message : i18nText("layout.0058")
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="login-shell min-h-screen flex items-center justify-center p-4 sm:p-6">
    <button
      type="button"
      class="fixed top-4 right-4 z-10 h-9 px-4 rounded-full border border-violet-400/40 bg-[#17102e]/90 text-xs font-semibold text-violet-100 shadow-[0_0_18px_rgba(168,85,247,0.25)] hover:bg-[#221545]"
      :aria-label="$t('common.10307')"
      @click="toggleLocale"
    >{{ LOCALE_LABELS[nextLocale(locale)] }}</button>
    <div class="login-card w-full max-w-[430px] rounded-[28px] p-[1px]">
      <div class="rounded-[27px] bg-[#120b28]/95 px-6 py-8 sm:px-9 sm:py-10 space-y-7 shadow-[0_24px_70px_rgba(0,0,0,0.55)]">
        <div class="space-y-3 text-center">
          <div class="mx-auto w-24 h-24 rounded-[26px] p-[2px] bg-gradient-to-br from-violet-500 via-fuchsia-500 to-pink-500 shadow-[0_0_28px_rgba(217,70,239,0.45)]">
            <img :src="catMascot" alt="Maskot Muse Hub" class="w-full h-full rounded-[24px] object-cover" />
          </div>
          <h1 class="text-[28px] leading-tight font-bold tracking-tight text-white">Muse Hub</h1>
          <p class="text-sm leading-relaxed text-violet-200/75">{{ $t('layout.0059') }}</p>
        </div>

        <form class="space-y-4" @submit.prevent="onSubmit">
          <div class="space-y-1.5">
            <label class="block text-xs font-semibold text-violet-100/90">{{ $t('layout.0060') }}</label>
            <div class="login-input flex items-center gap-2.5 px-3.5 h-12 rounded-2xl border border-violet-400/35 bg-[#0b0620] focus-within:border-fuchsia-400 focus-within:ring-2 focus-within:ring-fuchsia-500/30">
              <User class="w-4 h-4 text-violet-300 shrink-0" />
              <input
                v-model="username"
                type="text"
                autocomplete="username"
                :placeholder="$t('layout.0076')"
                class="w-full text-[16px] sm:text-sm text-white placeholder:text-violet-200/40 focus:outline-none bg-transparent"
              />
            </div>
          </div>

          <div class="space-y-1.5">
            <label class="block text-xs font-semibold text-violet-100/90">{{ $t('layout.0061') }}</label>
            <div class="login-input flex items-center gap-2.5 px-3.5 h-12 rounded-2xl border border-violet-400/35 bg-[#0b0620] focus-within:border-fuchsia-400 focus-within:ring-2 focus-within:ring-fuchsia-500/30">
              <Lock class="w-4 h-4 text-violet-300 shrink-0" />
              <input
                v-model="password"
                type="password"
                :autocomplete="mode === 'register' ? 'new-password' : 'current-password'"
                :placeholder="$t('common.10301')"
                class="w-full text-[16px] sm:text-sm text-white placeholder:text-violet-200/40 focus:outline-none bg-transparent"
              />
            </div>
          </div>

          <div v-if="mode === 'register'" class="space-y-1.5">
            <label class="block text-xs font-semibold text-violet-100/90">{{ $t('layout.0081') }}</label>
            <div class="login-input flex items-center gap-2.5 px-3.5 h-12 rounded-2xl border border-violet-400/35 bg-[#0b0620] focus-within:border-fuchsia-400 focus-within:ring-2 focus-within:ring-fuchsia-500/30">
              <Lock class="w-4 h-4 text-violet-300 shrink-0" />
              <input
                v-model="confirmPassword"
                type="password"
                autocomplete="new-password"
                :placeholder="$t('layout.0082')"
                class="w-full text-[16px] sm:text-sm text-white placeholder:text-violet-200/40 focus:outline-none bg-transparent"
              />
            </div>
            <p class="text-[11px] leading-relaxed text-violet-200/60">{{ $t('layout.0087') }}</p>
          </div>

          <p v-if="errorMsg" class="text-xs text-rose-100 bg-rose-500/15 border border-rose-400/30 px-3.5 py-2.5 rounded-2xl">
            {{ errorMsg }}
          </p>

          <button
            type="submit"
            :disabled="loading"
            class="w-full h-12 rounded-2xl bg-gradient-to-r from-violet-600 via-fuchsia-500 to-pink-500 hover:brightness-110 disabled:opacity-60 text-white text-sm font-bold flex items-center justify-center gap-1.5 transition shadow-[0_10px_28px_rgba(217,70,239,0.35)]"
          >
            <span>{{ loading ? $t(mode === 'register' ? 'layout.0084' : 'layout.0062') : $t(mode === 'register' ? 'layout.0083' : 'layout.0063') }}</span>
            <ArrowRight class="w-4 h-4" />
          </button>

          <button
            v-if="passwordless && mode === 'login'"
            type="button"
            :disabled="loading"
            class="w-full h-12 rounded-2xl border border-violet-400/35 bg-violet-500/10 hover:bg-violet-500/20 disabled:opacity-60 text-violet-50 text-sm font-semibold"
            @click="onPasswordless"
          >{{ $t('layout.0064') }}</button>
        </form>

        <p class="text-center text-xs text-violet-200/65">
          {{ mode === 'login' ? $t('layout.0077') : $t('layout.0079') }}
          <button
            type="button"
            class="font-bold text-fuchsia-300 hover:text-pink-300 hover:underline"
            @click="switchMode(mode === 'login' ? 'register' : 'login')"
          >{{ mode === 'login' ? $t('layout.0078') : $t('layout.0080') }}</button>
        </p>
      </div>
    </div>
  </div>
</template>

<style scoped>
.login-shell {
  background:
    radial-gradient(720px 460px at 18% -8%, rgba(124, 58, 237, 0.42), transparent 62%),
    radial-gradient(640px 440px at 88% 108%, rgba(236, 72, 153, 0.28), transparent 60%),
    linear-gradient(160deg, #07031a 0%, #100826 52%, #050210 100%);
}
.login-card {
  background: linear-gradient(145deg, rgba(167, 139, 250, 0.95), rgba(217, 70, 239, 0.85) 48%, rgba(236, 72, 153, 0.95));
  box-shadow: 0 0 42px rgba(168, 85, 247, 0.32), 0 28px 80px rgba(0, 0, 0, 0.6);
}
.login-input {
  transition: border-color 160ms ease, box-shadow 160ms ease;
}
</style>
