/**
 * Names for the API's types. Every shape comes from types/api.ts, which `pnpm gen:api` generates
 * from the API's OpenAPI schema: there is no hand-written copy to drift out of date.
 */
import type { components } from '../../types/api'

type Schemas = components['schemas']

export type Account = Schemas['AccountOut']
export type AccountSummary = Schemas['AccountSummary']
export type Transaction = Schemas['TransactionOut']
export type TransactionType = Transaction['type']
export type TransactionPage = Schemas['TransactionPage']
export type TransferResult = Schemas['TransferOut']
export type MovementBody = Schemas['MovementCreate']
export type TransferBody = Schemas['TransferCreate']
export type ErrorResponse = Schemas['ErrorResponse']
export type ServerErrorCode = Schemas['ErrorCode']

/** What this browser keeps about an account: enough to list it and link to it. */
export type SavedAccount = Pick<Account, 'id' | 'owner_name'>
