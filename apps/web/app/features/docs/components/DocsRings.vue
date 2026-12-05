<script setup lang="ts">
/**
 * The four layers as nested rings, drawn with HTML so the labels stay real, translatable text.
 * Layers come innermost first; each ring wraps the next one in.
 */
defineProps<{ layers: { name: string; path: string }[] }>()
</script>

<template>
  <figure class="rings" aria-hidden="true">
    <div class="ring r3">
      <span class="label">{{ layers[3]?.name }}</span>
      <div class="ring r2">
        <span class="label">{{ layers[2]?.name }}</span>
        <div class="ring r1">
          <span class="label">{{ layers[1]?.name }}</span>
          <div class="ring r0">
            <span class="label core">{{ layers[0]?.name }}</span>
          </div>
        </div>
      </div>
    </div>
  </figure>
</template>

<style scoped>
.rings {
  margin: 8px 0;
}

.ring {
  display: grid;
  justify-items: center;
  gap: 8px;
  padding: 12px clamp(10px, 3vw, 28px) clamp(14px, 3vw, 26px);
  border: 1px solid var(--hairline-strong);
  border-radius: 28px;
}

.r3 {
  background: rgba(56, 189, 248, 0.05);
}

.r2 {
  width: 100%;
  background: rgba(56, 189, 248, 0.06);
}

.r1 {
  width: 100%;
  background: rgba(139, 92, 246, 0.1);
}

.r0 {
  width: 100%;
  padding: clamp(18px, 4vw, 32px);
  border-color: rgba(196, 181, 253, 0.5);
  background: rgba(139, 92, 246, 0.22);
  box-shadow: 0 0 40px -10px rgba(139, 92, 246, 0.6);
}

.label {
  color: var(--muted);
  font: 600 var(--text-xs) var(--mono);
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.core {
  color: var(--text);
  font-size: var(--text-sm);
}
</style>
