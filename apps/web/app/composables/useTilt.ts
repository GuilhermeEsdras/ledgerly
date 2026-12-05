/**
 * 3D tilt that follows the pointer, with a glare that follows the cursor.
 *
 * Writes four CSS variables on the element (--rx, --ry rotations in degrees, --gx, --gy glare
 * offset in px) at most once per frame; the stylesheet turns them into `transform`s only, so
 * the browser composites the motion without layout or paint. On pointerleave the variables go
 * back to zero and a CSS transition (with the identity's ease-out) brings the card home.
 *
 * Off for touch screens (`pointer: coarse`: there is no hover to follow) and with
 * `prefers-reduced-motion`. Both are re-checked live, so changing the OS setting applies at once.
 */
export function useTilt(target: Ref<HTMLElement | null>, maxDegrees = 10) {
  const active = ref(false)
  let frame = 0
  let queries: MediaQueryList[] = []

  function enabled(): boolean {
    return queries.length > 0 && !queries.some((query) => query.matches)
  }

  function write(rx: number, ry: number, gx: number, gy: number) {
    const el = target.value
    if (!el) return
    el.style.setProperty('--rx', `${rx.toFixed(2)}deg`)
    el.style.setProperty('--ry', `${ry.toFixed(2)}deg`)
    el.style.setProperty('--gx', `${gx.toFixed(1)}px`)
    el.style.setProperty('--gy', `${gy.toFixed(1)}px`)
  }

  function onMove(event: PointerEvent) {
    if (!enabled() || event.pointerType === 'touch') return
    const el = target.value
    if (!el) return
    const { clientX, clientY } = event
    cancelAnimationFrame(frame)
    frame = requestAnimationFrame(() => {
      const box = el.getBoundingClientRect()
      // -0.5 .. 0.5 from the center of the card.
      const x = (clientX - box.left) / box.width - 0.5
      const y = (clientY - box.top) / box.height - 0.5
      active.value = true
      // Pointer to the right turns the card around Y; pointer down tips it around X.
      write(-y * 2 * maxDegrees, x * 2 * maxDegrees, x * box.width, y * box.height)
    })
  }

  function onLeave() {
    cancelAnimationFrame(frame)
    active.value = false
    write(0, 0, 0, 0)
  }

  onMounted(() => {
    queries = ['(pointer: coarse)', '(prefers-reduced-motion: reduce)'].map((media) =>
      window.matchMedia(media),
    )
    for (const query of queries) query.addEventListener('change', onLeave)
  })

  onBeforeUnmount(() => {
    cancelAnimationFrame(frame)
    for (const query of queries) query.removeEventListener('change', onLeave)
  })

  return { active, onMove, onLeave }
}
