import { describe, expect, it } from 'vitest'
import { buildSparkline } from '../app/utils/sparkline'

describe('buildSparkline', () => {
  it('returns null without data', () => {
    expect(buildSparkline([], 100, 40)).toBeNull()
  })

  it('maps the lowest value to the bottom and the highest to the top', () => {
    const chart = buildSparkline([0, 100], 100, 40, 0)
    expect(chart!.line).toBe('M0,40 L100,0')
    expect(chart!.area).toBe('M0,40 L100,0 L100,40 L0,40 Z')
  })

  it('draws a flat or single value through the middle', () => {
    expect(buildSparkline([5], 100, 40)!.line).toBe('M0,20 L100,20')
    expect(buildSparkline([5, 5, 5], 100, 40)!.line).toBe('M0,20 L50,20 L100,20')
  })
})
