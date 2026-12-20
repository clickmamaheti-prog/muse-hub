import { nativeProfile, type AvatarState } from '@/api/voiceAvatarDiag'
import { useAuthStore } from '@/stores/auth'

const cache = new Map<number, AvatarState>()
const inFlight = new Map<number, Promise<AvatarState | null>>()

/** One native-profile read per agent is shared by the list and the chat feed. */
export function loadAgentAvatar(agentId: number): Promise<AvatarState | null> {
  try { if (!useAuthStore().isAdmin) return Promise.resolve(null) } catch { return Promise.resolve(null) }
  const cached = cache.get(agentId)
  if (cached) return Promise.resolve(cached)
  const existing = inFlight.get(agentId)
  if (existing) return existing
  const pending = nativeProfile(agentId)
    .then((bundle) => {
      cache.set(agentId, bundle.avatar)
      return bundle.avatar
    })
    .catch(() => null)
    .finally(() => inFlight.delete(agentId))
  inFlight.set(agentId, pending)
  return pending
}

export function clearAgentAvatarCache(): void {
  cache.clear()
  inFlight.clear()
}
