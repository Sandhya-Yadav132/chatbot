import { useState } from 'react'
import { signup } from '../services/authService'
import { validateSignup } from '../helpers/signupValidation'
import '../App.css'

const initialValues = { name: '', email: '', password: '' }

function EyeIcon({ hidden }) {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" strokeWidth="1.8">
      <path d="M2.2 12s3.4-6 9.8-6 9.8 6 9.8 6-3.4 6-9.8 6-9.8-6-9.8-6Z" />
      {hidden ? <><circle cx="12" cy="12" r="2.7" /><path d="m4 4 16 16" /></> : <circle cx="12" cy="12" r="2.7" />}
    </svg>
  )
}

function App() {
  const [values, setValues] = useState(initialValues)
  const [errors, setErrors] = useState({})
  const [showPassword, setShowPassword] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [notice, setNotice] = useState(null)

  function update(field, value) {
    setValues((current) => ({ ...current, [field]: value }))
    setErrors((current) => ({ ...current, [field]: undefined, form: undefined }))
    setNotice(null)
  }

  async function handleSubmit(event) {
    event.preventDefault()
    const nextErrors = validateSignup(values)
    setErrors(nextErrors)
    setNotice(null)
    if (Object.keys(nextErrors).length) return

    setSubmitting(true)
    try {
      const result = await signup({
        name: values.name.trim(),
        email: values.email.trim(),
        password: values.password,
      })
      setNotice({ type: 'success', text: result.message || 'Your account has been created successfully.' })
      setValues(initialValues)
    } catch (error) {
      setErrors({ form: error.message || 'We couldn’t create your account. Please try again.' })
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <main className="page-shell">
      <section className="signup-card signup-card--signup" aria-labelledby="signup-title">
        <header className="brand-header">
          <a className="brand" href="#top" aria-label="Mindly AI home">Mindly AI</a>
        </header>

        <div className="intro">
          <h1 id="signup-title">Create your <em>account</em></h1>
          <p>Start your writing workspace in under a minute.</p>
        </div>

        <form className="signup-form" onSubmit={handleSubmit} noValidate>
          {errors.form && <div className="notice error-notice" role="alert">{errors.form}</div>}
          {notice && <div className="notice success-notice" role="status">{notice.text}</div>}

          <div className="field">
            <label htmlFor="name">Name</label>
            <input id="name" name="name" type="text" autoComplete="name" placeholder="Clara Vance" value={values.name} onChange={(event) => update('name', event.target.value)} aria-invalid={Boolean(errors.name)} aria-describedby={errors.name ? 'name-error' : undefined} />
            {errors.name && <span className="field-error" id="name-error">{errors.name}</span>}
          </div>

          <div className="field">
            <label htmlFor="email">Email</label>
            <input id="email" name="email" type="email" autoComplete="email" placeholder="clara@folio.press" value={values.email} onChange={(event) => update('email', event.target.value)} aria-invalid={Boolean(errors.email)} aria-describedby={errors.email ? 'email-error' : undefined} />
            {errors.email && <span className="field-error" id="email-error">{errors.email}</span>}
          </div>

          <div className="field">
            <div className="password-label"><label htmlFor="password">Password</label><span>8+ characters</span></div>
            <div className="password-wrap">
              <input id="password" name="password" type={showPassword ? 'text' : 'password'} autoComplete="new-password" placeholder="At least 8 characters" value={values.password} onChange={(event) => update('password', event.target.value)} aria-invalid={Boolean(errors.password)} aria-describedby={errors.password ? 'password-error' : undefined} />
              <button className="visibility-toggle" type="button" onClick={() => setShowPassword((shown) => !shown)} aria-label={showPassword ? 'Hide password' : 'Show password'}><EyeIcon hidden={showPassword} /></button>
            </div>
            {errors.password && <span className="field-error" id="password-error">{errors.password}</span>}
          </div>

          <button className="submit-button" type="submit" disabled={submitting}>
            <span>{submitting ? 'Creating account…' : 'Create account'}</span>
            {!submitting && <span className="arrow" aria-hidden="true">→</span>}
          </button>
        </form>

        <footer className="card-footer">Already have an account? <a href="/login">Login</a></footer>
      </section>
    </main>
  )
}

export default App
