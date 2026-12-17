"use client"

import { useState } from "react"

import { amount, Pager, usePlant } from "@/components/frame"
import { paper, title } from "@/lib/plain"

const hints: Record<string, string> = {
  estimated: "Wait for a real meter reading before you quote this.",
  contradicted: "Ask the person who said it which version stands.",
  unknown: "They were not sure. Ask them again.",
  approximate: "This was said as about. Ask for the paper.",
  second_hand: "This repeats a paper we do not have. Ask for it.",
  ambiguous: "The date can be read two ways. Do not guess the day.",
  corrected: "A later message the same day replaced this one.",
}

const pageSize = 4

export default function TodoPage() {
  const { facts } = usePlant()
  const [page, setPage] = useState(0)
  const rows = facts.filter((row) => row.status !== "read" && row.status !== "duplicate")
  const current = Math.min(page, Math.max(0, Math.ceil(rows.length / pageSize) - 1))
  const slice = rows.slice(current * pageSize, current * pageSize + pageSize)
  return (
    <section>
      <div className="bg-[#fff1c2] px-6 py-10 md:px-16">
        <div className="mx-auto max-w-[980px]">
          <h1 className="display text-[34px] text-[#7a5200] md:text-[48px]">What to do next</h1>
          <p className="mt-4 max-w-[36rem]">
            Each card is one thing the plant should not treat as settled. Do that thing, then come back to the papers.
          </p>
        </div>
      </div>
      <ul key={current} className="page-in bg-[#f3f6f4] px-4 py-4">
        {slice.map((row) => (
          <li key={row.key} className={`tile-${row.status} mb-3 rounded-[18px]`}>
            <div className="mx-auto max-w-[980px] px-6 py-10">
              <p className="display text-[28px]">{hints[row.status] || "Look at this before you use it."}</p>
              <p className="mt-4 text-[17px]">
                {title(row.fact)} is {amount(row)}
                {row.stated_by ? `, from ${row.stated_by}` : ""}. In {paper(row.source_file)}.
              </p>
            </div>
          </li>
        ))}
      </ul>
      <Pager page={current} count={rows.length} size={pageSize} onPage={setPage} />
    </section>
  )
}
