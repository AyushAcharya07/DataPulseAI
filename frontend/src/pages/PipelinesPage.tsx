
import { useEffect, useMemo, useState } from 'react'
import {
  Activity,
  AlertCircle,
  CheckCircle2,
  ChevronDown,
  Clock3,
  Database,
  Layers3,
  LoaderCircle,
  RefreshCw,
  Search,
  Workflow,
} from 'lucide-react'

import { ApiError, pipelineApi } from '../services/api'
import { useAuth } from '../context/AuthContext'
import type { PipelineRecord } from '../types/pipeline'

function formatDate(value: string): string {
  const date = new Date(value)

  if (Number.isNaN(date.getTime())) {
    return '—'
  }

  return new Intl.DateTimeFormat('en-IN', {
    dateStyle: 'medium',
    timeStyle: 'short',
  }).format(date)
}

function StatusBadge({ status }: { status: string }) {
  const normalizedStatus = status.toUpperCase()

  const styles =
    normalizedStatus === 'ACTIVE'
      ? 'border-emerald-400/20 bg-emerald-400/10 text-emerald-300'
      : normalizedStatus === 'INACTIVE'
        ? 'border-amber-400/20 bg-amber-400/10 text-amber-300'
        : 'border-white/10 bg-white/[0.05] text-[#AAA6C2]'

  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full border px-3 py-1 text-[10px] font-semibold tracking-wide ${styles}`}
    >
      <span className="h-1.5 w-1.5 rounded-full bg-current" />
      {normalizedStatus}
    </span>
  )
}

export default function PipelinesPage() {
  const { accessToken, workspaces } = useAuth()

  const [selectedWorkspaceId, setSelectedWorkspaceId] = useState('')
  const [pipelines, setPipelines] = useState<PipelineRecord[]>([])
  const [error, setError] = useState('')
  const [searchQuery, setSearchQuery] = useState('')
  const [refreshVersion, setRefreshVersion] = useState(0)
  const [loadedRequestKey, setLoadedRequestKey] = useState('')

  const selectedWorkspaceExists = workspaces.some(
    (workspace) => workspace.workspace_id === selectedWorkspaceId,
  )

  const effectiveWorkspaceId =
    workspaces.length === 1
      ? workspaces[0].workspace_id
      : selectedWorkspaceExists
        ? selectedWorkspaceId
        : ''

  const requestKey = effectiveWorkspaceId
    ? `${effectiveWorkspaceId}:${refreshVersion}:${accessToken ? 'authenticated' : 'unauthenticated'}`
    : ''

  const loading = Boolean(requestKey) && loadedRequestKey !== requestKey

  useEffect(() => {
    if (!accessToken || !effectiveWorkspaceId || !requestKey) {
      return
    }

    let cancelled = false

    pipelineApi
      .list(accessToken, effectiveWorkspaceId)
      .then((records) => {
        if (cancelled) return

        setPipelines(records)
        setError('')
        setLoadedRequestKey(requestKey)
      })
      .catch((err: unknown) => {
        if (cancelled) return

        setPipelines([])
        setError(
          err instanceof ApiError
            ? err.detail
            : 'Unable to load pipelines. Please try again.',
        )
        setLoadedRequestKey(requestKey)
      })

    return () => {
      cancelled = true
    }
  }, [accessToken, effectiveWorkspaceId, requestKey])

  const filteredPipelines = useMemo(() => {
    const query = searchQuery.trim().toLowerCase()

    if (!query) {
      return pipelines
    }

    return pipelines.filter((pipeline) => {
      return (
        pipeline.pipeline_name.toLowerCase().includes(query) ||
        (pipeline.description ?? '').toLowerCase().includes(query) ||
        pipeline.status.toLowerCase().includes(query)
      )
    })
  }, [pipelines, searchQuery])

  const activeCount = pipelines.filter(
    (pipeline) => pipeline.status.toUpperCase() === 'ACTIVE',
  ).length

  const inactiveCount = pipelines.filter(
    (pipeline) => pipeline.status.toUpperCase() === 'INACTIVE',
  ).length

  const handleRefresh = () => {
    setRefreshVersion((current) => current + 1)
  }

  return (
    <main className="relative isolate min-h-full overflow-hidden px-6 py-7 xl:px-8 2xl:px-10">
      <div className="pointer-events-none absolute -top-36 left-[35%] -z-10 h-[460px] w-[620px] rounded-full bg-violet-700/10 blur-[150px]" />

      <div className="relative z-10 mx-auto w-full max-w-[1800px]">
        <div className="mb-8 flex flex-col justify-between gap-5 xl:flex-row xl:items-end">
          <div>
            <div className="mb-3 flex items-center gap-2 text-xs font-medium text-[#AAA6C2]">
              <span className="h-2 w-2 rounded-full bg-violet-400 shadow-[0_0_12px_rgba(167,139,250,0.8)]" />
              Pipeline management
            </div>

            <h1 className="text-3xl font-bold tracking-tight text-white sm:text-4xl">
              Pipeline Registry
            </h1>

            <p className="mt-2 max-w-2xl text-sm leading-6 text-[#9692AE]">
              Manage your registered Python pipelines and keep their
              configuration and lifecycle organized.
            </p>
          </div>

          <button
            type="button"
            onClick={handleRefresh}
            disabled={loading || !effectiveWorkspaceId}
            className="inline-flex h-11 items-center justify-center gap-2 self-start rounded-xl border border-white/10 bg-white/[0.04] px-4 text-xs font-semibold text-[#D7D3E8] transition hover:border-violet-400/30 hover:bg-violet-500/10 disabled:cursor-not-allowed disabled:opacity-40 xl:self-auto"
          >
            <RefreshCw size={14} className={loading ? 'animate-spin' : ''} />
            Refresh registry
          </button>
        </div>

        <section className="mb-7 rounded-2xl border border-violet-300/[0.12] bg-[#111122]/90 p-5 shadow-[0_12px_45px_rgba(0,0,0,0.18)] backdrop-blur-xl">
          <div className="mb-3 flex items-center gap-2">
            <Layers3 size={16} className="text-violet-300" />
            <h2 className="text-sm font-semibold text-white">
              Active workspace
            </h2>
          </div>

          {workspaces.length === 0 ? (
            <p className="text-sm text-rose-300">
              No workspace is associated with this account.
            </p>
          ) : workspaces.length === 1 ? (
            <div className="flex items-center gap-3 rounded-xl border border-white/[0.07] bg-white/[0.025] px-4 py-3">
              <Database size={17} className="text-violet-300" />
              <span className="text-sm font-medium text-white">
                {workspaces[0].name}
              </span>
              <span className="ml-auto text-[10px] font-semibold uppercase tracking-wider text-[#85819D]">
                {workspaces[0].role}
              </span>
            </div>
          ) : (
            <div className="relative max-w-xl">
              <select
                value={effectiveWorkspaceId}
                onChange={(event) =>
                  setSelectedWorkspaceId(event.target.value)
                }
                className="h-12 w-full appearance-none rounded-xl border border-white/10 bg-[#19182D] px-4 pr-10 text-sm text-white outline-none transition focus:border-violet-400/50"
              >
                <option value="">Select a workspace</option>
                {workspaces.map((workspace) => (
                  <option
                    key={workspace.workspace_id}
                    value={workspace.workspace_id}
                  >
                    {workspace.name} · {workspace.role}
                  </option>
                ))}
              </select>

              <ChevronDown
                size={16}
                className="pointer-events-none absolute right-4 top-1/2 -translate-y-1/2 text-[#9692AE]"
              />
            </div>
          )}
        </section>

        {effectiveWorkspaceId && (
          <>
            <section className="mb-7 grid grid-cols-1 gap-4 sm:grid-cols-3">
              <div className="rounded-2xl border border-violet-300/[0.12] bg-[#111122]/90 p-5">
                <div className="flex items-center justify-between">
                  <span className="text-xs text-[#9692AE]">
                    Total registered
                  </span>
                  <Database size={17} className="text-violet-300" />
                </div>
                <p className="mt-3 text-3xl font-bold text-white">
                  {loading ? '—' : pipelines.length}
                </p>
                <p className="mt-1 text-[11px] text-[#85819D]">
                  Pipelines in this workspace
                </p>
              </div>

              <div className="rounded-2xl border border-emerald-400/15 bg-[#111122]/90 p-5">
                <div className="flex items-center justify-between">
                  <span className="text-xs text-[#9692AE]">
                    Active pipelines
                  </span>
                  <CheckCircle2 size={17} className="text-emerald-300" />
                </div>
                <p className="mt-3 text-3xl font-bold text-white">
                  {loading ? '—' : activeCount}
                </p>
                <p className="mt-1 text-[11px] text-[#85819D]">
                  Currently enabled
                </p>
              </div>

              <div className="rounded-2xl border border-amber-400/15 bg-[#111122]/90 p-5">
                <div className="flex items-center justify-between">
                  <span className="text-xs text-[#9692AE]">
                    Inactive pipelines
                  </span>
                  <Activity size={17} className="text-amber-300" />
                </div>
                <p className="mt-3 text-3xl font-bold text-white">
                  {loading ? '—' : inactiveCount}
                </p>
                <p className="mt-1 text-[11px] text-[#85819D]">
                  Currently disabled
                </p>
              </div>
            </section>

            <section className="overflow-hidden rounded-2xl border border-violet-300/[0.12] bg-[#111122]/90 shadow-[0_12px_45px_rgba(0,0,0,0.18)] backdrop-blur-xl">
              <div className="flex flex-col gap-4 border-b border-white/[0.07] p-5 sm:flex-row sm:items-center sm:justify-between">
                <div>
                  <div className="flex items-center gap-2">
                    <Workflow size={17} className="text-violet-300" />
                    <h2 className="text-sm font-semibold text-white">
                      Registered pipelines
                    </h2>
                  </div>
                  <p className="mt-1 text-[11px] text-[#85819D]">
                    Pipeline records retrieved from your workspace.
                  </p>
                </div>

                <div className="relative w-full sm:max-w-xs">
                  <Search
                    size={15}
                    className="absolute left-3 top-1/2 -translate-y-1/2 text-[#77738F]"
                  />
                  <input
                    type="search"
                    value={searchQuery}
                    onChange={(event) => setSearchQuery(event.target.value)}
                    placeholder="Search pipelines..."
                    className="h-10 w-full rounded-xl border border-white/10 bg-white/[0.035] pl-9 pr-3 text-xs text-white outline-none transition placeholder:text-[#77738F] focus:border-violet-400/40"
                  />
                </div>
              </div>

              {error && (
                <div className="m-5 flex items-start gap-3 rounded-xl border border-rose-400/20 bg-rose-400/[0.06] p-4">
                  <AlertCircle
                    size={17}
                    className="mt-0.5 shrink-0 text-rose-300"
                  />
                  <div>
                    <p className="text-xs font-semibold text-rose-200">
                      Unable to retrieve pipelines
                    </p>
                    <p className="mt-1 text-xs leading-5 text-rose-200/75">
                      {error}
                    </p>
                    <button
                      type="button"
                      onClick={handleRefresh}
                      className="mt-3 text-xs font-semibold text-rose-200 underline underline-offset-4"
                    >
                      Try again
                    </button>
                  </div>
                </div>
              )}

              {loading ? (
                <div className="flex min-h-64 flex-col items-center justify-center gap-3">
                  <LoaderCircle
                    size={25}
                    className="animate-spin text-violet-300"
                  />
                  <p className="text-xs text-[#9692AE]">
                    Loading workspace pipelines...
                  </p>
                </div>
              ) : !error && pipelines.length === 0 ? (
                <div className="flex min-h-72 flex-col items-center justify-center px-5 text-center">
                  <div className="mb-4 flex h-14 w-14 items-center justify-center rounded-2xl border border-violet-400/20 bg-violet-500/10">
                    <Database size={24} className="text-violet-300" />
                  </div>
                  <h3 className="text-base font-semibold text-white">
                    No pipelines registered yet
                  </h3>
                  <p className="mt-2 max-w-md text-xs leading-6 text-[#9692AE]">
                    This workspace is ready for its first pipeline. Registered
                    Python ETL scripts will appear here.
                  </p>
                </div>
              ) : !error && filteredPipelines.length === 0 ? (
                <div className="flex min-h-48 flex-col items-center justify-center px-5 text-center">
                  <Search size={22} className="mb-3 text-[#77738F]" />
                  <p className="text-sm font-medium text-white">
                    No matching pipelines
                  </p>
                  <p className="mt-1 text-xs text-[#85819D]">
                    Try another search term.
                  </p>
                </div>
              ) : (
                <div className="overflow-x-auto">
                  <table className="w-full min-w-[760px] text-left">
                    <thead>
                      <tr className="border-b border-white/[0.07] bg-white/[0.02]">
                        <th className="px-5 py-4 text-[10px] font-semibold uppercase tracking-wider text-[#85819D]">
                          Pipeline
                        </th>
                        <th className="px-5 py-4 text-[10px] font-semibold uppercase tracking-wider text-[#85819D]">
                          Status
                        </th>
                        <th className="px-5 py-4 text-[10px] font-semibold uppercase tracking-wider text-[#85819D]">
                          Configuration
                        </th>
                        <th className="px-5 py-4 text-[10px] font-semibold uppercase tracking-wider text-[#85819D]">
                          Created
                        </th>
                        <th className="px-5 py-4 text-[10px] font-semibold uppercase tracking-wider text-[#85819D]">
                          Last updated
                        </th>
                      </tr>
                    </thead>

                    <tbody>
                      {filteredPipelines.map((pipeline) => (
                        <PipelineRow
                          key={pipeline.pipeline_id}
                          pipeline={pipeline}
                        />
                      ))}
                    </tbody>
                  </table>
                </div>
              )}

              {!loading && !error && pipelines.length > 0 && (
                <div className="flex items-center justify-between border-t border-white/[0.07] px-5 py-4">
                  <span className="text-[11px] text-[#85819D]">
                    Showing {filteredPipelines.length} of {pipelines.length}{' '}
                    pipelines
                  </span>
                  <span className="flex items-center gap-1.5 text-[10px] text-[#85819D]">
                    <Clock3 size={12} />
                    Live registry data
                  </span>
                </div>
              )}
            </section>
          </>
        )}

        {!effectiveWorkspaceId && workspaces.length > 1 && (
          <div className="rounded-2xl border border-violet-300/[0.12] bg-[#111122]/90 px-6 py-12 text-center">
            <Layers3 size={25} className="mx-auto mb-3 text-violet-300" />
            <h2 className="text-base font-semibold text-white">
              Select a workspace to continue
            </h2>
            <p className="mt-2 text-xs text-[#9692AE]">
              Your pipeline registry is isolated by workspace. Choose the
              workspace whose pipelines you want to view.
            </p>
          </div>
        )}
      </div>
    </main>
  )
}

function PipelineRow({ pipeline }: { pipeline: PipelineRecord }) {
  const configurationEntries = Object.keys(pipeline.configuration ?? {})

  return (
    <tr className="border-b border-white/[0.045] transition hover:bg-violet-500/[0.035]">
      <td className="px-5 py-4">
        <div className="flex items-center gap-3">
          <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border border-violet-400/15 bg-violet-500/10">
            <Workflow size={16} className="text-violet-300" />
          </div>
          <div className="min-w-0">
            <p className="truncate text-xs font-semibold text-white">
              {pipeline.pipeline_name}
            </p>
            <p className="mt-1 max-w-xs truncate text-[10px] text-[#85819D]">
              {pipeline.description || 'No description provided'}
            </p>
          </div>
        </div>
      </td>

      <td className="px-5 py-4">
        <StatusBadge status={pipeline.status} />
      </td>

      <td className="px-5 py-4">
        <span className="text-xs text-[#C1BDD3]">
          {configurationEntries.length} setting
          {configurationEntries.length === 1 ? '' : 's'}
        </span>
      </td>

      <td className="px-5 py-4 text-xs text-[#AAA6C2]">
        {formatDate(pipeline.created_at)}
      </td>

      <td className="px-5 py-4 text-xs text-[#AAA6C2]">
        {formatDate(pipeline.updated_at)}
      </td>
    </tr>
  )
}
