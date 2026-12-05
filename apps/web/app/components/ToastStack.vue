<script setup lang="ts">
const { toasts, dismiss } = useToasts()
const { t } = useI18n()
</script>

<template>
  <div class="stack" role="status" aria-live="polite">
    <TransitionGroup name="toast">
      <div v-for="toast in toasts" :key="toast.id" class="toast" :class="toast.kind">
        <span class="dot" aria-hidden="true" />
        <div class="body">
          <p class="title">{{ toast.title }}</p>
          <p v-if="toast.message" class="message">{{ toast.message }}</p>
        </div>
        <button class="close" type="button" :aria-label="t('common.dismiss')" @click="dismiss(toast.id)">
          ×
        </button>
      </div>
    </TransitionGroup>
  </div>
</template>

<style scoped>
.stack {
  position: fixed;
  right: 20px;
  bottom: 20px;
  z-index: 50;
  display: grid;
  gap: 10px;
  width: min(380px, calc(100vw - 40px));
}

.toast {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 14px 14px 14px 16px;
  border: 1px solid var(--hairline-strong);
  border-radius: 16px;
  background: rgba(17, 19, 28, 0.92);
  backdrop-filter: blur(16px);
  box-shadow: 0 20px 50px -20px rgba(0, 0, 0, 0.8);
}

.dot {
  flex: none;
  width: 8px;
  height: 8px;
  margin-top: 7px;
  border-radius: 50%;
  background: var(--sky);
}

.success .dot {
  background: var(--in);
  box-shadow: 0 0 12px var(--in);
}

.error .dot {
  background: var(--out);
  box-shadow: 0 0 12px var(--out);
}

.body {
  flex: 1;
}

.title {
  font-weight: 600;
}

.message {
  color: var(--muted);
  font-size: 13px;
}

.close {
  border: 0;
  background: none;
  color: var(--muted);
  font-size: 20px;
  line-height: 1;
  cursor: pointer;
}

.toast-enter-active,
.toast-leave-active {
  transition:
    opacity var(--duration-ui) var(--ease-out),
    transform var(--duration-ui) var(--ease-out);
}

.toast-enter-from,
.toast-leave-to {
  opacity: 0;
  transform: translateY(12px) scale(0.98);
}
</style>
