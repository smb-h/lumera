"use client"

import { useMemo, useState } from "react"

import { amount, Pager, Status, usePlant, type Fact } from "@/components/frame"
import { Icon } from "@/components/icons"
import { groupOf, paper, title } from "@/lib/plain"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"

const pageSize = 8
const groups = [
  { id: "all", label: "Everything" },
  { id: "pack", label: "What we packed" },
  { id: "power", label: "Power and gas" },
  { id: "price", label: "Cans and bottles" },
  { id: "chat", label: "What people said" },
]

export default function PapersPage() {
  const { actor, facts, reload, ready } = usePlant()
  const [query, setQuery] = useState("")
  const [group, setGroup] = useState("all")
  const [adding, setAdding] = useState(false)
  const [fact, setFact] = useState("")
  const [value, setValue] = useState("")
  const [notice, setNotice] = useState("")
  const [page, setPage] = useState(0)

  const shown = useMemo(() => {
    const text = query.trim().toLowerCase()
    return facts.filter((row) => {
      if (group !== "all" && groupOf(row.fact, row.source_file) !== group) return false
      if (!text) return true
      return `${title(row.fact)} ${row.value} ${paper(row.source_file)} ${row.stated_by}`.toLowerCase().includes(text)
    })
  }, [facts, query, group])
  const current = Math.min(page, Math.max(0, Math.ceil(shown.length / pageSize) - 1))
  const slice = shown.slice(current * pageSize, current * pageSize + pageSize)

  async function add(event: React.FormEvent) {
    event.preventDefault()
    if (!actor.trim()) {
      setNotice("Type your name at the top before you add a note.")
      return
    }
    const response = await fetch("/api/facts", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ actor, fact, value, stated_by: actor }),
    })
    if (!response.ok) {
      setNotice("The note was not saved.")
      return
    }
    setFact("")
    setValue("")
    setNotice("Saved.")
    await reload()
  }

  async function change(row: Fact, next: { value?: string; deleted?: boolean }) {
    if (!actor.trim()) {
      setNotice("Type your name at the top before you change a paper.")
      return
    }
    await fetch("/api/facts/change", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ actor, key: row.key, value: next.value ?? row.value, status: row.status, deleted: Boolean(next.deleted) }),
    })
    setNotice(next.deleted ? "Removed." : "Saved.")
    await reload()
  }

  async function upload(file: File) {
    if (!actor.trim()) {
      setNotice("Type your name at the top before you upload.")
      return
    }
    const content_base64 = await file.arrayBuffer().then((buffer) => {
      const bytes = new Uint8Array(buffer)
      let binary = ""
      for (let index = 0; index < bytes.length; index += 0x8000) {
        binary += String.fromCharCode(...bytes.subarray(index, index + 0x8000))
      }
      return btoa(binary)
    })
    const response = await fetch("/api/upload", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ actor, name: file.name, content_base64 }),
    })
    const body = await response.json()
    setNotice(response.ok ? `Read ${body.facts} lines from ${file.name}.` : "That file was not read.")
    await reload()
  }

  return (
    <section className="bg-[#fffaf3]">
      <div className="mx-auto flex max-w-[980px] flex-col gap-5 px-6 py-10">
        <h1 className="display text-[34px] text-[#9a4e1c]">The papers</h1>
        <p className="max-w-[36rem]">
          Bills, the packing list, the price sheet and the shift chat. Green means you can repeat the number. Anything else still needs a person.
        </p>
        <div className="flex gap-2 overflow-x-auto pb-1">
          {groups.map((item) => (
            <button
              key={item.id}
              type="button"
              className={`shrink-0 rounded-full px-4 py-2 text-sm ${group === item.id ? "bg-[#0f766e] text-[#f4fffc]" : "bg-[#e7f3ee] text-[#0f4c4c]"}`}
              onClick={() => {
                setGroup(item.id)
                setPage(0)
              }}
            >
              {item.label}
            </button>
          ))}
        </div>
        <div className="relative">
          <Icon name="search" className="pointer-events-none absolute top-3 left-4 size-5 text-[#0f766e]" />
          <Input
            aria-label="Search the papers"
            className="pl-11"
            placeholder="Search a bill, a drink or a person"
            value={query}
            onChange={(event) => {
              setQuery(event.target.value)
              setPage(0)
            }}
          />
        </div>
        <div className="flex items-center justify-between gap-3">
          <button type="button" className="text-[#0f766e]" onClick={() => setAdding((open) => !open)}>
            {adding ? "Close the note" : "Add a note"}
          </button>
          <label className="flex items-center gap-2 text-[#0f766e]">
            <Icon name="upload" />
            Upload a paper
            <input
              className="sr-only"
              type="file"
              onChange={(event) => {
                const file = event.target.files?.[0]
                if (file) void upload(file)
              }}
            />
          </label>
        </div>
        {adding ? (
          <form className="sheet flex flex-col gap-3" onSubmit={add}>
            <Input aria-label="What the note is about" placeholder="What is this about?" value={fact} onChange={(event) => setFact(event.target.value)} />
            <Input aria-label="What to remember" placeholder="What should we remember?" value={value} onChange={(event) => setValue(event.target.value)} />
            <Button type="submit">Save the note</Button>
          </form>
        ) : null}
        {notice ? <p className="text-[#0f4c4c]">{notice}</p> : null}
      </div>
      <ul key={`${group}-${current}`} className="page-in mx-auto max-w-[980px]">
        {slice.map((row) => (
          <li key={row.key} className="border-t border-[#f0e2d4] px-6 py-4">
            <div className="flex items-center justify-between gap-4">
              <p>{title(row.fact)}</p>
              <button type="button" className="flex min-h-11 items-center gap-1 px-2 text-[#8c3020]" onClick={() => void change(row, { deleted: true })}>
                <Icon name="trash" className="size-4" />
                Remove
              </button>
            </div>
            <input
              aria-label={`Value for ${title(row.fact)}`}
              className="display w-full bg-transparent text-[21px] text-[#9a4e1c] outline-none"
              defaultValue={amount(row)}
              onBlur={(event) => {
                if (event.target.value !== row.value && event.target.value !== amount(row)) {
                  void change(row, { value: event.target.value })
                }
              }}
            />
            <p className="mt-1 flex flex-wrap items-center gap-2 text-sm text-[#5c6b66]">
              <Status status={row.status} value={row.value} />
              {paper(row.source_file)}
            </p>
          </li>
        ))}
      </ul>
      {ready && shown.length === 0 ? <p className="px-6 py-6 text-[#5c6b66]">Nothing matches. Try another word, or show everything.</p> : null}
      {!ready ? <p className="px-6 py-6 text-[#5c6b66]">Opening the papers.</p> : null}
      <div className="mx-auto max-w-[980px]">
        <Pager page={current} count={shown.length} size={pageSize} onPage={setPage} />
      </div>
    </section>
  )
}
