<script setup lang="ts">
/**
 * The pitch in one request: the same transfer sent twice with the same Idempotency-Key.
 * Paths, fields and the replay header are the real API's (apps/api/openapi.json); only the
 * comments are translated.
 */
const { t, money } = useI18n()
const amount = 18_000
</script>

<template>
  <figure class="card sample">
    <figcaption class="bar">
      <span class="dots" aria-hidden="true"><i /><i /><i /></span>
      <span class="caption">{{ t('home.code.label') }}</span>
    </figcaption>
    <pre class="code"><code><span class="c"># {{ t('home.code.first') }}</span>
<span class="m">POST</span> <span class="p">/ledgerly/api/transfers</span>
<span class="h">Idempotency-Key:</span> 4f9c2e71-…
{ <span class="s">"from_account_id"</span>: <span class="s">"ada…"</span>,
  <span class="s">"to_account_id"</span>: <span class="s">"grace…"</span>,
  <span class="s">"amount_cents"</span>: <span class="n">{{ amount }}</span> }
<span class="ok">← 201 Created</span>  <span class="c"># {{ money(amount) }}</span>

<span class="c"># {{ t('home.code.retry') }}</span>
<span class="m">POST</span> <span class="p">/ledgerly/api/transfers</span>
<span class="h">Idempotency-Key:</span> 4f9c2e71-…
<span class="ok">← 201 Created</span>
<span class="h">Idempotent-Replayed:</span> <span class="n">true</span>
<span class="c"># {{ t('home.code.replayed') }}</span></code></pre>
  </figure>
</template>

<style scoped>
.sample {
  overflow: hidden;
  background: rgba(7, 8, 13, 0.72);
}

.bar {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  border-bottom: 1px solid var(--hairline);
}

.dots {
  display: inline-flex;
  gap: 6px;
}

.dots i {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: var(--hairline-strong);
}

.caption {
  color: var(--muted);
  font-family: var(--mono);
  font-size: var(--text-xs);
}

.code {
  margin: 0;
  padding: 18px 20px 20px;
  overflow-x: auto;
  color: var(--text);
  font-family: var(--mono);
  font-size: 13px;
  line-height: 1.65;
  tab-size: 2;
  /* Translated comments vary in length: wrap them instead of scrolling sideways. */
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}

.m {
  color: var(--violet-soft);
  font-weight: 700;
}

.p {
  color: var(--text);
}

.h {
  color: var(--sky);
}

.s {
  color: var(--violet-soft);
}

.n {
  color: var(--warn);
}

.ok {
  color: var(--in);
}

.c {
  color: var(--faint);
}

@media (max-width: 480px) {
  .code {
    padding: 14px 16px 16px;
    font-size: 12px;
  }
}
</style>
