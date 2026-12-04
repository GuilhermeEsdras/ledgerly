export interface Sparkline {
  line: string
  area: string
}

/**
 * SVG paths for a small balance chart. `values` go oldest to newest. A flat or single-point
 * series is drawn as a line through the middle, so the chart never collapses to nothing.
 */
export function buildSparkline(
  values: readonly number[],
  width: number,
  height: number,
  padding = 4,
): Sparkline | null {
  if (values.length === 0) return null
  const series = values.length === 1 ? [values[0]!, values[0]!] : [...values]
  const min = Math.min(...series)
  const max = Math.max(...series)
  const span = max - min
  const innerHeight = height - padding * 2
  const step = width / (series.length - 1)

  const points = series.map((value, index) => {
    const x = index * step
    const y = span === 0 ? height / 2 : padding + innerHeight - ((value - min) / span) * innerHeight
    return `${round(x)},${round(y)}`
  })

  const line = `M${points.join(' L')}`
  const area = `${line} L${round(width)},${height} L0,${height} Z`
  return { line, area }
}

function round(value: number): number {
  return Math.round(value * 100) / 100
}
