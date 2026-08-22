type JsonRecord = Record<string, unknown>

function asRecord(value: unknown): JsonRecord | null {
  return value !== null && typeof value === 'object' ? value as JsonRecord : null
}

function nonEmptyString(value: unknown): string | null {
  return typeof value === 'string' && value.trim() ? value : null
}

export function extractApiErrorMessage(payload: unknown, fallback: string): string {
  const root = asRecord(payload)
  const detail = asRecord(root?.detail)
  const detailError = asRecord(detail?.error)
  const rootError = asRecord(root?.error)

  return nonEmptyString(detailError?.message)
    || nonEmptyString(detail?.message)
    || nonEmptyString(rootError?.message)
    || nonEmptyString(root?.message)
    || nonEmptyString(root?.detail)
    || fallback
}
