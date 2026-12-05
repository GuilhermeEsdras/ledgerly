import { API_ERROR_CODES } from '../../types/api-contract'
import type { ErrorResponse, ServerErrorCode } from './types'

/** Failures the browser detects on its own, without an answer from the API. */
export type ClientErrorCode = 'network_error' | 'unexpected_error'
export type ApiErrorCode = ServerErrorCode | ClientErrorCode

/** Every code a screen may need to explain. Locales must translate each one (TypeScript checks). */
export const ALL_ERROR_CODES: readonly ApiErrorCode[] = [
  ...API_ERROR_CODES,
  'network_error',
  'unexpected_error',
]

function isServerCode(value: unknown): value is ServerErrorCode {
  return API_ERROR_CODES.includes(value as ServerErrorCode)
}

/** A failed request, with the API's stable `code` (see app/domain/errors.py in the API). */
export class ApiError extends Error {
  constructor(
    readonly status: number,
    readonly code: ApiErrorCode,
    message: string,
  ) {
    super(message)
    this.name = 'ApiError'
  }

  static network(): ApiError {
    return new ApiError(0, 'network_error', 'Could not reach the API.')
  }

  /** Build the error from a non-2xx status and its parsed body (if any). */
  static fromResponse(status: number, body: unknown): ApiError {
    const error = (body as Partial<ErrorResponse> | null)?.error
    if (error && isServerCode(error.code)) return new ApiError(status, error.code, error.message)
    return new ApiError(status, 'unexpected_error', `Request failed with status ${status}.`)
  }
}
