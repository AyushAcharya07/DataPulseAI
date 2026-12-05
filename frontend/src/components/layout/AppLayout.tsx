
import { Outlet } from 'react-router-dom'
import AppSidebar from './AppSidebar'
import AppHeader from './AppHeader'
import AppBackground from './AppBackground'

export default function AppLayout() {
  return (
    <div className="relative isolate flex h-dvh w-full overflow-hidden bg-[#09091B]">
      <AppBackground />

      {/* Fixed-height sidebar */}
      <aside className="relative z-20 h-dvh w-[260px] shrink-0">
        <AppSidebar />
      </aside>

      {/* Main application area */}
      <div className="relative z-10 flex min-h-0 min-w-0 flex-1 flex-col overflow-hidden">
        <AppHeader />

        {/* Only this area scrolls */}
        <main className="relative min-h-0 flex-1 overflow-x-hidden overflow-y-auto overscroll-contain">
          <Outlet />
        </main>
      </div>
    </div>
  )
}
