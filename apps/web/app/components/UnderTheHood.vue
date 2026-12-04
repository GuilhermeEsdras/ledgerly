<script setup lang="ts">
import type { RequestLogEntry } from '~/composables/useWalletApi'

defineProps<{ entries: RequestLogEntry[]; canReplay: boolean; busy: boolean }>()
defineEmits<{ replay: []; race: [] }>()

function statusClass(entry: RequestLogEntry): string {
  if (entry.status === null) return 'fail'
  if (entry.status >= 400) return 'warn'
  return 'ok'
}
</script>

<template>
  <section class="card hood rise" style="--i: 3" aria-labelledby="hood-title">
    <header>
      <p class="eyebrow">Under the hood</p>
      <h2 id="hood-title">See the safety rules work</h2>
      <p class="muted intro">
        Every write carries an <span class="mono">Idempotency-Key</span>, and balances are
        changed inside a locked database transaction. Try to break them:
      </p>
    </header>

    <div class="demos">
      <button type="button" class="btn demo" :disabled="!canReplay || busy" @click="$emit('replay')">
        <strong>Send the last operation again</strong>
        <span>Same key. The API replays its first answer, and the balance doesn't move.</span>
      </button>
      <button type="button" class="btn demo" :disabled="busy" @click="$emit('race')">
        <strong>Race two withdrawals</strong>
        <span>Both ask for the whole balance at the same moment. Only one can win.</span>
      </button>
    </div>

    <ol class="log" aria-label="Recent API requests">
      <li v-if="entries.length === 0" class="hint none">Requests from this tab will show up here.</li>
      <li v-for="entry in entries" :key="entry.id" class="entry">
        <span class="method mono">{{ entry.method }}</span>
        <span class="path mono">{{ entry.path.replace(/[0-9a-f-]{36}/g, (id) => id.slice(0, 8)) }}</span>
        <span class="status mono" :class="statusClass(entry)">{{ entry.status ?? 'ERR' }}</span>
        <span class="meta mono">
          {{ entry.durationMs }} ms
          <template v-if="entry.idempotencyKey"> · key {{ entry.idempotencyKey.slice(0, 8) }}</template>
          <strong v-if="entry.replayed" class="replayed"> · replayed</strong>
        </span>
      </li>
    </ol>
  </section>
</template>

<style scoped>
.hood {
  padding: 22px;
}

.hood h2 {
  margin: 6px 0 8px;
  font-size: 18px;
}

.intro {
  font-size: 14px;
}

.demos {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
  margin: 18px 0;
}

.demo {
  display: grid;
  align-content: start;
  justify-items: start;
  gap: 4px;
  min-height: 0;
  padding: 14px;
  border-radius: 16px;
  text-align: left;
}

.demo span {
  color: var(--muted);
  font-size: 13px;
  font-weight: 400;
}

.log {
  display: grid;
  gap: 2px;
  margin: 0;
  padding: 12px;
  border-radius: 14px;
  background: rgba(0, 0, 0, 0.35);
  list-style: none;
  max-height: 260px;
  overflow: auto;
}

.none {
  padding: 8px 4px;
}

.entry {
  display: grid;
  grid-template-columns: 44px 1fr auto;
  gap: 4px 10px;
  padding: 6px 4px;
  border-bottom: 1px solid var(--hairline);
  font-size: 12px;
  animation: rise 0.4s var(--ease) both;
}

.entry:last-child {
  border-bottom: 0;
}

.method {
  color: var(--sky);
}

.path {
  overflow: hidden;
  color: var(--text);
  text-overflow: ellipsis;
  white-space: nowrap;
}

.status.ok {
  color: var(--in);
}

.status.warn {
  color: var(--warn);
}

.status.fail {
  color: var(--out);
}

.meta {
  grid-column: 2 / -1;
  color: var(--faint);
}

.replayed {
  color: var(--violet-soft);
}

@media (max-width: 640px) {
  .demos {
    grid-template-columns: 1fr;
  }
}
</style>
