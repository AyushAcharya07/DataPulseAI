
import { Outlet } from 'react-router-dom'
import AppSidebar from './AppSidebar'
import AppHeader from './AppHeader'
import AppBackground from './AppBackground'

export default function AppLayout() {
  return (
    <div className="relative isolate flex h-dvh w-full overflow-hidden bg-[#09091B]">
      <AppBackground />

      {/* Application sidebar */}
      <aside className="relative z-20 h-dvh w-[260px] shrink-0">
        <AppSidebar />
      </aside>

      {/* Main application area */}
      <div className="relative z-10 flex min-h-0 min-w-0 flex-1 flex-col overflow-hidden">
        <AppHeader />

        {/* Scrollable page content */}
        <main className="relative min-h-0 flex-1 overflow-x-hidden overflow-y-auto overscroll-contain">
          <div className="mx-auto w-full px-5 py-7 sm:px-7 sm:py-8 lg:px-9 lg:py-9 2xl:px-10">
            <Outlet />
          </div>
        </main>
      </div>
    </div>
  )
}
