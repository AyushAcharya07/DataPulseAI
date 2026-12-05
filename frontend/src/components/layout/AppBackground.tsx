
export default function AppBackground() {
  return (
    <div
      aria-hidden="true"
      className="pointer-events-none fixed inset-0 z-0 overflow-hidden bg-[#09091B]"
    >
      {/* Controlled ambient lighting */}
      <div className="absolute -top-[380px] left-[43%] h-[650px] w-[760px] rounded-full bg-violet-700/20 blur-[170px]" />

      <div className="absolute top-[8%] right-[-8%] h-[420px] w-[550px] rounded-full bg-indigo-600/10 blur-[150px]" />

      <div className="absolute bottom-[-280px] left-[15%] h-[500px] w-[760px] rounded-full bg-violet-800/16 blur-[160px]" />

      <svg
        className="absolute inset-0 h-full w-full"
        viewBox="0 0 1600 1000"
        preserveAspectRatio="none"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
      >
        <defs>
          <linearGradient id="upper-ribbon" x1="750" y1="0" x2="1450" y2="350">
            <stop offset="0" stopColor="#4F46E5" stopOpacity="0.02" />
            <stop offset="0.5" stopColor="#7C3AED" stopOpacity="0.5" />
            <stop offset="0.8" stopColor="#A855F7" stopOpacity="0.85" />
            <stop offset="1" stopColor="#6366F1" stopOpacity="0.05" />
          </linearGradient>

          <linearGradient id="lower-ribbon" x1="0" y1="850" x2="1100" y2="950">
            <stop offset="0" stopColor="#6366F1" stopOpacity="0.03" />
            <stop offset="0.55" stopColor="#7C3AED" stopOpacity="0.55" />
            <stop offset="1" stopColor="#A855F7" stopOpacity="0.04" />
          </linearGradient>

          <filter id="ribbon-glow">
            <feGaussianBlur stdDeviation="16" />
          </filter>
        </defs>

        {/* Upper-right violet wave */}
        <path
          d="M650 -100 C850 -80 850 100 1010 65 C1150 30 1110 -130 1310 -150 C1450 -170 1510 -60 1700 -100 L1700 160 C1500 110 1450 30 1320 100 C1160 190 1100 300 950 220 C800 145 760 50 650 -100Z"
          fill="url(#upper-ribbon)"
          filter="url(#ribbon-glow)"
        />

        <path
          d="M650 -100 C850 -80 850 100 1010 65 C1150 30 1110 -130 1310 -150"
          stroke="#A78BFA"
          strokeOpacity="0.48"
          strokeWidth="2"
        />

        {/* Lower-left flowing wave */}
        <path
          d="M-120 930 C80 790 210 780 370 880 C520 975 680 900 820 840 C980 770 1080 830 1190 880 L1190 1080 L-120 1080Z"
          fill="url(#lower-ribbon)"
          filter="url(#ribbon-glow)"
        />

        <path
          d="M-120 930 C80 790 210 780 370 880 C520 975 680 900 820 840 C980 770 1080 830 1190 880"
          stroke="#A78BFA"
          strokeOpacity="0.35"
          strokeWidth="2"
        />

        {/* Fine flowing accent */}
        <path
          d="M300 480 C520 390 690 470 880 400 S1250 340 1650 210"
          stroke="#8B5CF6"
          strokeOpacity="0.09"
          strokeWidth="1.5"
        />
      </svg>

      {/* Subtle central illumination */}
      <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_65%_35%,rgba(109,40,217,0.07),transparent_48%)]" />
    </div>
  )
}
