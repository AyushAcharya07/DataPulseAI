
import type { SVGProps } from 'react'

interface LogoProps {
  compact?: boolean
  className?: string
  iconSize?: number
}

function PulseMark({ ...props }: SVGProps<SVGSVGElement>) {
  return (
    <svg
      viewBox="0 0 48 48"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      aria-hidden="true"
      {...props}
    >
      <defs>
        <linearGradient id="pulse-gradient" x1="5" y1="5" x2="43" y2="43">
          <stop offset="0%" stopColor="#C4B5FD" />
          <stop offset="55%" stopColor="#8B5CF6" />
          <stop offset="100%" stopColor="#6366F1" />
        </linearGradient>
      </defs>

      <rect
        x="3"
        y="3"
        width="42"
        height="42"
        rx="14"
        fill="#17152B"
        stroke="#8B5CF6"
        strokeOpacity="0.3"
      />

      <path
        d="M10 25H17L21 16L27 33L31 23L34 25H38"
        stroke="url(#pulse-gradient)"
        strokeWidth="3"
        strokeLinecap="round"
        strokeLinejoin="round"
      />

      <circle cx="10" cy="25" r="2" fill="#C4B5FD" />
      <circle cx="38" cy="25" r="2" fill="#8B5CF6" />
    </svg>
  )
}

export default function Logo({
  compact = false,
  className = '',
  iconSize = 42,
}: LogoProps) {
  return (
    <div className={`inline-flex items-center gap-3 ${className}`}>
      <PulseMark
        width={iconSize}
        height={iconSize}
        className="shrink-0"
      />

      {!compact && (
        <span className="flex items-baseline gap-1.5 whitespace-nowrap">
          <span className="text-[19px] font-bold tracking-[-0.8px] text-white">
            DataPulse
          </span>
          <span className="text-[19px] font-bold tracking-wide text-violet-400">
            AI
          </span>
        </span>
      )}
    </div>
  )
}
