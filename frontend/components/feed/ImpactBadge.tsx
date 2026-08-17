import ProfileTag from "@/components/ui/ProfileTag";
import type { ImpactLevel, Profile } from "@/lib/types";

const PROFILES: Profile[] = ["cex", "defi", "custodian"];

export default function ImpactBadge({
  cex,
  defi,
  custodian,
}: {
  cex: ImpactLevel | null;
  defi: ImpactLevel | null;
  custodian: ImpactLevel | null;
}) {
  const levels: Record<Profile, ImpactLevel | null> = { cex, defi, custodian };

  return (
    <div className="flex items-center gap-1.5">
      {PROFILES.map((profile) => {
        const level = levels[profile];
        const affected = level !== null && level !== "not_applicable";
        return <ProfileTag key={profile} profile={profile} filled={affected} />;
      })}
    </div>
  );
}
