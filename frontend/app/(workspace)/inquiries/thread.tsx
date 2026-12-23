import { useState, useEffect, useRef } from "react";
import { ArrowUpRight, MapPin, ShieldCheck, Send, Clock3 } from "lucide-react";
import {
  api,
  errorText,
  title,
  money,
  statuses,
  type Profile,
  type Detail,
  type Studio,
} from "@/lib/api";
import { date, time } from "@/lib/date";
import { useData } from "@/hooks/use-data";
import Modal from "@/components/modal";
import Feedback from "@/components/feedback";
import { Badge } from "./badge";

export function Thread({
  id,
  profile,
  studios,
  changed,
  version,
}: {
  id: number;
  profile: Profile;
  studios?: Studio[];
  changed: () => void;
  version: number;
}) {
  const base = "/inquiries/" + id;
  const { data: d, error, reload } = useData<Detail>(base + "?v=" + version);
  const [draft, setDraft] = useState("");
  const [confirm, setConfirm] = useState(false);
  const [busy, setBusy] = useState(false);
  const [failure, setFailure] = useState("");
  const studio = profile.role === "studio";
  const box = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (box.current) box.current.scrollTop = box.current.scrollHeight;
  }, [d?.messages.length]);
  async function update(path: string, method: "POST" | "PATCH" | "DELETE", body?: object) {
    setFailure("");
    setBusy(true);
    try {
      await api(base + "/" + path, method, body);
      if (path === "messages") setDraft("");
      changed();
    } catch (err) {
      setFailure(errorText(err));
    } finally {
      setConfirm(false);
      setBusy(false);
    }
  }
  const studioName = studios?.find((s) => s.id === d?.studio_id)?.name;
  if (!d) return <Feedback error={error} retry={reload} />;
  return (
    <>
      <div className="flex flex-wrap items-center justify-between gap-3.5">
        <div>
          <small>
            {studio
              ? "Inquiry #" + id
              : (studioName ?? "Studio #" + d.studio_id)}
          </small>
          <h2 className="mt-2">{title(d.project_type)} project</h2>
        </div>
        {studio ? (
          <select
            className="p-[9px] text-sm"
            aria-label="Inquiry status"
            disabled={busy}
            value={d.status}
            onChange={(e) => update("status", "PATCH", { status: e.target.value })}
          >
            {Object.entries(statuses).map(([k, v]) => (
              <option key={k} value={k}>
                {v}
              </option>
            ))}
          </select>
        ) : (
          <Badge value={d.status} />
        )}
      </div>
      <div className="mt-3.5 mb-6 flex flex-wrap items-center gap-x-6 gap-y-3 text-sm [&_span]:flex [&_span]:items-center [&_span]:gap-2 [&_svg]:w-4">
        <span>
          <MapPin />
          {d.city}
        </span>
        <span>{money(d.budget)}</span>
        <span>
          <Clock3 />
          {d.timeline}
        </span>
      </div>
      {d.outside_criteria && (
        <p className="my-3 rounded-md bg-[#fff2dd] px-3 py-2 text-sm text-[#83541b]">
          Outside studio criteria
        </p>
      )}
      <p className="wrap-anywhere whitespace-pre-wrap">{d.description}</p>
      <div className="mt-[22px] mb-[26px] flex flex-wrap items-center gap-2.5 rounded-lg bg-[#f4f6f1] p-3.5 text-sm text-[#355744] [&_svg]:w-4 [&_a]:underline">
        <ShieldCheck />
        {studio ? (
          d.contact ? (
            <>
              <a href={"mailto:" + d.contact.email}>{d.contact.email}</a>
              <a href={"tel:" + d.contact.phone}>{d.contact.phone}</a>
            </>
          ) : (
            "Client contact details are private"
          )
        ) : d.contact_shared_at ? (
          <>
            Contact details shared
            <button
              className="ml-auto underline"
              disabled={busy}
              onClick={() => update("share-contact", "DELETE")}
            >
              Stop sharing contact details
            </button>
          </>
        ) : (
          <button disabled={busy} onClick={() => setConfirm(true)}>
            Share my contact details <ArrowUpRight />
          </button>
        )}
      </div>
      <h3>Conversation</h3>
      <div
        className="mb-5 flex max-h-[340px] flex-col gap-4 overflow-auto"
        ref={box}
      >
        {!d.messages.length && <p className="text-muted">No messages yet.</p>}
        {d.messages.map((m) => (
          <div
            key={m.id}
            className={
              m.sender === profile.role
                ? "max-w-[85%] self-end [&_small]:text-right"
                : "max-w-[85%] self-start"
            }
          >
            <p
              className={
                "rounded-xl px-4 py-3 wrap-anywhere whitespace-pre-wrap " +
                (m.sender === profile.role
                  ? "rounded-br-sm bg-sage"
                  : "rounded-bl-sm bg-[#f1f3f1]")
              }
            >
              {m.body}
            </p>
            <small className="mt-[5px]">
              {m.sender === profile.role ? "You" : title(m.sender)} ·{" "}
              {date(m.created_at)}, {time(m.created_at)}
            </small>
          </div>
        ))}
      </div>
      {failure && (
        <p className="my-3 text-sm text-[#9e3729]" role="alert">
          {failure}
        </p>
      )}
      <form
        className="flex items-center gap-2.5"
        onSubmit={(e) => {
          e.preventDefault();
          if (draft.trim() && !busy) update("messages", "POST", { body: draft.trim() });
        }}
      >
        <input
          disabled={busy}
          aria-label="Message"
          placeholder="Write a message…"
          value={draft}
          onChange={(e) => setDraft(e.target.value)}
        />
        <button
          className="btn-primary min-w-[50px] p-0"
          aria-label="Send message"
          disabled={!draft.trim() || busy}
        >
          <Send />
        </button>
      </form>
      {confirm && (
        <Modal close={() => setConfirm(false)}>
          <h2 id="modal-title">Share contact details?</h2>
          <p>
            {studioName ?? "This studio"} will see your email ({profile.email})
            and phone number on this inquiry. You can stop sharing at any time,
            but the studio may keep details it has already saved.
          </p>
          <button
            className="btn-primary w-full"
            disabled={busy}
            onClick={() => update("share-contact", "POST")}
          >
            Share details
          </button>
        </Modal>
      )}
    </>
  );
}
