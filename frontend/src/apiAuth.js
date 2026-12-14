
let interceptorInstalled = false

const API_ROOT = new URL(
  `${import.meta.env.VITE_API_BASE_URL || window.location.origin}/api/`
)

export function installApiAuthInterceptor() {
  if (interceptorInstalled) return

  interceptorInstalled = true

  const originalFetch = window.fetch.bind(window)

  window.fetch = async (input, init = {}) => {
    let requestUrl

    try {
      const rawUrl = input instanceof Request ? input.url : input
      requestUrl = new URL(rawUrl, window.location.origin)
    } catch {
      return originalFetch(input, init)
    }

    const isApiRequest =
      requestUrl.origin === API_ROOT.origin &&
      requestUrl.pathname.startsWith(API_ROOT.pathname)

    if (!isApiRequest) {
      return originalFetch(input, init)
    }

    const headers = new Headers(
      input instanceof Request ? input.headers : undefined
    )

    new Headers(init.headers || {}).forEach((value, key) => {
      headers.set(key, value)
    })

    const token = sessionStorage.getItem("inventrack_token")

    if (token) {
      headers.set("Authorization", `Token ${token}`)
    }

    const response = await originalFetch(input, {
      ...init,
      headers,
    })

    if (response.status === 401 && token) {
      sessionStorage.removeItem("inventrack_token")
      sessionStorage.removeItem("inventrack_username")

      window.dispatchEvent(
        new Event("inventrack:unauthorized")
      )
    }

    return response
  }
}
