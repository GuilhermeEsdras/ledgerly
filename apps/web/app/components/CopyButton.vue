<script setup lang="ts">
const props = defineProps<{ text: string; label?: string }>()

const copied = ref(false)
let timer: ReturnType<typeof setTimeout> | undefined

async function copy() {
  try {
    await navigator.clipboard.writeText(props.text)
    copied.value = true
    clearTimeout(timer)
    timer = setTimeout(() => (copied.value = false), 1600)
  } catch {
    useToasts().show({ kind: 'error', title: 'Could not copy', message: props.text })
  }
}
</script>

<template>
  <button type="button" class="btn btn-sm" @click="copy">
    <span aria-live="polite">{{ copied ? 'Copied' : (label ?? 'Copy') }}</span>
  </button>
</template>
