"use client";
import { useState, useEffect, useRef } from "react";
import Link from "next/link";
import {
  LayoutDashboard,
  Files,
  MessagesSquare,
  Columns2,
  ArrowUpRight,
  Plus,
  Trash2,
  FileText,
  Send,
  ThumbsUp,
  ThumbsDown,
  LoaderCircle,
  Upload,
  ShieldCheck,
} from "lucide-react";
import Brand from "./brand";
import { Button } from "./ui/button";
import { Evidence, Viewer } from "./citations/viewer";
import { api } from "../lib/api";
import type { Doc, Chat, Ref, Answer, Message } from "../types";

const routes = {
  dashboard: ["Overview", LayoutDashboard],
  documents: ["Documents", Files],
  chat: ["Ask a policy", MessagesSquare],
  compare: ["Compare", Columns2],
} as const;
const suggestions = [
  "Who is eligible for coverage?",
  "What benefits are payable on death?",
  "Which exclusions apply?",
];
export default function Workspace({ page }: { page: keyof typeof routes }) {
  const [docs, setDocs] = useState<Doc[]>([]),
    [chats, setChats] = useState<Chat[]>([]),
    [chat, setChat] = useState<Chat>(),
    [selected, select] = useState<string[]>([]),
    [source, view] = useState<Ref>(),
    [error, fail] = useState(""),
    [busy, status] = useState("Loading workspace"),
    [question, edit] = useState(""),
    [result, show] = useState<Record<string, Answer[]>>(),
    [mode, setMode] = useState("");
  const bottom = useRef<HTMLDivElement>(null);
  async function run(label: string, fn: () => Promise<void>) {
    status(label);
    fail("");
    try {
      await fn();
    } catch (e) {
      fail(e instanceof Error ? e.message : "Please retry.");
    } finally {
      status("");
    }
  }
  async function refresh() {
    const [files, history] = await Promise.all([
      api<Doc[]>("/documents"),
      api<Chat[]>("/conversations"),
    ]);
    setDocs(files);
    setChats(history);
    return files;
  }
  useEffect(() => {
    run("Loading workspace", async () => {
      const files = await refresh(),
        params = new URLSearchParams(location.search);
      const id = params.get("conversation"),
        doc = params.get("document");
      setMode((await api<{ mode: string }>("/health")).mode);
      if (id && page === "chat") {
        const c = await api<Chat>("/conversations/" + id);
        setChat(c);
        select(c.documents);
      } else
        select(
          doc && files.some((f) => f.id === doc)
            ? [doc]
            : files.slice(0, page === "compare" ? 2 : 1).map((f) => f.id),
        );
    });
  }, [page]);
  useEffect(() => {
    if (chat) bottom.current?.scrollIntoView({ behavior: "smooth" });
  }, [chat?.messages.length]);
  function upload(files: File[]) {
    if (!files.length) return;
    run("Extracting text and indexing pages", async () => {
      try {
        for (const file of files) {
          if (file.size > 10485760) throw Error("PDF exceeds 10 MB.");
          const form = new FormData();
          form.append("file", file);
          await api("/documents/upload", form);
        }
      } finally {
        await refresh();
      }
    });
  }
  function ask(q: string) {
    if (q.trim().length < 2 || busy || !selected.length) return;
    run("Checking policy passages", async () => {
      const res = await api<Message>("/query", {
        documents: selected,
        question: q,
        conversation_id: chat?.id,
      });
      setChat({
        id: res.conversation_id,
        documents: selected,
        title: q,
        messages: [...(chat?.messages ?? []), res],
      });
      history.replaceState(
        null,
        "",
        "/chat?conversation=" + res.conversation_id,
      );
      edit("");
      await refresh();
    });
  }
  function feedback(id: string, helpful: boolean) {
    run("Saving feedback", async () => {
      await api("/feedback", { message_id: id, helpful });
      setChat(
        (c) =>
          c && {
            ...c,
            messages: c.messages.map((m) =>
              m.id === id ? { ...m, helpful: +helpful } : m,
            ),
          },
      );
    });
  }
  const uploadLink = (
    <Button asChild>
      <Link href="/documents">
        <Plus size={17} />
        Add policy
      </Link>
    </Button>
  );
  const documents = (
    <section className="card">
      <h2>{page === "dashboard" ? "Recent documents" : "Policy library"}</h2>
      {docs.slice(0, page === "dashboard" ? 4 : undefined).map((d) => (
        <div key={d.id} className="row">
          <FileText className="shrink-0 text-indigo-500" />
          <button
            className="min-w-0 flex-1 text-left"
            onClick={() =>
              view({ document_id: d.id, name: d.name, page: 1, quote: "" })
            }
          >
            <span className="block truncate font-medium">{d.name}</span>
            <small>
              {d.pages} pages · {d.created.slice(0, 10)} · Ready
            </small>
          </button>
          <Link className="chip" href={"/chat?document=" + d.id}>
            Ask <ArrowUpRight size={15} />
          </Link>
          {page === "documents" && (
            <Button
              variant="ghost"
              aria-label={"Delete " + d.name}
              disabled={!!busy}
              onClick={() => {
                if (
                  confirm(
                    "Delete " + d.name + " and all associated conversations?",
                  )
                )
                  run("Deleting policy", async () => {
                    await api("/documents/" + d.id, undefined, "DELETE");
                    await refresh();
                  });
              }}
            >
              <Trash2 size={17} />
            </Button>
          )}
        </div>
      ))}
      {!docs.length && !busy && (
        <p className="muted">
          No documents yet. Add a text-based PDF to get started.
        </p>
      )}
    </section>
  );
  const recent = (
    <section className="card">
      <h2>Conversations</h2>
      {chats.slice(0, page === "dashboard" ? 4 : undefined).map((c) => (
        <a
          key={c.id}
          href={"/chat?conversation=" + c.id}
          className="row hover:text-indigo-600"
        >
          <MessagesSquare size={18} className="shrink-0" />
          <span className="truncate">{c.title}</span>
        </a>
      ))}
      {!chats.length && (
        <p className="muted">Your questions will appear here.</p>
      )}
    </section>
  );
  return (
    <div className="min-h-screen bg-slate-50">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-4 px-5 py-5">
          <Brand />
          <nav className="flex w-full gap-1 overflow-auto sm:w-auto">
            {Object.entries(routes).map(([id, [label, I]]) => (
              <Link
                key={id}
                href={"/" + id}
                aria-current={id === page ? "page" : undefined}
              >
                <I size={17} />
                {label}
              </Link>
            ))}
          </nav>
        </div>
      </header>
      <main className="mx-auto max-w-6xl px-5 py-9">
        <div className="mb-7 flex items-center justify-between gap-3">
          <div>
            <div className="eyebrow">Group life · Workspace</div>
            <h1 className="mt-2 text-3xl font-semibold tracking-tight">
              {routes[page][0]}
            </h1>
          </div>
          {page === "dashboard" ? (
            uploadLink
          ) : page === "chat" ? (
            <Button asChild variant="outline">
              <a href="/chat">
                <Plus size={16} />
                New chat
              </a>
            </Button>
          ) : null}
        </div>
        {error && (
          <p
            role="alert"
            className="mb-4 rounded-xl bg-red-50 p-4 text-red-800"
          >
            {error}
          </p>
        )}
        {busy && (
          <p
            role="status"
            className="mb-4 flex items-center gap-2 text-indigo-700"
          >
            <LoaderCircle size={18} className="animate-spin" />
            {busy}…
          </p>
        )}
        {page === "dashboard" && (
          <>
            <div className="mb-5 grid grid-cols-3 gap-3">
              {[
                ["Policies", docs.length],
                ["Pages", docs.reduce((n, d) => n + d.pages, 0)],
                ["Chats", chats.length],
              ].map(([label, n]) => (
                <div className="card" key={label}>
                  <small>{label}</small>
                  <p className="mt-2 text-3xl font-semibold text-indigo-600">
                    {busy ? "–" : n}
                  </p>
                </div>
              ))}
            </div>
            <div className="grid gap-5 md:grid-cols-[3fr_2fr]">
              {documents}
              {recent}
            </div>
          </>
        )}
        {page === "documents" && (
          <>
            <label
              className="mb-6 flex cursor-pointer flex-col items-center gap-3 rounded-2xl border border-dashed border-indigo-300 bg-indigo-50/60 px-4 py-10 text-center focus-within:ring-2"
              onDragOver={(e) => e.preventDefault()}
              onDrop={(e) => {
                e.preventDefault();
                if (!busy) upload(Array.from(e.dataTransfer.files));
              }}
            >
              <Upload className="text-indigo-600" />
              <strong>Choose PDFs or drop them here</strong>
              <span className="muted">
                Selectable text · Up to 10 MB and 100 pages each
              </span>
              <input
                className="sr-only"
                disabled={!!busy}
                type="file"
                accept="application/pdf"
                multiple
                onChange={(e) => {
                  upload(Array.from(e.target.files ?? []));
                  e.target.value = "";
                }}
              />
            </label>
            {documents}
          </>
        )}
        {page === "chat" &&
          (docs.length ? (
            <div className="grid items-start gap-5 md:grid-cols-[minmax(0,1fr)_280px]">
              <section className="card">
                <h2>Selected policies · {selected.length}/4</h2>
                <div className="mb-6 flex flex-wrap gap-2">
                  {docs.map((d) => (
                    <button
                      className="chip"
                      key={d.id}
                      aria-pressed={selected.includes(d.id)}
                      disabled={!!busy}
                      onClick={() => {
                        if (!selected.includes(d.id) && selected.length >= 4)
                          return;
                        select(
                          selected.includes(d.id)
                            ? selected.filter((x) => x !== d.id)
                            : [...selected, d.id],
                        );
                        setChat(undefined);
                        history.replaceState(null, "", "/chat");
                      }}
                    >
                      {d.name}
                    </button>
                  ))}
                </div>
                {!chat?.messages.length && (
                  <div className="my-12">
                    <h2>What would you like to check?</h2>
                    {suggestions.map((q) => (
                      <Button
                        className="mb-2 flex h-auto text-left"
                        key={q}
                        variant="outline"
                        disabled={!!busy || !selected.length}
                        onClick={() => ask(q)}
                      >
                        {q}
                        <ArrowUpRight size={16} />
                      </Button>
                    ))}
                  </div>
                )}
                {chat?.messages.map((m) => (
                  <article className="mb-8" key={m.id}>
                    <p className="mb-5 ml-auto w-fit rounded-2xl bg-indigo-50 p-4 font-medium">
                      {m.question}
                    </p>
                    <Evidence result={m} open={view} />
                    <div className="mt-2 flex">
                      {[ThumbsUp, ThumbsDown].map((I, i) => (
                        <Button
                          key={i}
                          variant="ghost"
                          aria-label={i ? "Not helpful" : "Helpful"}
                          aria-pressed={m.helpful === 1 - i}
                          disabled={!!busy}
                          onClick={() => feedback(m.id, !i)}
                        >
                          <I size={16} />
                        </Button>
                      ))}
                    </div>
                  </article>
                ))}
                <div ref={bottom} />
                <form
                  className="flex items-center gap-2 rounded-xl border border-slate-200 p-2 focus-within:border-indigo-400"
                  onSubmit={(e) => {
                    e.preventDefault();
                    ask(question);
                  }}
                >
                  <input
                    aria-label="Question"
                    className="min-w-0 flex-1 px-2 outline-none"
                    maxLength={500}
                    placeholder={
                      chat ? "Ask a follow-up…" : "Ask about your policy…"
                    }
                    value={question}
                    onChange={(e) => edit(e.target.value)}
                  />
                  <Button
                    aria-label="Send question"
                    disabled={
                      !!busy || !selected.length || question.trim().length < 2
                    }
                  >
                    <Send size={17} />
                  </Button>
                </form>
              </section>
              {recent}
            </div>
          ) : (
            !busy && uploadLink
          ))}
        {page === "compare" &&
          (docs.length >= 2 ? (
            <>
              <div className="card mb-5 grid gap-4 sm:grid-cols-[1fr_1fr_auto]">
                {[0, 1].map((i) => (
                  <select
                    key={i}
                    aria-label={"Policy " + (i + 1)}
                    className="min-w-0 rounded-xl border border-slate-200 p-3"
                    value={selected[i] ?? ""}
                    disabled={!!busy}
                    onChange={(e) => {
                      show(undefined);
                      select(
                        selected.map((v, j) => (j === i ? e.target.value : v)),
                      );
                    }}
                  >
                    {docs.map((d) => (
                      <option value={d.id} key={d.id}>
                        {d.name}
                      </option>
                    ))}
                  </select>
                ))}
                <Button
                  disabled={!!busy || selected[0] === selected[1]}
                  onClick={() =>
                    run("Comparing four policy terms", async () =>
                      show(await api("/compare", { documents: selected })),
                    )
                  }
                >
                  Compare policies
                </Button>
              </div>
              {result &&
                Object.entries(result).map(([topic, answers]) => (
                  <section key={topic} className="card mb-4">
                    <h2>{topic}</h2>
                    <div className="grid gap-6 md:grid-cols-2">
                      {answers.map((a, i) => (
                        <div key={i}>
                          <p className="mb-3 font-medium">
                            {docs.find((d) => d.id === selected[i])?.name}
                          </p>
                          <Evidence result={a} open={view} />
                        </div>
                      ))}
                    </div>
                  </section>
                ))}
            </>
          ) : (
            !busy && (
              <div className="card">
                <h2>Add two policies to compare them</h2>
                {uploadLink}
              </div>
            )
          ))}
        <footer className="mt-9 flex items-start gap-2 text-xs leading-5 text-slate-500">
          <ShieldCheck size={16} className="shrink-0" />
          This browser holds your access key. Clearing site data loses access.{" "}
          {mode === "generated"
            ? "Questions and matching excerpts are sent to OpenAI."
            : "Extractive mode shows matching passages."}{" "}
          Verify terms in the original PDF.
        </footer>
        {source && <Viewer source={source} close={() => view(undefined)} />}
      </main>
    </div>
  );
}
