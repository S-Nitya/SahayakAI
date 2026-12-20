import Brand from "../components/brand";
import { Button } from "../components/ui/button";
import Link from "next/link";
import {
  ArrowUpRight,
  Files,
  MessagesSquare,
  Columns2,
  ScanText,
  BookMarked,
} from "lucide-react";
export default function Home() {
  return (
    <main className="mx-auto max-w-6xl px-6">
      <header className="flex items-center justify-between py-7">
        <Brand />
        <Button asChild variant="outline">
          <Link href="/dashboard">
            Workspace <ArrowUpRight size={16} />
          </Link>
        </Button>
      </header>
      <section className="grid items-center gap-12 pt-14 pb-20 md:grid-cols-[1.08fr_1fr] md:pt-24">
        <div>
          <div className="eyebrow">Group life insurance</div>
          <h1 className="my-6 text-[clamp(3rem,5.7vw,5rem)] leading-[1.04] font-semibold tracking-[-.065em]">
            Your policy,
            <br />
            <span className="text-indigo-600">in plain words.</span>
          </h1>
          <p className="max-w-md text-lg leading-8 text-slate-600">
            Ask questions, compare benefits and jump straight to the page behind
            each answer.
          </p>
          <Button asChild className="mt-8 px-6 py-4 text-base">
            <Link href="/documents">
              Upload a policy <ArrowUpRight size={19} />
            </Link>
          </Button>
        </div>
        <div className="illustration">
          <article className="paper">
            <div className="flex justify-between text-xs font-semibold tracking-wider text-slate-500">
              <BookMarked />
              ILLUSTRATIVE POLICY
            </div>
            <h2 className="mt-8 font-serif text-3xl">Group life cover</h2>
            <hr className="my-5 border-slate-200" />
            <b>03 &nbsp; Eligibility</b>
            <p className="mt-3 font-serif leading-7 text-slate-600">
              All permanent employees are eligible for cover.{" "}
              <mark>Coverage begins on the first day of employment.</mark>
            </p>
            <div className="mt-7 flex items-center gap-2 text-sm font-semibold text-indigo-600">
              <ScanText size={18} /> Page 4 · Eligibility
            </div>
          </article>
          <div className="bubble">When does my cover begin?</div>
        </div>
      </section>
      <section className="grid gap-7 border-t border-slate-200 py-10 sm:grid-cols-3">
        {[
          [
            Files,
            "Organise policies",
            "Keep searchable PDFs in a private browser workspace.",
          ],
          [
            MessagesSquare,
            "Ask follow-ups",
            "Continue a conversation with the same policies in view.",
          ],
          [
            Columns2,
            "Compare cover",
            "Check benefits and exclusions side by side.",
          ],
        ].map(([I, t, d]) => (
          <div key={String(t)}>
            <I className="mb-4 text-indigo-600" />
            <h2 className="font-semibold">{String(t)}</h2>
            <p className="mt-2 text-sm text-slate-500">{String(d)}</p>
          </div>
        ))}
      </section>
    </main>
  );
}
