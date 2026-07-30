import TakeHomeCalculator from './components/TakeHomeCalculator.jsx'
import PensionSacrifice from './components/PensionSacrifice.jsx'
import './App.css'

export default function App() {
  return (
    <div className="app">
      <header>
        <h1>Finance Manager</h1>
        <p>UK take-home pay, pension sacrifice, and growth projections.</p>
      </header>

      <main>
        <TakeHomeCalculator />
        <PensionSacrifice />
        {/* Growth projector panel will be added here in the same way. */}
      </main>
    </div>
  )
}
