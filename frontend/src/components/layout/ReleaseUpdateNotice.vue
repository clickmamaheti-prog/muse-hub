<script setup lang="ts">
import { ref, watch } from 'vue'
import { Download, Sparkles } from 'lucide-vue-next'
import catMascot from '@/assets/cat-mascot.png'
import { releaseNotificationsApi, type ReleaseNotification } from '@/api/releaseNotifications'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const notice = ref<ReleaseNotification | null>(null)
const busy = ref(false)

async function load() {
  if (!auth.token || !auth.user) {
    notice.value = null
    return
  }
  try {
    notice.value = await releaseNotificationsApi.unread()
  } catch {
    notice.value = null
  }
}

watch(() => auth.user?.id, load, { immediate: true })

async function dismiss() {
  if (!notice.value || busy.value) return
  busy.value = true
  try {
    await releaseNotificationsApi.markRead(notice.value.id)
    notice.value = null
  } catch {
    // Kartu tetap tampil bila server belum mencatat, supaya tidak hilang diam diam.
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <div
    v-if="notice"
    class="fixed inset-0 z-[90] flex items-end sm:items-center justify-center bg-[#07030f]/70 backdrop-blur-[3px] p-3"
    role="dialog"
    aria-modal="true"
    aria-label="Notif update Muse Hub"
  >
    <section class="w-full max-w-[430px] rounded-[28px] border border-fuchsia-400/60 bg-[#150b2e] text-white shadow-[0_0_45px_rgba(217,70,239,0.35)] p-5">
      <div class="flex items-start gap-4">
        <img :src="catMascot" alt="Logo kucing Muse Hub" class="h-16 w-16 shrink-0 rounded-2xl border border-fuchsia-400/70 object-cover" />
        <div class="min-w-0">
          <p class="inline-flex items-center gap-1.5 rounded-full border border-violet-400/50 bg-violet-500/15 px-2.5 py-1 text-[11px] font-semibold text-violet-200">
            <Sparkles class="h-3.5 w-3.5" />
            {{ notice.kind === 'apk' ? 'Update APK baru' : 'Update baru' }}
          </p>
          <h2 class="mt-2 text-xl font-bold leading-tight">{{ notice.title }}</h2>
        </div>
      </div>
      <p class="mt-4 whitespace-pre-line text-sm leading-6 text-violet-100/90">{{ notice.body }}</p>
      <p v-if="notice.kind === 'apk' && notice.apk_version" class="mt-2 text-xs text-fuchsia-200">
        Versi APK {{ notice.apk_version }}. Pasang manual sesudah download, Android tidak memasang otomatis.
      </p>
      <div class="mt-5 grid gap-2.5">
        <a
          v-if="notice.kind === 'apk' && notice.apk_url"
          :href="notice.apk_url"
          target="_blank"
          rel="noopener noreferrer"
          class="inline-flex min-h-[48px] items-center justify-center gap-2 rounded-2xl bg-gradient-to-r from-violet-500 to-pink-500 px-4 font-semibold text-white"
        >
          <Download class="h-4 w-4" /> Download APK
        </a>
        <button
          type="button"
          :disabled="busy"
          class="min-h-[48px] rounded-2xl bg-gradient-to-r from-violet-500 to-pink-500 px-4 font-semibold text-white disabled:opacity-60"
          :class="notice.kind === 'apk' && notice.apk_url ? 'from-[#2a1650] to-[#2a1650] border border-violet-400/50' : ''"
          @click="dismiss"
        >
          {{ busy ? 'Menyimpan...' : 'Mengerti' }}
        </button>
      </div>
    </section>
  </div>
</template>
