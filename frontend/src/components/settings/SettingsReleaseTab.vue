<script setup lang="ts">
import { ref } from 'vue'
import { BellRing } from 'lucide-vue-next'
import { releaseNotificationsApi } from '@/api/releaseNotifications'
import { ApiError } from '@/api/client'

const emit = defineEmits<{
  (e: 'toast', payload: { text: string; tone: 'info' | 'success' | 'error' }): void
}>()

const kind = ref<'server' | 'apk'>('server')
const title = ref('')
const body = ref('')
const apkUrl = ref('')
const apkVersion = ref('')
const saving = ref(false)

async function publish() {
  if (saving.value) return
  saving.value = true
  try {
    await releaseNotificationsApi.publish({
      kind: kind.value,
      title: title.value.trim(),
      body: body.value.trim(),
      apk_url: kind.value === 'apk' ? apkUrl.value.trim() : null,
      apk_version: kind.value === 'apk' ? apkVersion.value.trim() || null : null,
    })
    title.value = ''
    body.value = ''
    apkUrl.value = ''
    apkVersion.value = ''
    emit('toast', { text: 'Notif update diterbitkan ke semua user', tone: 'success' })
  } catch (err) {
    emit('toast', { text: err instanceof ApiError ? err.message : 'Gagal menerbitkan notif update', tone: 'error' })
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <section class="p-4 rounded-xl border border-[#EAEAEF] bg-[#FAFAFB] space-y-3">
    <div class="flex items-center gap-1.5 font-semibold text-[13px] text-[#111113]">
      <BellRing class="w-4 h-4 text-[#52525B]" /> Terbitkan notif update
    </div>
    <p class="text-[11px] leading-5 text-[#52525B]">
      User melihat notif ini sekali saat membuka aplikasi. Update menu server tidak perlu update APK.
      Pilih APK hanya bila ada file APK baru yang harus didownload manual.
    </p>
    <div class="grid grid-cols-2 gap-2">
      <button type="button" class="min-h-[42px] rounded-xl border font-medium" :class="kind === 'server' ? 'border-violet-500 bg-violet-50 text-violet-700' : 'border-[#EAEAEF] bg-white text-[#52525B]'" @click="kind = 'server'">Update server</button>
      <button type="button" class="min-h-[42px] rounded-xl border font-medium" :class="kind === 'apk' ? 'border-pink-500 bg-pink-50 text-pink-700' : 'border-[#EAEAEF] bg-white text-[#52525B]'" @click="kind = 'apk'">Update APK</button>
    </div>
    <input v-model="title" type="text" maxlength="160" placeholder="Judul update, contoh Menu baru sudah live" class="w-full px-3 py-2.5 rounded-xl border border-[#EAEAEF] bg-white text-[16px] sm:text-[14px] focus:outline-none focus:border-violet-500" />
    <textarea v-model="body" rows="4" maxlength="2000" placeholder="Ringkasan fitur baru untuk user" class="w-full px-3 py-2.5 rounded-xl border border-[#EAEAEF] bg-white text-[16px] sm:text-[14px] focus:outline-none focus:border-violet-500" />
    <template v-if="kind === 'apk'">
      <input v-model="apkUrl" type="url" placeholder="Tautan download APK HTTPS" class="w-full px-3 py-2.5 rounded-xl border border-[#EAEAEF] bg-white text-[16px] sm:text-[14px] focus:outline-none focus:border-pink-500" />
      <input v-model="apkVersion" type="text" maxlength="40" placeholder="Versi APK, contoh 1.2" class="w-full px-3 py-2.5 rounded-xl border border-[#EAEAEF] bg-white text-[16px] sm:text-[14px] focus:outline-none focus:border-pink-500" />
    </template>
    <button type="button" :disabled="saving || title.trim().length < 3 || body.trim().length < 3 || (kind === 'apk' && !apkUrl.trim().startsWith('https://'))" class="min-h-[44px] w-full rounded-xl bg-gradient-to-r from-violet-500 to-pink-500 px-4 font-semibold text-white disabled:opacity-50" @click="publish">
      {{ saving ? 'Menerbitkan...' : 'Terbitkan ke semua user' }}
    </button>
  </section>
</template>
