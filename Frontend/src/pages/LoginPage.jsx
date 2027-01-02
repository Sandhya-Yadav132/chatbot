import { useState } from 'react'
import { Link } from 'react-router-dom'
import { login } from '../services/authService'
import '../App.css'

const initialValues = { email: '', password: '' }

function validate(values) {
  const errors = {}
  if (!values.email.trim()) errors.email = 'Please enter your email address.'
  else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(values.email.trim())) errors.email = 'Enter a valid email address.'
  if (!values.password) errors.password = 'Please enter your password.'
  return errors
}

function EyeIcon({ hidden }) {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" strokeWidth="1.8">
      <path d="M2.2 12s3.4-6 9.8-6 9.8 6 9.8 6-3.4 6-9.8 6-9.8-6-9.8-6Z" />
      {hidden ? <><circle cx="12" cy="12" r="2.7" /><path d="m4 4 16 16" /></> : <circle cx="12" cy="12" r="2.7" />}
    </svg>
  )
}

export default function LoginPage() {
  const [values, setValues] = useState(initialValues)
  const [errors, setErrors] = useState({})
  const [showPassword, setShowPassword] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [notice, setNotice] = useState('')

  function update(field, value) {
    setValues((current) => ({ ...current, [field]: value }))
    setErrors((current) => ({ ...current, [field]: undefined, form: undefined }))
    setNotice('')
  }

  async function handleSubmit(event) {
    event.preventDefault()
    const nextErrors = validate(values)
    setErrors(nextErrors)
    setNotice('')
    if (Object.keys(nextErrors).length) return

    setSubmitting(true)
    try {
      const result = await login({ email: values.email.trim(), password: values.password })
      setNotice(result.message || 'Login request succeeded. Check your email for the verification code.')
    } catch (error) {
      setErrors({ form: error.message || 'Unable to log in. Please try again.' })
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <main className="page-shell">
      <section className="signup-card login-card" aria-labelledby="login-title">
        <header className="brand-header">
          <Link className="brand" to="/signup" aria-label="Mindly AI home">Mindly AI</Link>
        </header>

        <div className="intro">
          <h1 id="login-title">Welcome <em>back</em></h1>
          <p>Sign in to continue to your workspace.</p>
        </div>

        <form className="signup-form login-form" onSubmit={handleSubmit} noValidate>
          {errors.form && <div className="notice error-notice" role="alert">{errors.form}</div>}
          {notice && <div className="notice success-notice" role="status">{notice}</div>}

          <div className="field">
            <label htmlFor="login-email">Email</label>
            <input id="login-email" name="email" type="email" autoComplete="email" placeholder="clara@mindly.ai" value={values.email} onChange={(event) => update('email', event.target.value)} aria-invalid={Boolean(errors.email)} aria-describedby={errors.email ? 'login-email-error' : undefined} />
            {errors.email && <span className="field-error" id="login-email-error">{errors.email}</span>}
          </div>

          <div className="field">
            <div className="password-label"><label htmlFor="login-password">Password</label><a href="mailto:support@mindly.ai?subject=Password%20reset">Forgot password?</a></div>
            <div className="password-wrap">
              <input id="login-password" name="password" type={showPassword ? 'text' : 'password'} autoComplete="current-password" placeholder="Enter your password" value={values.password} onChange={(event) => update('password', event.target.value)} aria-invalid={Boolean(errors.password)} aria-describedby={errors.password ? 'login-password-error' : undefined} />
              <button className="visibility-toggle" type="button" onClick={() => setShowPassword((shown) => !shown)} aria-label={showPassword ? 'Hide password' : 'Show password'}><EyeIcon hidden={showPassword} /></button>
            </div>
            {errors.password && <span className="field-error" id="login-password-error">{errors.password}</span>}
          </div>

          <button className="submit-button" type="submit" disabled={submitting}>
            <span>{submitting ? 'Logging in…' : 'Login'}</span>
            {!submitting && <span className="arrow" aria-hidden="true">→</span>}
          </button>
        </form>

        <footer className="card-footer">Don’t have an account? <Link to="/signup">Sign up</Link></footer>
      </section>
    </main>
  )
}
