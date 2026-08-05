import TakeHomeCalculator from './components/TakeHomeCalculator.jsx'
import PensionSacrifice from './components/PensionSacrifice.jsx'
import GrowthProjector from './components/GrowthProjector.jsx'
import GlobalSettingsBar from './components/GlobalSettingsBar.jsx'
import { SettingsProvider } from './context/SettingsContext.jsx'
import './App.css'

export default function App() {
  return (
    <div className="app">
      <header>
        <h1>Finance Manager</h1>
        <p>UK take-home pay, pension sacrifice, and growth projections.</p>
      </header>

      <SettingsProvider>
        <GlobalSettingsBar />

        <main>
          <TakeHomeCalculator />
          <PensionSacrifice />
          <GrowthProjector />
        </main>
      </SettingsProvider>
    </div>
  )
}
