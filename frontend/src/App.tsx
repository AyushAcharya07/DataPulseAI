
import Navbar from './components/landing/Navbar'
import HeroSection from './components/landing/HeroSection'
import PlatformSection from './components/landing/PlatformSection'
import FeaturesSection from './components/landing/FeaturesSection'
import HowItWorksSection from './components/landing/HowItWorksSection'
import AIInvestigationSection from './components/landing/AIInvestigationSection'
import FinalCTASection from './components/landing/FinalCTASection'

function App() {
  return (
    <main className="relative isolate min-h-screen overflow-hidden bg-[#09091B]">
      {/* Shared background atmosphere across every section */}
      <div className="pointer-events-none fixed inset-0 z-0 overflow-hidden">
        <div className="absolute -right-[15%] top-[5%] h-[700px] w-[850px] rounded-full bg-violet-700/15 blur-[160px]" />

        <div className="absolute -left-[15%] top-[35%] h-[600px] w-[800px] rounded-full bg-indigo-600/10 blur-[160px]" />

        <div className="absolute right-[5%] top-[65%] h-[600px] w-[700px] rounded-full bg-violet-600/10 blur-[150px]" />

        <svg
          className="absolute inset-0 h-full w-full"
          viewBox="0 0 1600 1000"
          preserveAspectRatio="none"
          fill="none"
          xmlns="http://www.w3.org/2000/svg"
        >
          <defs>
            <linearGradient id="globalWave" x1="0" y1="0" x2="1600" y2="0">
              <stop stopColor="#7C3AED" stopOpacity=".05" />
              <stop offset=".45" stopColor="#A78BFA" stopOpacity=".65" />
              <stop offset="1" stopColor="#7C3AED" stopOpacity=".08" />
            </linearGradient>

            <filter id="globalWaveGlow">
              <feGaussianBlur stdDeviation="7" />
            </filter>
          </defs>

          <path
            d="M-100 280 C180 120 350 420 600 330 S1050 100 1300 260 S1500 400 1700 220"
            stroke="url(#globalWave)"
            strokeWidth="2"
          />

          <path
            d="M-100 620 C180 460 350 760 600 670 S1050 440 1300 600 S1500 740 1700 560"
            stroke="url(#globalWave)"
            strokeWidth="2"
          />

          <path
            d="M-100 620 C180 460 350 760 600 670 S1050 440 1300 600 S1500 740 1700 560"
            stroke="#8B5CF6"
            strokeOpacity=".2"
            strokeWidth="14"
            filter="url(#globalWaveGlow)"
          />
        </svg>
      </div>

      {/* Website content */}
      <div className="relative z-10">
        <Navbar />
        <HeroSection />
        <PlatformSection />
        <FeaturesSection />
        <HowItWorksSection />
        <AIInvestigationSection />
        <FinalCTASection />
      </div>
    </main>
  )
}

export default App
