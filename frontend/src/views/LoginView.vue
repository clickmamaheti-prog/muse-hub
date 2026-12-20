<script setup lang="ts">import { LOCALE_LABELS, nextLocale, t as i18nText, useI18n } from '@/i18n'

import { onMounted, ref } from 'vue'
import { Lock, User, ArrowRight } from 'lucide-vue-next'
import { useAuthStore } from '@/stores/auth'
import { ApiError } from '@/api/client'
import { authApi } from '@/api/auth'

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
  <div class="min-h-screen bg-[#F5F6F7] flex items-center justify-center p-4">
    <button
      type="button"
      class="fixed top-4 right-4 z-10 h-8 px-3 rounded-lg border border-[#DEE0E3] bg-white text-xs font-medium text-[#52525B] hover:bg-[#F5F6F7]"
      :aria-label="$t('common.10307')"
      @click="toggleLocale"
    >{{ LOCALE_LABELS[nextLocale(locale)] }}</button>
    <div class="w-full max-w-[400px] bg-white rounded-2xl border border-[#DEE0E3] shadow-sm p-8 space-y-6">
      <div class="space-y-2 text-center">
        <div class="w-12 h-12 mx-auto rounded-xl bg-[#18181B] text-white font-bold text-xl flex items-center justify-center shadow-sm">
          M
        </div>
        <h1 class="text-xl font-semibold text-[#18181B]">Muse Hub</h1>
        <p class="text-xs text-[#8F959E]">{{ $t('layout.0059') }}</p>
      </div>

      <form class="space-y-4" @submit.prevent="onSubmit">
        <div class="space-y-1.5">
          <label class="block text-xs font-medium text-[#646A73]">{{ $t('layout.0060') }}</label>
          <div class="flex items-center gap-2 px-3 h-10 rounded-lg border border-[#DEE0E3] focus-within:border-[#18181B] focus-within:ring-2 focus-within:ring-[#18181B]/15 bg-white">
            <User class="w-4 h-4 text-[#8F959E] shrink-0" />
            <input
              v-model="username"
              type="text"
              autocomplete="username"
              :placeholder="$t('layout.0076')"
              class="w-full text-[16px] sm:text-sm text-[#18181B] focus:outline-none bg-transparent"
            />
          </div>
        </div>

        <div class="space-y-1.5">
          <label class="block text-xs font-medium text-[#646A73]">{{ $t('layout.0061') }}</label>
          <div class="flex items-center gap-2 px-3 h-10 rounded-lg border border-[#DEE0E3] focus-within:border-[#18181B] focus-within:ring-2 focus-within:ring-[#18181B]/15 bg-white">
            <Lock class="w-4 h-4 text-[#8F959E] shrink-0" />
            <input
              v-model="password"
              type="password"
              :autocomplete="mode === 'register' ? 'new-password' : 'current-password'"
              :placeholder="$t('common.10301')"
              class="w-full text-[16px] sm:text-sm text-[#18181B] focus:outline-none bg-transparent"
            />
          </div>
        </div>

        <div v-if="mode === 'register'" class="space-y-1.5">
          <label class="block text-xs font-medium text-[#646A73]">{{ $t('layout.0081') }}</label>
          <div class="flex items-center gap-2 px-3 h-10 rounded-lg border border-[#DEE0E3] focus-within:border-[#18181B] focus-within:ring-2 focus-within:ring-[#18181B]/15 bg-white">
            <Lock class="w-4 h-4 text-[#8F959E] shrink-0" />
            <input
              v-model="confirmPassword"
              type="password"
              autocomplete="new-password"
              :placeholder="$t('layout.0082')"
              class="w-full text-[16px] sm:text-sm text-[#18181B] focus:outline-none bg-transparent"
            />
          </div>
          <p class="text-[11px] leading-relaxed text-[#8F959E]">{{ $t('layout.0087') }}</p>
        </div>

        <p v-if="errorMsg" class="text-xs text-[#F54A45] bg-[#FEECEB] px-3 py-2 rounded-lg">
          {{ errorMsg }}
        </p>

        <button
          type="submit"
          :disabled="loading"
          class="w-full h-10 rounded-lg bg-[#18181B] hover:bg-[#27272A] disabled:opacity-60 text-white text-sm font-medium flex items-center justify-center gap-1.5 transition"
        >
          <span>{{ loading ? $t(mode === 'register' ? 'layout.0084' : 'layout.0062') : $t(mode === 'register' ? 'layout.0083' : 'layout.0063') }}</span>
          <ArrowRight class="w-4 h-4" />
        </button>

        <button
          v-if="passwordless && mode === 'login'"
          type="button"
          :disabled="loading"
          class="w-full h-10 rounded-lg border border-[#DEE0E3] hover:bg-[#F5F6F7] disabled:opacity-60 text-[#18181B] text-sm font-medium"
          @click="onPasswordless"
        >{{ $t('layout.0064') }}</button>
      </form>

      <p class="text-center text-xs text-[#8F959E]">
        {{ mode === 'login' ? $t('layout.0077') : $t('layout.0079') }}
        <button
          type="button"
          class="font-semibold text-[#18181B] hover:underline"
          @click="switchMode(mode === 'login' ? 'register' : 'login')"
        >{{ mode === 'login' ? $t('layout.0078') : $t('layout.0080') }}</button>
      </p>
    </div>
  </div>
</template>
