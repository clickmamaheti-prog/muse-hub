import { beforeEach, describe, expect, it } from 'vitest'
import { getStoredToken, setStoredToken } from '@/api/client'

describe('access token storage', () => {
  beforeEach(() => {
    sessionStorage.clear()
    localStorage.clear()
  })

  it('stores a new token in sessionStorage only', () => {
    setStoredToken('token-1')
    expect(sessionStorage.getItem('muse_access_token_v2')).toBe('token-1')
    expect(localStorage.getItem('muse_access_token')).toBeNull()
  })

  it('does not migrate a legacy token, forcing one clean sign in', () => {
    localStorage.setItem('muse_access_token', 'legacy-token')
    sessionStorage.setItem('muse_access_token', 'legacy-token')
    expect(getStoredToken()).toBe('')
    expect(sessionStorage.getItem('muse_access_token')).toBeNull()
    expect(localStorage.getItem('muse_access_token')).toBeNull()
  })

  it('clears both storage locations on logout', () => {
    sessionStorage.setItem('muse_access_token_v2', 'token-2')
    localStorage.setItem('muse_access_token', 'token-2')
    setStoredToken('')
    expect(sessionStorage.getItem('muse_access_token_v2')).toBeNull()
    expect(localStorage.getItem('muse_access_token')).toBeNull()
  })
})
