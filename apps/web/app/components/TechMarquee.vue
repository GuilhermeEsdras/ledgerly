<script setup lang="ts">
/**
 * The stack, as two vertical columns that scroll in opposite directions inside a frame tilted
 * by -6°. Each column is its list twice in a row and moves by exactly one list height
 * (translateY -50%), so the loop has no seam. Only transform animates.
 *
 * Accessibility: the first copy of each list is the real one; the second is aria-hidden.
 * Hover or keyboard focus pauses the motion. With reduced motion there is no animation and
 * the duplicates are hidden: a static, readable list.
 */
import { TECH_LOGOS, type TechLogo } from '~/shared/tech/logos'

const { t } = useI18n()

const middle = Math.ceil(TECH_LOGOS.length / 2)
const columns: { id: string; items: readonly TechLogo[]; reverse: boolean }[] = [
  { id: 'up', items: TECH_LOGOS.slice(0, middle), reverse: false },
  { id: 'down', items: TECH_LOGOS.slice(middle), reverse: true },
]
</script>

<template>
  <div class="marquee" role="region" :aria-label="t('tech.listLabel')">
    <div class="tilt">
      <div v-for="column in columns" :key="column.id" class="column" :class="{ reverse: column.reverse }">
        <div class="track">
          <ul v-for="copy in 2" :key="copy" class="list" :aria-hidden="copy === 2 ? 'true' : undefined">
            <li v-for="logo in column.items" :key="logo.id" class="item">
              <span class="logo" :style="{ '--brand': logo.color }" aria-hidden="true">
                <svg v-if="logo.path" viewBox="0 0 24 24" focusable="false">
                  <path :d="logo.path" fill="currentColor" />
                </svg>
                <span v-else class="monogram">{{ logo.monogram }}</span>
              </span>
              <span class="name">{{ logo.name }}</span>
            </li>
          </ul>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.marquee {
  --gap: 12px;
  position: relative;
  height: clamp(340px, 52vh, 520px);
  overflow: hidden;
  /* Fade both ends so items appear and disappear instead of being cut by a hard edge. */
  mask-image: linear-gradient(to bottom, transparent, #000 18%, #000 82%, transparent);
}

.tilt {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: var(--gap);
  height: 130%;
  margin-top: -15%;
  transform: rotate(-6deg);
}

.column {
  overflow: hidden;
}

.track {
  display: flex;
  flex-direction: column;
  gap: var(--gap);
  animation: scroll-up 32s linear infinite;
  will-change: transform;
}

.reverse .track {
  animation-direction: reverse;
  animation-duration: 38s;
}

/* Pause to read: hovering the strip or tabbing into it stops both columns. */
.marquee:hover .track,
.marquee:focus-within .track {
  animation-play-state: paused;
}

.list {
  display: flex;
  flex-direction: column;
  gap: var(--gap);
  margin: 0;
  padding: 0;
  list-style: none;
}

.item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px 16px;
  border: 1px solid var(--hairline);
  border-radius: 16px;
  background:
    linear-gradient(160deg, rgba(255, 255, 255, 0.06), rgba(255, 255, 255, 0.015)),
    rgba(10, 11, 18, 0.72);
  backdrop-filter: blur(10px);
}

.logo {
  display: grid;
  flex: none;
  place-items: center;
  width: 36px;
  height: 36px;
  border-radius: 10px;
  background: color-mix(in srgb, var(--brand) 14%, transparent);
  color: var(--brand);
}

.logo svg {
  width: 20px;
  height: 20px;
}

.monogram {
  font: 700 13px var(--mono);
  letter-spacing: -0.02em;
}

.name {
  overflow: hidden;
  font-size: var(--text-sm);
  font-weight: 600;
  text-overflow: ellipsis;
  white-space: nowrap;
}

/* Two columns on a phone leave ~150 px per tile: a tighter tile keeps "PostgreSQL" whole. */
@media (max-width: 480px) {
  .item {
    gap: 8px;
    padding: 10px 12px;
    border-radius: 14px;
  }

  .logo {
    width: 28px;
    height: 28px;
    border-radius: 8px;
  }

  .logo svg {
    width: 16px;
    height: 16px;
  }

  .monogram {
    font-size: 11px;
  }

  .name {
    font-size: var(--text-xs);
  }
}

@keyframes scroll-up {
  to {
    /* One list height plus the gap between the two copies: lands exactly on the second copy. */
    transform: translateY(calc(-50% - var(--gap) / 2));
  }
}

@media (prefers-reduced-motion: reduce) {
  .marquee {
    height: auto;
    mask-image: none;
  }

  .tilt {
    height: auto;
    margin-top: 0;
    transform: none;
  }

  .track {
    animation: none;
  }

  .list[aria-hidden='true'] {
    display: none;
  }
}
</style>
