export function Icon({ name, className = "size-5" }: { name: string; className?: string }) {
  const props = {
    viewBox: "0 0 24 24",
    fill: "none",
    stroke: "currentColor",
    strokeWidth: 1.8,
    strokeLinecap: "round" as const,
    strokeLinejoin: "round" as const,
    className,
    "aria-hidden": true,
  }
  if (name === "records") {
    return (
      <svg {...props}>
        <path d="M8 7h11M8 12h11M8 17h11" />
        <path d="M4 7h.01M4 12h.01M4 17h.01" />
      </svg>
    )
  }
  if (name === "now") {
    return (
      <svg {...props}>
        <circle cx="12" cy="12" r="8" />
        <path d="M12 8v4l3 2" />
      </svg>
    )
  }
  if (name === "suggested") {
    return (
      <svg {...props}>
        <path d="M12 3l1.6 4.8L18 9.5l-4.4 1.6L12 16l-1.6-4.9L6 9.5l4.4-1.7L12 3z" />
        <path d="M18 14l.7 2 2 .7-2 .7-.7 2-.7-2-2-.7 2-.7.7-2z" />
      </svg>
    )
  }
  if (name === "search") {
    return (
      <svg {...props}>
        <circle cx="11" cy="11" r="6" />
        <path d="M16 16l4 4" />
      </svg>
    )
  }
  if (name === "upload") {
    return (
      <svg {...props}>
        <path d="M12 16V6" />
        <path d="M8 9l4-4 4 4" />
        <path d="M5 19h14" />
      </svg>
    )
  }
  if (name === "trash") {
    return (
      <svg {...props}>
        <path d="M5 7h14" />
        <path d="M9 7V5h6v2" />
        <path d="M8 7l1 12h6l1-12" />
      </svg>
    )
  }
  if (name === "left") {
    return (
      <svg {...props}>
        <path d="M14 6l-6 6 6 6" />
      </svg>
    )
  }
  if (name === "right") {
    return (
      <svg {...props}>
        <path d="M10 6l6 6-6 6" />
      </svg>
    )
  }
  if (name === "close") {
    return (
      <svg {...props}>
        <path d="M7 7l10 10M17 7L7 17" />
      </svg>
    )
  }
  return (
    <svg {...props}>
      <path d="M6 16V8a2 2 0 012-2h8v8a2 2 0 01-2 2H6z" />
      <path d="M6 16l-2 3" />
    </svg>
  )
}
