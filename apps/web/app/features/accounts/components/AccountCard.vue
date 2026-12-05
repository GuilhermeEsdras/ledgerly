<script setup lang="ts">
/**
 * A saved account drawn as a bank card: chip, short id, holder and balance. The balance comes
 * from the parent (one request for every card, see useAccountBalances), never from the card.
 * Hover tilts it in 3D (composables/useTilt.ts); touch and reduced motion get a flat card.
 */
import type { SavedAccount } from '~/shared/api/types'
import type { BalanceState } from '../useAccountBalances'

const props = defineProps<{ account: SavedAccount; state: BalanceState; index: number }>()

const { t, money } = useI18n()
const slot = ref<HTMLElement | null>(null)
const { active, onMove, onLeave } = useTilt(slot)
// Unique per card: several cards on one page must not share a gradient id.
const chipGradient = `chip-${useId()}`

/** "3f2b 9c1a": the first eight characters of the id, grouped like a card number. */
const shortId = computed(() => props.account.id.slice(0, 8).replace(/(.{4})(.{4})/, '$1 $2'))
</script>

<template>
  <div
    ref="slot"
    class="slot rise"
    :style="{ '--i': index }"
    @pointermove="onMove"
    @pointerleave="onLeave"
  >
    <NuxtLink
      :to="`/accounts/${account.id}`"
      class="bank-card"
      :class="{ active, missing: state.kind === 'missing' }"
      :aria-label="t('home.openAccount', { name: account.owner_name })"
    >
      <span class="glare" aria-hidden="true" />
      <span class="top">
        <svg class="chip" viewBox="0 0 40 30" aria-hidden="true" focusable="false">
          <rect x="0.5" y="0.5" width="39" height="29" rx="6" :fill="`url(#${chipGradient})`" />
          <path
            d="M0.5 10.5h12m15 0h12M0.5 19.5h12m15 0h12M12.5 0.5v29m15-29v29"
            stroke="rgba(60,40,0,0.35)"
            fill="none"
          />
          <defs>
            <linearGradient :id="chipGradient" x1="0" y1="0" x2="1" y2="1">
              <stop offset="0" stop-color="#fde68a" />
              <stop offset="1" stop-color="#d4a73a" />
            </linearGradient>
          </defs>
        </svg>
        <span class="brand"><LedgerlyMark class="mark" />{{ t('home.cardBrand') }}</span>
      </span>

      <span class="number mono" aria-hidden="true">•••• {{ shortId }}</span>

      <span class="bottom">
        <span class="field">
          <span class="caption">{{ t('home.cardHolder') }}</span>
          <span class="holder">{{ account.owner_name }}</span>
        </span>
        <span class="field end">
          <span class="caption">{{ t('home.cardBalance') }}</span>
          <span class="balance num">
            <template v-if="state.kind === 'ready'">{{ money(state.account.balance_cents) }}</template>
            <span v-else-if="state.kind === 'missing'" class="note">{{ t('home.cardMissing') }}</span>
            <span v-else-if="state.kind === 'error'" class="note">{{ t('home.cardError') }}</span>
            <span v-else class="skeleton balance-skeleton" />
          </span>
        </span>
      </span>
    </NuxtLink>
  </div>
</template>

<style scoped>
/* The slot owns the perspective (so each card tilts around its own center) and receives the
   --rx/--ry/--gx/--gy variables from useTilt; the card and its glare inherit them. */
.slot {
  perspective: 900px;
}

.bank-card {
  position: relative;
  display: grid;
  grid-template-rows: auto 1fr auto;
  gap: 14px;
  aspect-ratio: 1.586; /* ISO/IEC 7810 ID-1: the shape of a real bank card */
  padding: clamp(16px, 4%, 22px);
  overflow: hidden;
  border: 1px solid rgba(255, 255, 255, 0.14);
  border-radius: 18px;
  background:
    radial-gradient(120% 90% at 100% 0%, rgba(56, 189, 248, 0.35), transparent 55%),
    radial-gradient(120% 120% at 0% 100%, rgba(139, 92, 246, 0.55), transparent 60%),
    linear-gradient(135deg, #1b1533, #0d1022 60%, #0a1a2c);
  box-shadow:
    0 24px 50px -28px rgba(139, 92, 246, 0.75),
    inset 0 1px 0 rgba(255, 255, 255, 0.12);
  color: var(--text);
  text-decoration: none;
  transform: rotateX(var(--rx, 0deg)) rotateY(var(--ry, 0deg));
  transform-style: preserve-3d;
  /* Returning home after pointerleave. While the pointer moves, the transition is shorter so
     the card keeps up without feeling glued to the cursor. */
  transition: transform var(--duration-enter) var(--ease-out);
}

.bank-card.active {
  transition-duration: 120ms;
}

.bank-card:focus-visible {
  outline: 2px solid var(--sky);
  outline-offset: 4px;
}

.bank-card.missing {
  filter: grayscale(0.8);
  opacity: 0.7;
}

/* A soft light that follows the cursor: moved with transform, faded with opacity. */
.glare {
  position: absolute;
  top: 50%;
  left: 50%;
  width: 140%;
  aspect-ratio: 1;
  border-radius: 50%;
  background: radial-gradient(closest-side, rgba(255, 255, 255, 0.22), transparent 70%);
  opacity: 0;
  pointer-events: none;
  transform: translate(-50%, -50%) translate(var(--gx, 0px), var(--gy, 0px));
  transition: opacity var(--duration-ui) var(--ease-out);
  mix-blend-mode: soft-light;
}

.bank-card.active .glare {
  opacity: 1;
}

.top {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
}

.chip {
  width: 40px;
  height: 30px;
}

.brand {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  color: rgba(236, 239, 246, 0.8);
  font: 600 var(--text-xs) var(--mono);
  letter-spacing: 0.06em;
}

.mark {
  width: 22px;
  height: 22px;
}

.number {
  align-self: center;
  color: rgba(236, 239, 246, 0.86);
  font-size: var(--text-lg);
  letter-spacing: 0.14em;
}

.bottom {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 12px;
  min-width: 0;
}

.field {
  display: grid;
  gap: 2px;
  min-width: 0;
}

.field.end {
  justify-items: end;
  text-align: right;
}

.caption {
  color: rgba(236, 239, 246, 0.55);
  font-size: 10px;
  font-weight: 600;
  letter-spacing: 0.12em;
  text-transform: uppercase;
}

.holder {
  overflow: hidden;
  font-weight: 600;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.balance {
  font-size: var(--text-lg);
  font-weight: 700;
  white-space: nowrap;
}

.note {
  color: rgba(236, 239, 246, 0.6);
  font-size: var(--text-xs);
  font-weight: 500;
}

.balance-skeleton {
  display: inline-block;
  width: 96px;
  height: 20px;
}

@media (hover: hover) and (pointer: fine) {
  .bank-card:hover {
    border-color: rgba(196, 181, 253, 0.4);
  }
}

@media (prefers-reduced-motion: reduce) {
  .bank-card {
    transform: none;
  }

  .glare {
    display: none;
  }
}
</style>
