"use client";
import { useState } from "react";
import Link from "next/link";
import { redirect, useSearchParams, useRouter } from "next/navigation";
import { RefreshCw, Search, Building2, ArrowUpRight } from "lucide-react";
import { useSession } from "@/components/session";
import Feedback from "@/components/feedback";
import { useData } from "@/hooks/use-data";
import { money, title, types, type Studio } from "@/lib/api";
import { NewInquiry } from "./new-inquiry";

const palettes = [
  "bg-[#d6e3d8] text-[#426854]",
  "bg-[#f1dfc9] text-[#905f40]",
  "bg-[#d7e3e5] text-[#385866]",
];
export default function StudiosPage() {
  const { user: profile } = useSession();
  const router = useRouter();
  const params = useSearchParams();
  const { data, error, reload } = useData<Studio[]>("/studios");
  const [query, setQuery] = useState("");
  const [kind, setKind] = useState("");
  if (profile?.role === "studio") redirect("/inquiries");
  const selected = data?.find((s) => s.id === Number(params.get("inquire")));
  const shown = data?.filter(
    (s) =>
      s.name.toLowerCase().includes(query.trim().toLowerCase()) &&
      (!kind || s.project_types.some((t) => kind === t)),
  );
  return (
    <>
      <div className="flex flex-wrap items-center justify-between gap-3.5">
        <h1>Studio directory</h1>
        <button className="btn-secondary" onClick={reload}>
          <RefreshCw />
          Refresh
        </button>
      </div>
      <div className="my-5 flex flex-wrap items-center gap-2 md:my-[26px] md:gap-3.5">
        <div className="icon-field md:max-w-[380px] [&_input]:h-[46px]">
          <Search />
          <input
            aria-label="Search studios"
            type="search"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search by studio name"
          />
        </div>
        <select
          aria-label="Filter by project type"
          value={kind}
          onChange={(e) => setKind(e.target.value)}
        >
          <option value="">All project types</option>
          {types.map((t) => (
            <option key={t} value={t}>
              {title(t)}
            </option>
          ))}
        </select>
      </div>
      {!shown ? (
        <Feedback error={error} retry={reload} />
      ) : !shown.length ? (
        <div className="panel px-[18px] py-14 text-center">
          {data?.length
            ? "No matching studios. Try another name or project type."
            : "No studios are available yet."}
        </div>
      ) : (
        <div className="grid grid-cols-[repeat(auto-fill,minmax(min(320px,100%),1fr))] gap-5">
          {shown.map((s, i) => (
            <article
              className="panel flex flex-col items-start gap-5 p-[26px]"
              key={s.id}
            >
              <div
                className={
                  "-mx-[26px] -mt-[26px] mb-1.5 grid h-[116px] self-stretch place-items-center bg-[repeating-linear-gradient(120deg,#29483a0c_0_1px,transparent_1px_10px)] " +
                  palettes[i % palettes.length]
                }
              >
                <Building2 className="size-[54px]" strokeWidth={1} />
              </div>
              <h2 className="wrap-anywhere">{s.name}</h2>
              <div className="flex flex-wrap gap-2">
                {s.project_types.map((t) => (
                  <span
                    className="rounded-md bg-[#f1f4f0] px-2.5 py-[5px] text-[13px]"
                    key={t}
                  >
                    {title(t)}
                  </span>
                ))}
              </div>
              <p className="text-muted">
                Minimum budget <strong>{money(s.minimum_budget)}</strong>
              </p>

              <Link
                className="btn-secondary mt-auto w-full"
                href={
                  profile ? "/studios?inquire=" + s.id : "/login?studio=" + s.id
                }
                scroll={false}
              >
                {profile ? "Send inquiry" : "Sign in to inquire"}
                <ArrowUpRight />
              </Link>
            </article>
          ))}
        </div>
      )}
      {selected && profile && (
        <NewInquiry
          studio={selected}
          close={() => router.replace("/studios", { scroll: false })}
          created={(id) => router.replace("/inquiries/" + id)}
        />
      )}{" "}
    </>
  );
}
