/** Reactive `prefers-reduced-motion: reduce`. Always false during SSR. */
export function usePrefersReducedMotion() {
  const reduced = ref(false)
  onMounted(() => {
    const query = window.matchMedia('(prefers-reduced-motion: reduce)')
    reduced.value = query.matches
    query.addEventListener('change', (event) => (reduced.value = event.matches))
  })
  return reduced
}
