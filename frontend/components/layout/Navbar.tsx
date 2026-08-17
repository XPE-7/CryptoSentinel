import Link from "next/link";

const LINKS = [
  { href: "/feed", label: "Feed" },
  { href: "/calendar", label: "Calendar" },
  { href: "/contradictions", label: "Contradictions" },
  { href: "/sources", label: "Sources" },
];

export default function Navbar() {
  return (
    <header className="sticky top-0 z-40 border-b border-border bg-ground/90 backdrop-blur">
      <nav className="mx-auto flex max-w-6xl items-center justify-between gap-3 px-4 py-4 sm:px-6">
        <Link href="/" className="shrink-0 font-display text-base font-bold text-bright sm:text-lg">
          CryptoSentinel
        </Link>
        <div className="flex items-center gap-3 overflow-x-auto text-xs text-mist sm:gap-6 sm:text-sm">
          {LINKS.map((link) => (
            <Link key={link.href} href={link.href} className="shrink-0 transition-colors hover:text-text">
              {link.label}
            </Link>
          ))}
        </div>
      </nav>
    </header>
  );
}
