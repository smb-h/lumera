"use client"

import Link from "next/link"

import { amount, Status, usePlant, when } from "@/components/frame"
import { paper, title } from "@/lib/plain"

const live = new Set(["electricity_total", "filler_speed", "cover_rule", "blend_limit", "gas_bill", "price_sheet_review"])

export default function WeekPage() {
  const { facts } = usePlant()
  const spoken = facts.find((row) => row.fact === "electricity_total" && row.status === "read" && row.source_file.endsWith(".jpg"))
  const open = facts.filter((row) => row.status !== "read" && row.status !== "duplicate")
  const rows = facts.filter((row) => live.has(row.fact) && row.status !== "duplicate" && row.key !== spoken?.key)
  return (
    <section>
      <div className="bg-[#e7f3ee] px-6 py-10 md:px-16">
        <div className="mx-auto max-w-[980px]">
          <p className="text-sm text-[#0f766e]">Lumera Drinks</p>
          <h1 className="display mt-2 text-[34px] text-[#0f4c4c] md:text-[48px]">This week at the plant</h1>
          <p className="mt-4 max-w-[36rem]">
            We cook a malt base and fill classic, lemon, peach and apple drinks on two lines. About 90 people work here.
            This page says which numbers you can repeat, and which ones still need a person.
          </p>
        </div>
      </div>
      <div className="bg-[#9a4e1c] px-6 py-14 text-[#fff6ea] md:px-16">
        <div className="mx-auto max-w-[980px] text-center">
          {spoken ? (
            <>
              <p className="text-sm text-[#ffd7b0]">You can say this number</p>
              <p className="display mt-3 text-[40px] md:text-[56px]">{amount(spoken)}</p>
              <p className="mt-4 text-[21px]">{when(spoken)} power bill</p>
              <p className="mt-2 text-sm text-[#ffd7b0]">From {paper(spoken.source_file)}.</p>
            </>
          ) : (
            <p className="display text-[34px]">Nothing here is safe to repeat yet.</p>
          )}
        </div>
      </div>
      <div className="bg-[#fffaf3] px-6 py-10 md:px-16">
        <div className="mx-auto flex max-w-[980px] flex-col gap-4">
          <h2 className="display text-[28px] text-[#9a4e1c]">Needs a person</h2>
          <p>{open.length} notes are not safe to repeat as measurements.</p>
          <Link href="/todo" className="w-fit rounded-full bg-[#0f766e] px-5 py-3 text-[#f4fffc]">
            See what to do
          </Link>
          <ul className="mt-2 flex flex-col gap-3">
            {rows.map((row) => (
              <li key={row.key} className="rounded-[18px] bg-white px-4 py-4">
                <p className="display text-[21px] text-[#9a4e1c]">{title(row.fact)}</p>
                <p className="mt-1">{amount(row)}</p>
                <p className="mt-2 flex flex-wrap items-center gap-2 text-sm text-[#5c6b66]">
                  <Status status={row.status} value={row.value} />
                  {row.stated_by ? `${row.stated_by}, ` : ""}
                  {paper(row.source_file)}
                </p>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </section>
  )
}
