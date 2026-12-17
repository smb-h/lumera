const names: Record<string, string> = {
  packed_litres: "Litres packed",
  work_order: "Works order",
  electricity_total: "Power bill",
  day_energy_07_00_24_00: "Daytime power",
  day_energy_07_00_24_00_amount: "Daytime power cost",
  night_energy_00_00_07_00: "Night power",
  night_energy_00_00_07_00_amount: "Night power cost",
  standing_charge: "Standing charge",
  standing_charge_amount: "Standing charge cost",
  demand_charge: "Demand charge",
  demand_charge_amount: "Demand charge cost",
  meter_day: "Day meter",
  meter_night: "Night meter",
  meter_maximum_demand: "Highest demand",
  cover_rule: "How many weeks of stock",
  filler_speed: "Filler speed",
  filler_cause: "Why the filler slowed",
  blend_limit: "Blend limit",
  gas_bill: "Gas bill",
  gas_billing: "How gas is billed",
  price_sheet_review: "December prices",
  price_instruction: "How to read the price list",
  cooling_saving: "Cooling saving",
  timer: "Heating timer",
  signoff: "Quality sign-off",
  changeover: "Changeover",
  annual_energy_cost: "Energy cost for the year",
  energy_share: "Share of the energy cost",
  stated_october_kwh: "October power, as retold",
  ro_flow: "Water plant flow",
  ro_flow_normal: "Normal water plant flow",
  ro_permeate_flow_normal: "Normal treated-water flow",
  ro_membranes_due: "When the membranes are due",
  line_plan: "Which line runs what",
  line_b_clock: "Line B clock",
  staff: "Who is on shift",
  cold_store: "Cold store",
  hot_tank: "Hot tank",
  chiller_2_speed: "Chiller speed",
  compressors_off: "Compressors off",
  glycol_supply_setpoint: "Glycol temperature",
}

const packs: Record<string, string> = {
  "CAN-330-B": "330 ml cans",
  "CAN-500-B": "500 ml cans",
  "BTL-G33": "glass bottles",
  "END-202-P": "can ends",
  "END-202-T": "new can ends",
  "CAP-28": "caps",
  "LBL-G33": "glass labels",
  "LBL-P15": "plastic labels",
  "FILM-S": "shrink film",
  "PRE-28-1L": "1 litre preforms",
  "PRE-28-1G": "preforms",
  "PRE-38-15": "preforms",
  "CRN-26": "crowns",
}

const files: Record<string, string> = {
  "IMG_4471.jpg": "the October bill photo",
  "IMG_4502.jpg": "the November bill photo",
  "shift-leads-group-chat.txt": "the shift leaders' chat",
  "ERP_export_packing_Nov2026.csv": "the November packing list",
  "Halvorsen_price_list_2026.xlsx": "the packaging price list",
  "scan_20261130_0912.pdf": "Imre's energy report",
  manual: "a note added here",
}

const trustWords: Record<string, string> = {
  read: "Safe to repeat",
  estimated: "Do not repeat",
  contradicted: "People disagree",
  approximate: "Only approximate",
  unknown: "Not sure yet",
  second_hand: "Second hand",
  corrected: "Replaced same day",
  duplicate: "Written twice",
  ambiguous: "Date unclear",
}

export function title(fact: string) {
  if (names[fact]) return names[fact]
  if (fact.startsWith("price.")) {
    const code = fact.slice("price.".length)
    return `Price of ${packs[code] || code}`
  }
  if (fact.startsWith("ro_permeate_flow_")) return "Treated-water flow"
  if (fact.startsWith("cold_store_")) return "Cold store temperature"
  const words = fact.replaceAll("_", " ")
  return words.charAt(0).toUpperCase() + words.slice(1)
}

export function paper(file: string) {
  return files[file] || file
}

export function trust(status: string, value = "") {
  if (status === "read" && value && !/^-?\d/.test(value)) return "On the record"
  return trustWords[status] || status.replaceAll("_", " ")
}

export function logLine(row: { actor: string; action: string; target: string }) {
  if (row.action === "asked") return `${row.actor} asked a question`
  if (row.action === "added") return `${row.actor} added a note`
  if (row.action === "deleted") return `${row.actor} removed a note`
  if (row.action === "uploaded") return `${row.actor} uploaded a paper`
  if (row.action === "changed") return `${row.actor} changed a figure`
  return `${row.actor} ${row.action}`
}

export function groupOf(fact: string, file: string) {
  if (file.endsWith(".csv") || fact === "packed_litres" || fact === "work_order") return "pack"
  if (fact.startsWith("price") || file.endsWith(".xlsx")) return "price"
  if (file.endsWith(".txt")) return "chat"
  return "power"
}
