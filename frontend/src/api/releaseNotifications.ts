import { apiRequest } from './client'

export interface ReleaseNotification {
  id: number
  release_key: string
  kind: 'server' | 'apk'
  title: string
  body: string
  apk_url: string | null
  apk_version: string | null
  published_at: string
}

export interface ReleaseNotificationCreate {
  kind: 'server' | 'apk'
  title: string
  body: string
  apk_url?: string | null
  apk_version?: string | null
}

export const releaseNotificationsApi = {
  unread: () => apiRequest<ReleaseNotification | null>('/api/release-notifications/unread'),
  markRead: (id: number) =>
    apiRequest<{ notification_id: number; read: boolean }>(`/api/release-notifications/${id}/read`, {
      method: 'POST',
    }),
  publish: (payload: ReleaseNotificationCreate) =>
    apiRequest<ReleaseNotification>('/api/release-notifications', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
}
