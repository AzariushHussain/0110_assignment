import { useState, type FormEvent } from "react";
import { Send } from "lucide-react";
import Modal from "@/components/modal";
import {
  api,
  errorText,
  money,
  title,
  types,
  type Kind,
  type Studio,
  type Inquiry,
} from "@/lib/api";
export function NewInquiry({
  studio,
  close,
  created,
}: {
  studio: Studio;
  close: () => void;
  created: (id: number) => void;
}) {
  const [kind, setKind] = useState<Kind>(studio.project_types[0] ?? types[0]);
  const [budget, setBudget] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  async function send(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const body = Object.fromEntries(new FormData(e.currentTarget));
    setBusy(true);
    try {
      const result = await api<Inquiry>("/inquiries", "POST", {
        ...body,
        studio_id: studio.id,
      });
      created(result.id);
    } catch (err) {
      setError(errorText(err));
      setBusy(false);
    }
  }
  return (
    <Modal close={close}>
      <h2 id="modal-title">New inquiry</h2>
      <p className="text-sm text-muted">
        To {studio.name} · Minimum {money(studio.minimum_budget)}
      </p>
      <form onSubmit={send}>
        <div className="grid gap-x-4 xs:grid-cols-2 [&_label]:mb-0 [&_label]:min-w-0">
          <label>
            Project type
            <select
              name="project_type"
              value={kind}
              onChange={(e) => setKind(e.target.value as Kind)}
            >
              {types.map((t) => (
                <option key={t} value={t}>
                  {title(t)}
                </option>
              ))}
            </select>
          </label>
          <label>
            City
            <input
              name="city"
              maxLength={150}
              required
              placeholder="e.g. Pune"
            />
          </label>
          <label>
            Budget (₹)
            <input
              name="budget"
              type="number"
              value={budget}
              min=".01"
              step=".01"
              onChange={(e) => setBudget(e.target.value)}
              required
              placeholder="800000"
            />
          </label>
          <label>
            Timeline
            <input
              name="timeline"
              maxLength={200}
              required
              placeholder="e.g. 4 months"
            />
          </label>
        </div>
        <label>
          Project brief
          <textarea
            rows={4}
            required
            name="description"
            placeholder="Describe the space and what you need…"
          />
        </label>
        {(!studio.project_types.includes(kind) ||
          (budget && Number(budget) < Number(studio.minimum_budget))) && (
          <p className="my-3 rounded-md bg-[#fff2dd] px-3 py-2 text-sm text-[#83541b]">
            This falls outside the studio’s criteria. You can still send your
            inquiry.
          </p>
        )}
        <p className="text-sm text-muted">
          Your email and phone stay private until you share them.
        </p>
        {error && (
          <p className="my-3 text-sm text-[#9e3729]" role="alert">
            {error}
          </p>
        )}
        <button disabled={busy} className="btn-primary w-full">
          {busy ? "Sending…" : "Send inquiry"}
          <Send />
        </button>
      </form>
    </Modal>
  );
}
