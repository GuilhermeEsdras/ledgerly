<script setup lang="ts">
/**
 * Shows an amount in cents and counts up or down to a new value when it changes.
 * The animated value is rounded to whole cents on every frame, so the formatter never
 * receives a fraction. With reduced motion, it just jumps to the new value.
 */
const props = defineProps<{ cents: number }>()

const { money } = useI18n()
const reducedMotion = usePrefersReducedMotion()
const shown = ref(props.cents)
let frame = 0

watch(
  () => props.cents,
  (target, previous) => {
    cancelAnimationFrame(frame)
    if (reducedMotion.value || previous === undefined) {
      shown.value = target
      return
    }
    const from = shown.value
    const started = performance.now()
    const duration = 700
    const step = (now: number) => {
      const progress = Math.min(1, (now - started) / duration)
      const eased = 1 - Math.pow(1 - progress, 4)
      shown.value = Math.round(from + (target - from) * eased)
      if (progress < 1) frame = requestAnimationFrame(step)
    }
    frame = requestAnimationFrame(step)
  },
)

onBeforeUnmount(() => cancelAnimationFrame(frame))
</script>

<template>
  <span class="num">{{ money(shown) }}</span>
</template>
