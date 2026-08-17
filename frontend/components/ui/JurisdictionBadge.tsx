import { jurisdictionColors, jurisdictionInfo } from "@/lib/tokens";

export default function JurisdictionBadge({
  code,
  size = "md",
}: {
  code: string;
  size?: "sm" | "md";
}) {
  const info = jurisdictionInfo[code];
  const color = jurisdictionColors[code] ?? "#8899AA";
  const padding = size === "sm" ? "px-2 py-0.5 text-xs" : "px-2.5 py-1 text-sm";

  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-md border font-medium ${padding}`}
      style={{ borderColor: `${color}55`, backgroundColor: `${color}1a`, color }}
    >
      {info && <span className="leading-none">{info.flag}</span>}
      <span>{code}</span>
    </span>
  );
}
