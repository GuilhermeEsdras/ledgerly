export type ActionKind = 'deposit' | 'withdrawal' | 'transfer'

/** A write that succeeded, with the key it used: what the replay demo sends again. */
export interface CompletedAction {
  kind: ActionKind
  idempotencyKey: string
  amountCents: number
  description: string | null
  toAccountId: string | null
}
