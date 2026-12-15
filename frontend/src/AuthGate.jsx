
import { useEffect, useState } from "react"
import "./Auth.css"

const API = `${import.meta.env.VITE_API_BASE_URL || ""}/api`

function AuthGate({ children }) {
  const [authenticated, setAuthenticated] = useState(
    () => Boolean(sessionStorage.getItem("inventrack_token"))
  )

  const [username, setUsername] = useState(
    () => sessionStorage.getItem("inventrack_username") || "Store Admin"
  )

  const [loginUsername, setLoginUsername] = useState("")
  const [password, setPassword] = useState("")

  const [loading, setLoading] = useState(false)
  const [error, setError] = useState("")

  useEffect(() => {
    function handleUnauthorized() {
      setAuthenticated(false)
      setUsername("")
      setError("Your session has expired. Please log in again.")
    }

    window.addEventListener(
      "inventrack:unauthorized",
      handleUnauthorized
    )

    return () => {
      window.removeEventListener(
        "inventrack:unauthorized",
        handleUnauthorized
      )
    }
  }, [])

  async function handleLogin(event) {
    event.preventDefault()

    setError("")
    setLoading(true)

    try {
      const response = await fetch(`${API}/auth/login/`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          username: loginUsername.trim(),
          password,
        }),
      })

      const data = await response.json().catch(() => null)

      if (!response.ok) {
        const message =
          data?.non_field_errors?.[0] ||
          data?.detail ||
          data?.error ||
          "Invalid username or password."

        throw new Error(message)
      }

      sessionStorage.setItem(
        "inventrack_token",
        data.token
      )

      sessionStorage.setItem(
        "inventrack_username",
        data.username
      )

      setUsername(data.username)
      setPassword("")
      setAuthenticated(true)
    } catch (err) {
      setError(err.message || "Unable to log in.")
    } finally {
      setLoading(false)
    }
  }

  async function handleLogout() {
    try {
      await fetch(`${API}/auth/logout/`, {
        method: "POST",
      })
    } catch {
      // Local session is cleared even if the server is unavailable.
    }

    sessionStorage.removeItem("inventrack_token")
    sessionStorage.removeItem("inventrack_username")

    setAuthenticated(false)
    setUsername("")
    setPassword("")
    setLoginUsername("")
    setError("")
  }

  if (!authenticated) {
    return (
      <main className="auth-page">
        <section className="auth-card">
          <div className="auth-brand-icon">I</div>

          <h1>InvenTrack</h1>

          <p className="auth-subtitle">
            Inventory &amp; Order Management System
          </p>

          <div className="auth-divider" />

          <h2>Welcome back</h2>

          <p className="auth-description">
            Sign in to access your store dashboard.
          </p>

          {error && (
            <div className="auth-error" role="alert">
              {error}
            </div>
          )}

          <form onSubmit={handleLogin}>
            <label htmlFor="login-username">
              Username
            </label>

            <input
              id="login-username"
              type="text"
              autoComplete="username"
              required
              value={loginUsername}
              onChange={(event) =>
                setLoginUsername(event.target.value)
              }
              placeholder="Enter your username"
            />

            <label htmlFor="login-password">
              Password
            </label>

            <input
              id="login-password"
              type="password"
              autoComplete="current-password"
              required
              value={password}
              onChange={(event) =>
                setPassword(event.target.value)
              }
              placeholder="Enter your password"
            />

            <button
              type="submit"
              className="auth-submit"
              disabled={loading}
            >
              {loading ? "Signing in..." : "Sign In"}
            </button>
          </form>

          <p className="auth-footer">
            Demo access: <strong>inventrack_demo</strong><br />
            Password: <strong>JVf87%Uc4&amp;qAyDU-Kp1Eh6SsqWB&amp;</strong><br />
            Demo access is read-only.
          </p>
        </section>
      </main>
    )
  }

  return (
    <div className="authenticated-app">
      <div className="auth-session-bar">
        <span>
          Signed in as <strong>{username}</strong>
        </span>

        <button
          type="button"
          onClick={handleLogout}
          className="auth-logout"
        >
          Log out
        </button>
      </div>

      {children}
    </div>
  )
}

export default AuthGate
