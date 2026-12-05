<!-- The Ledgerly mark: an "L" drawn as a ledger, with two entry lines. Same art as public/favicon.svg. -->
<script setup lang="ts">
// Unique per instance: the header and every account card draw the mark on the same page.
const gradient = `ledgerly-mark-${useId()}`
</script>

<template>
  <svg viewBox="0 0 64 64" aria-hidden="true" focusable="false">
    <defs>
      <linearGradient :id="gradient" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0" stop-color="#a78bfa" />
        <stop offset="0.55" stop-color="#7c3aed" />
        <stop offset="1" stop-color="#2563eb" />
      </linearGradient>
    </defs>
    <rect width="64" height="64" rx="16" :fill="`url(#${gradient})`" />
    <path
      d="M20 15v34h25"
      fill="none"
      stroke="#fff"
      stroke-width="6"
      stroke-linecap="round"
      stroke-linejoin="round"
    />
    <path d="M30 26h15M30 37h9" fill="none" stroke="#fff" stroke-opacity="0.72" stroke-width="5" stroke-linecap="round" />
  </svg>
</template>
