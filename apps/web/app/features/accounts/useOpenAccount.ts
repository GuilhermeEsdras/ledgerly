import { useMyAccounts } from './useMyAccounts'

/** The "open a new account" form: create, remember on this device, go to the account. */
export function useOpenAccount() {
  const api = useLedgerlyApi()
  const router = useRouter()
  const { show } = useToasts()
  const { t, describeError } = useI18n()
  const { remember } = useMyAccounts()
  const creating = ref(false)

  async function open(ownerName: string): Promise<void> {
    const name = ownerName.trim()
    if (!name || creating.value) return
    creating.value = true
    try {
      const { data } = await api.createAccount(name)
      remember(data)
      show({ kind: 'success', title: t('home.opened', { name: data.owner_name }) })
      await router.push(`/accounts/${data.id}`)
    } catch (error) {
      show({ kind: 'error', title: t('home.openFailed'), message: describeError(error) })
    } finally {
      creating.value = false
    }
  }

  return { creating, open }
}
