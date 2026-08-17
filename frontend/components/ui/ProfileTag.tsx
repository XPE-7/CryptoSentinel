import type { Profile } from "@/lib/types";

const LABELS: Record<Profile, string> = {
  cex: "Exchange",
  defi: "DeFi",
  custodian: "Custodian",
};

export default function ProfileTag({
  profile,
  filled = true,
}: {
  profile: Profile;
  filled?: boolean;
}) {
  return (
    <span
      className={`inline-flex items-center gap-1 rounded-full border px-2 py-0.5 text-[11px] font-medium ${
        filled ? "border-live/40 bg-live/10 text-live" : "border-border text-mist"
      }`}
    >
      {LABELS[profile]}
    </span>
  );
}
