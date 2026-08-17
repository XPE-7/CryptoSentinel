export default function Footer() {
  return (
    <footer className="border-t border-border">
      <div className="mx-auto max-w-6xl px-6 py-10 text-sm text-mist">
        <p className="font-display text-base text-bright">CryptoSentinel</p>
        <p className="mt-1">Every rule. Every country. Nothing missed.</p>
        <p className="mt-4 font-mono text-xs text-mist/70">
          Built with LangGraph, Cerebras, Qdrant, and Langfuse — see /sources for the live agent trace.
        </p>
      </div>
    </footer>
  );
}
