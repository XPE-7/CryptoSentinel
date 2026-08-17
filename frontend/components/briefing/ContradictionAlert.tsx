import Link from "next/link";
import type { Contradiction } from "@/lib/types";

export default function ContradictionAlert({ contradiction }: { contradiction: Contradiction }) {
  return (
    <Link
      href="/contradictions"
      className="flex flex-col gap-1 rounded-lg border border-clarified/40 bg-clarified/10 p-4 transition-colors hover:bg-clarified/15"
    >
      <p className="text-sm font-medium text-clarified">
        Conflicts with {contradiction.jurisdiction_b}&apos;s position on {contradiction.topic}
      </p>
      <p className="text-sm text-text">{contradiction.description}</p>
      <span className="mt-1 text-xs text-clarified">See all contradictions →</span>
    </Link>
  );
}
