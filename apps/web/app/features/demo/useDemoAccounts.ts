import { newIdempotencyKey } from '~/shared/api/client'
import { useMyAccounts } from '../accounts/useMyAccounts'

/** Fictional people and amounts for the demo. Nothing here is a real customer. */
export const DEMO_PEOPLE = { first: 'Ada Lovelace', second: 'Grace Hopper' } as const

/** Two accounts with some history, so a visitor can try transfers right away. */
export function useDemoAccounts() {
  const api = useLedgerlyApi()
  const router = useRouter()
  const { show } = useToasts()
  const { t, describeError } = useI18n()
  const { remember } = useMyAccounts()
  const seeding = ref(false)

  async function create(): Promise<void> {
    if (seeding.value) return
    seeding.value = true
    try {
      const { data: ada } = await api.createAccount(DEMO_PEOPLE.first)
      const { data: grace } = await api.createAccount(DEMO_PEOPLE.second)
      const salary = t('home.demoSalary')
      await api.deposit(ada.id, { amount_cents: 250_000, description: salary }, newIdempotencyKey())
      await api.deposit(grace.id, { amount_cents: 120_000, description: salary }, newIdempotencyKey())
      await api.withdraw(
        ada.id,
        { amount_cents: 4_250, description: t('home.demoGroceries') },
        newIdempotencyKey(),
      )
      await api.transfer(
        {
          from_account_id: ada.id,
          to_account_id: grace.id,
          amount_cents: 18_000,
          description: t('home.demoDinner'),
        },
        newIdempotencyKey(),
      )
      remember(grace)
      remember(ada)
      show({ kind: 'success', title: t('home.demoReady'), message: t('home.demoReadyText') })
      await router.push(`/accounts/${ada.id}`)
    } catch (error) {
      show({ kind: 'error', title: t('home.demoFailed'), message: describeError(error) })
    } finally {
      seeding.value = false
    }
  }

  return { seeding, create }
}
