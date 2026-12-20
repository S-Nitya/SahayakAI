import { useEffect, useRef, useState } from "react";
import { X, ExternalLink } from "lucide-react";
import { api } from "../../lib/api";
import type { Ref, Answer } from "../../types";
export function Evidence({
  result,
  open,
}: {
  result: Answer;
  open: (r: Ref) => void;
}) {
  return (
    <div className="space-y-3">
      <div className="eyebrow">
        {result.mode === "extractive"
          ? "Source passage"
          : result.mode === "generated"
            ? "Policy answer"
            : "Insufficient evidence"}
      </div>
      <p className="whitespace-pre-wrap leading-7">{result.answer}</p>
      <div className="flex flex-wrap gap-2">
        {result.citations.map((r, i) => (
          <button key={i} className="chip" onClick={() => open(r)}>
            {r.name} · p. {r.page}
            <ExternalLink size={14} />
          </button>
        ))}
      </div>
    </div>
  );
}
export function Viewer({ source, close }: { source: Ref; close: () => void }) {
  const ref = useRef<HTMLDialogElement>(null);
  const [url, set] = useState(""),
    [err, fail] = useState(false);
  useEffect(() => {
    ref.current?.showModal();
    let active = true,
      link = "";
    api<Blob>("/documents/" + source.document_id + "/pdf")
      .then((blob) => {
        if (active) {
          link = URL.createObjectURL(blob);
          set(link + "#page=" + source.page);
        }
      })
      .catch(() => fail(true));
    return () => {
      active = false;
      if (link) URL.revokeObjectURL(link);
    };
  }, [source]);
  return (
    <dialog
      ref={ref}
      onCancel={close}
      className="m-auto w-[min(94vw,900px)] rounded-2xl p-5 backdrop:bg-slate-950/40"
    >
      <div className="flex items-center justify-between gap-4">
        <strong>
          {source.name} · Page {source.page}
        </strong>
        <button onClick={close} aria-label="Close source">
          <X />
        </button>
      </div>
      {source.quote && (
        <blockquote className="my-4 max-h-40 overflow-auto border-l-4 border-indigo-400 bg-indigo-50 p-4 text-sm leading-6">
          {source.quote}
        </blockquote>
      )}
      {url ? (
        <>
          <a href={url} target="_blank" rel="noreferrer" className="chip">
            Open PDF in a new tab
          </a>
          <iframe
            title="Source policy"
            className="mt-3 h-[55vh] w-full"
            src={url}
          />
        </>
      ) : err ? (
        "Cannot open PDF."
      ) : (
        "Opening PDF…"
      )}
    </dialog>
  );
}
