<script setup lang="ts">
import type { SavedAccount } from '~/composables/useMyAccounts'

const props = defineProps<{ account: SavedAccount; index: number }>()

const api = useLedgerlyApi()
const { t, money } = useI18n()
const balance = ref<number | null>(null)
const missing = ref(false)

onMounted(async () => {
  try {
    balance.value = (await api.getAccount(props.account.id)).data.balance_cents
  } catch {
    missing.value = true
  }
})

const initials = computed(() =>
  props.account.owner_name
    .split(/\s+/)
    .slice(0, 2)
    .map((part) => part[0]?.toUpperCase() ?? '')
    .join(''),
)
</script>

<template>
  <NuxtLink
    :to="`/accounts/${account.id}`"
    class="card tile rise"
    :style="{ '--i': index }"
    :aria-label="t('home.openAccount', { name: account.owner_name })"
  >
    <span class="avatar" aria-hidden="true">{{ initials }}</span>
    <span class="who">
      <span class="name">{{ account.owner_name }}</span>
      <span class="id mono">{{ account.id.slice(0, 8) }}</span>
    </span>
    <span class="balance num">
      <span v-if="balance !== null">{{ money(balance) }}</span>
      <span v-else-if="missing" class="hint">unavailable</span>
      <span v-else class="skeleton" />
    </span>
  </NuxtLink>
</template>

<style scoped>
.tile {
  display: grid;
  grid-template-columns: auto 1fr auto;
  align-items: center;
  gap: 14px;
  padding: 16px 18px;
  text-decoration: none;
  transition:
    transform 0.3s var(--ease),
    border-color 0.3s;
}

.tile:hover {
  border-color: rgba(139, 92, 246, 0.45);
  transform: translateY(-2px);
}

.avatar {
  display: grid;
  place-items: center;
  width: 42px;
  height: 42px;
  border-radius: 14px;
  background: linear-gradient(135deg, rgba(139, 92, 246, 0.4), rgba(56, 189, 248, 0.3));
  font-weight: 700;
}

.who {
  display: grid;
}

.name {
  font-weight: 600;
}

.id {
  color: var(--faint);
}

.balance {
  font-weight: 600;
}

.skeleton {
  display: inline-block;
  width: 80px;
  height: 16px;
}
</style>
