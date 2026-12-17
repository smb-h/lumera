"use client"

import Link from "next/link"
import { usePathname } from "next/navigation"
import { createContext, useContext, useEffect, useState } from "react"

import { Icon } from "@/components/icons"
import { Button } from "@/components/ui/button"
import { logLine, title, trust } from "@/lib/plain"

export type Fact = {
  key: string
  fact: string
  value: string
  unit: string
  period_start: string
  period_end: string
  status: string
  source_file: string
  source_place: string
  stated_by: string
  stated_on: string
}

type LogRow = { id: number; at: string; actor: string; action: string; target: string; detail: string }

type Plant = {
  actor: string
  setActor: (value: string) => void
  facts: Fact[]
  log: LogRow[]
  reload: () => Promise<void>
  online: boolean
  ready: boolean
}

const PlantContext = createContext<Plant | null>(null)

export function usePlant() {
  const value = useContext(PlantContext)
  if (!value) throw new Error("missing plant")
  return value
}

const pages = [
  { href: "/", label: "This week", icon: "now" },
  { href: "/todo", label: "To do", icon: "suggested" },
  { href: "/papers", label: "Papers", icon: "records" },
]

const starters = [
  "What did we pay for power in October?",
  "Can I use the November power bill?",
  "What did Nell say about glass?",
]

export function Status({ status, value = "" }: { status: string; value?: string }) {
  return <span className={`status status-${status}`}>{trust(status, value)}</span>
}

export function Pager({
  page,
  count,
  size,
  onPage,
}: {
  page: number
  count: number
  size: number
  onPage: (page: number) => void
}) {
  const pages = Math.max(1, Math.ceil(count / size))
  const current = Math.min(page, pages - 1)
  return (
    <div className="flex items-center justify-between gap-3 px-6 py-4">
      <button
        type="button"
        aria-label="Previous page"
        disabled={current === 0}
        className="flex size-11 items-center justify-center rounded-full bg-[#e7f3ee] text-[#0f4c4c] disabled:opacity-40"
        onClick={() => onPage(current - 1)}
      >
        <Icon name="left" />
      </button>
      <p className="text-sm text-[#5c6b66]">
        {current + 1} of {pages}
      </p>
      <button
        type="button"
        aria-label="Next page"
        disabled={current >= pages - 1}
        className="flex size-11 items-center justify-center rounded-full bg-[#e7f3ee] text-[#0f4c4c] disabled:opacity-40"
        onClick={() => onPage(current + 1)}
      >
        <Icon name="right" />
      </button>
    </div>
  )
}

const months: Record<string, string> = {
  "2026-10": "October",
  "2026-11": "November",
  "2026-12": "December",
}

export function label(fact: string) {
  return title(fact)
}

export function when(row: Fact) {
  return months[row.period_start.slice(0, 7)] || ""
}

export function amount(row: Fact) {
  const numeric = /^-?\d+(\.\d+)?$/.test(row.value)
  if (row.unit === "USD" && numeric) {
    return Number(row.value).toLocaleString("en-US", {
      style: "currency",
      currency: "USD",
      minimumFractionDigits: row.value.includes(".") ? 2 : 0,
    })
  }
  const shown = numeric ? Number(row.value).toLocaleString("en-US") : row.value
  if (row.unit === "percent" && (shown.includes("%") || shown.toLowerCase().includes("percent"))) return shown
  if (!row.unit || shown.toLowerCase().includes(row.unit.toLowerCase())) return shown
  return `${shown} ${row.unit}`
}

