import { describe, expect, it } from 'vitest'
import { staleNotice } from './freshness'

const formatTime = (iso) => iso

describe('staleNotice', () => {
  it('says nothing when conditions are fresh', () => {
    expect(staleNotice({ stale: false, checked_at: '2026-12-02T01:30:00Z' }, formatTime)).toBeNull()
  })

  it('gives the last check time when conditions are stale', () => {
    expect(staleNotice({ stale: true, checked_at: '2026-12-02T01:30:00Z' }, formatTime)).toBe(
      'These conditions may be out of date. The feed was last checked at 2026-12-02T01:30:00Z.'
    )
  })

  it('says the feed has not been checked when there is no check time', () => {
    expect(staleNotice({ stale: true, checked_at: null }, formatTime)).toBe(
      'These conditions may be out of date. The feed has not been checked yet.'
    )
  })

  it('says nothing when an older backend sends no stale flag', () => {
    expect(staleNotice({ updated_at: '2026-12-02T01:30:00Z' }, formatTime)).toBeNull()
  })
})
