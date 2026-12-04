export interface Toast {
  id: number
  kind: 'success' | 'error' | 'info'
  title: string
  message?: string
}

let nextToastId = 1

export function useToasts() {
  const toasts = useState<Toast[]>('toasts', () => [])

  function dismiss(id: number): void {
    toasts.value = toasts.value.filter((toast) => toast.id !== id)
  }

  function show(toast: Omit<Toast, 'id'>): void {
    const id = nextToastId++
    toasts.value = [...toasts.value, { ...toast, id }].slice(-4)
    setTimeout(() => dismiss(id), toast.kind === 'error' ? 6000 : 4000)
  }

  return { toasts, show, dismiss }
}
