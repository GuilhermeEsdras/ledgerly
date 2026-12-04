<script setup lang="ts">
const props = defineProps<{ text: string; label?: string }>()

const { t } = useI18n()
const copied = ref(false)
let timer: ReturnType<typeof setTimeout> | undefined

async function copy() {
  try {
    await navigator.clipboard.writeText(props.text)
    copied.value = true
    clearTimeout(timer)
    timer = setTimeout(() => (copied.value = false), 1600)
  } catch {
    useToasts().show({ kind: 'error', title: t('common.copyFailed'), message: props.text })
  }
}
</script>

<template>
  <button type="button" class="btn btn-sm" @click="copy">
    <span aria-live="polite">{{ copied ? t('common.copied') : (label ?? t('common.copy')) }}</span>
  </button>
</template>