export function Frame({ children }: { children: React.ReactNode }) {
  const path = usePathname()
  const [actor, setActor] = useState("")
  const [facts, setFacts] = useState<Fact[]>([])
  const [log, setLog] = useState<LogRow[]>([])
  const [online, setOnline] = useState(true)
  const [open, setOpen] = useState(false)
  const [question, setQuestion] = useState("")
  const [answer, setAnswer] = useState("")
  const [pending, setPending] = useState(false)
  const [ready, setReady] = useState(false)

  async function reload() {
    const [factResponse, logResponse] = await Promise.all([fetch("/api/facts"), fetch("/api/log")])
    if (factResponse.ok) setFacts(await factResponse.json())
    if (logResponse.ok) setLog(await logResponse.json())
    setReady(true)
  }

  useEffect(() => {
    const saved = localStorage.getItem("lumera-actor") || ""
    setActor(saved)
    void reload()
    const up = () => setOnline(true)
    const down = () => setOnline(false)
    setOnline(navigator.onLine)
    window.addEventListener("online", up)
    window.addEventListener("offline", down)
    return () => {
      window.removeEventListener("online", up)
      window.removeEventListener("offline", down)
    }
  }, [])

  function remember(name: string) {
    setActor(name)
    localStorage.setItem("lumera-actor", name)
  }

  async function ask(event: React.FormEvent) {
    event.preventDefault()
    if (!online) return
    if (!actor.trim()) {
      setAnswer("Say who you are before you ask.")
      return
    }
    if (!question.trim()) return
    setPending(true)
    try {
      const response = await fetch("/api/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question, actor, page: path }),
      })
      const body = await response.json()
      setAnswer(body.answer || "The model did not answer.")
      await reload()
    } catch {
      setAnswer("The model did not answer.")
    } finally {
      setPending(false)
    }
  }

  return (
    <PlantContext.Provider value={{ actor, setActor: remember, facts, log, reload, online, ready }}>
      <header className="fixed inset-x-0 top-0 z-30 flex h-11 items-center justify-between bg-[#0f4c4c] px-4 text-[#f4fffc]">
        <span className="text-xs tracking-tight">Lumera</span>
        <input
          aria-label="Your name"
          className="w-36 bg-transparent text-right text-xs text-[#f4fffc] outline-none placeholder:text-[#b7ddd6]"
          placeholder="Your name"
          value={actor}
          onChange={(event) => remember(event.target.value)}
        />
      </header>
      <div className="pt-11 pb-28">
        <div key={path} className="page-in">
          {children}
        </div>
        <section className="bg-[#e7f3ee] px-6 py-12">
          <h2 className="display text-[21px] text-[#0f4c4c]">Who did what</h2>
          {log.length ? (
            <ul className="mt-4 flex flex-col gap-3 text-[#333333]">
              {log.slice(0, 5).map((row) => (
                <li key={row.id}>{logLine(row)}</li>
              ))}
            </ul>
          ) : (
            <p className="mt-4 text-[#7a7a7a]">No one has changed a record yet.</p>
          )}
        </section>
      </div>
      <div className="fixed inset-x-0 bottom-14 z-30">
        {online ? (
          <div className="mx-auto max-w-[980px]">
            {open ? (
              <form className="sheet flex flex-col gap-3 border-t border-[#d5e4de] bg-[#fffaf3]/95 px-6 py-4 backdrop-blur" onSubmit={ask}>
                <p className="text-sm text-[#5c6b66]">Ask in everyday words. The answer uses only the papers.</p>
                <div className="flex flex-col gap-2">
                  {starters.map((prompt) => (
                    <button
                      key={prompt}
                      type="button"
                      className="rounded-full bg-[#fff6ea] px-4 py-2 text-left text-sm text-[#9a4e1c]"
                      onClick={() => setQuestion(prompt)}
                    >
                      {prompt}
                    </button>
                  ))}
                </div>
                <textarea
                  aria-label="Message"
                  className="min-h-20 rounded-[18px] bg-[#fff6ea] p-4 text-[17px] outline-none focus-visible:ring-2 focus-visible:ring-[#0f766e]"
                  value={question}
                  onChange={(event) => setQuestion(event.target.value)}
                  disabled={pending}
                />
                <div className="flex items-center justify-between">
                  <button type="button" className="flex h-11 items-center gap-2 text-[#9a4e1c]" onClick={() => setOpen(false)}>
                    <Icon name="close" />
                    Close
                  </button>
                  <Button type="submit" disabled={pending}>
                    {pending ? "Asking" : "Ask"}
                  </Button>
                </div>
                {answer ? <p>{answer}</p> : null}
              </form>
            ) : (
              <div className="flex justify-end px-4 pb-3">
                <button type="button" className="flex h-11 items-center gap-2 rounded-full bg-[#9a4e1c] px-5 text-[#fff6ea]" onClick={() => setOpen(true)}>
                  <Icon name="ask" />
                  Ask a question
                </button>
              </div>
            )}
          </div>
        ) : (
          <p className="mx-4 mb-3 rounded-full bg-white/90 px-4 py-3 text-center text-[#7a7a7a] backdrop-blur">
            Chat is off while the line is offline.
          </p>
        )}
      </div>
      <nav
        aria-label="Pages"
        className="fixed inset-x-0 bottom-0 z-30 flex h-14 border-t border-[#d5e4de] bg-white/95 backdrop-blur pb-[env(safe-area-inset-bottom)]"
      >
        {pages.map((page) => {
          const active = page.href === path
          return (
            <Link
              key={page.href}
              href={page.href}
              className={`flex flex-1 flex-col items-center justify-center gap-0.5 text-[11px] ${active ? "text-[#0f766e]" : "text-[#5c6b66]"}`}
            >
              <span className={`flex size-7 items-center justify-center rounded-full ${active ? "bg-[#d7f3f0]" : ""}`}>
                <Icon name={page.icon} className="size-4" />
              </span>
              {page.label}
            </Link>
          )
        })}
      </nav>
    </PlantContext.Provider>
  )
}
