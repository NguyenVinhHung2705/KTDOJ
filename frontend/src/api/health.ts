export async function checkHealth(): Promise<boolean> {
  try {
    const response = await fetch('/api/health/', {
      cache: 'no-store',
      signal: AbortSignal.timeout(6000),
    })
    return response.ok && (await response.json()).status === 'ok'
  } catch {
    return false
  }
}
