import { useEffect, useState } from 'react'
import { checkBackendHealth } from '../../services/api'
import './HomePage.css'

export default function HomePage() {
  const [status, setStatus] = useState('loading')

  useEffect(() => {
    checkBackendHealth()
      .then((data) => {
        setStatus(data?.status === 'ok' ? 'ok' : 'error')
      })
      .catch(() => {
        setStatus('error')
      })
  }, [])

  return (
    <main className="home">
      <h1>The Secret Society</h1>
      <p className={`status status-${status}`}>
        Backend status:{' '}
        {status === 'loading'
          ? 'Checking...'
          : status === 'ok'
            ? 'Connected'
            : 'Offline'}
      </p>

      <div className="sections">
        <section>
          <h2>Map Events</h2>
          <p>Locations and approvals.</p>
        </section>
        <section>
          <h2>Expeditions</h2>
          <p>Group runs and collected items.</p>
        </section>
        <section>
          <h2>Voting</h2>
          <p>Proposals and decisions.</p>
        </section>
        <section>
          <h2>Members</h2>
          <p>Invites and daily secrets.</p>
        </section>
      </div>
    </main>
  )
}
