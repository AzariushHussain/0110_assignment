"use client";
import { useState } from "react";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { ArrowLeft, ArrowRight, Clock3, Plus, RefreshCw } from "lucide-react";
import { title, money, statuses, type Inquiry, type Studio } from "@/lib/api";
import { date } from "@/lib/date";
import { useSession } from "@/components/session";
import { useData } from "@/hooks/use-data";
import Feedback from "@/components/feedback";
import { Thread } from "./thread";
import { Badge } from "./badge";

const duration = (s: number | null) =>
  s === null
    ? "No replies yet"
    : s < 60
      ? "Under a minute"
      : s < 3600
        ? Math.round(s / 60) + " min"
        : (s / 3600).toFixed(1) + " hr";

export function Inbox({ active }: { active?: number }) {
  const { user: profile } = useSession();
  const params = useSearchParams();
  const router = useRouter();
  const status =
    Object.keys(statuses).find((s) => s === params.get("status")) ?? "";
  const page = Number(params.get("page"));
  const offset =
    Number.isSafeInteger(page) && page > 1 && page < 1e6 ? (page - 1) * 12 : 0;
  function url(id?: number, filter = status, start = offset) {
    const query = new URLSearchParams();
    if (filter) query.set("status", filter);
    if (start) query.set("page", String(1 + start / 12));
    return (
      "/inquiries" + (id ? "/" + id : "") + (query.size ? "?" + query : "")
    );
  }
  const [version, setVersion] = useState(0);
  const { data, error, reload } = useData<Inquiry[]>(
    "/inquiries?limit=13&offset=" +
      offset +
      (status ? "&status=" + status : ""),
  );
  const studios = useData<Studio[]>("/studios");
  const rows = data?.slice(0, 12);
  if (!profile) return null;
  const studio = profile.role === "studio";
  const current = active ?? rows?.[0]?.id;
  function refresh() {
    reload();
    setVersion((v) => v + 1);
  }

  return (
    <>
      <div className="flex flex-wrap items-center justify-between gap-3.5">
        <h1>{studio ? "Inquiry inbox" : "My inquiries"}</h1>
        {studio ? (
          <Stats version={version} />
        ) : (
          <Link className="btn-primary" href="/studios">
            <Plus />
            New inquiry
          </Link>
        )}
      </div>
      <div className="my-5 flex flex-wrap items-center gap-2 md:my-[26px] md:gap-3.5">
        <select
          aria-label="Filter by status"
          value={status}
          onChange={(e) => router.push(url(undefined, e.target.value, 0))}
        >
          <option value="">All statuses</option>
          {Object.entries(statuses).map(([id, name]) => (
            <option key={id} value={id}>
              {name}
            </option>
          ))}
        </select>
        <button className="btn-secondary" onClick={refresh}>
          <RefreshCw />
          Refresh
        </button>
        {offset > 0 && (
          <Link
            className="font-semibold hover:text-brand"
            href={url(undefined, status, offset - 12)}
          >
            Previous
          </Link>
        )}
        {data && data.length > 12 && (
          <Link
            className="font-semibold hover:text-brand"
            href={url(undefined, status, offset + 12)}
          >
            Next
          </Link>
        )}
      </div>
      {!rows ? (
        <Feedback error={error} retry={reload} />
      ) : !current ? (
        <div className="panel px-[18px] py-14 text-center">
          <h2>No inquiries here</h2>
          {status || offset ? (
            <Link className="btn-secondary mt-5" href="/inquiries">
              View all inquiries
            </Link>
          ) : (
            !studio && (
              <Link className="btn-primary mt-5" href="/studios">
                Browse studios
                <ArrowRight />
              </Link>
            )
          )}
        </div>
      ) : (
        <div className="panel md:grid md:grid-cols-[36%_minmax(0,1fr)] lg:grid-cols-[33%_minmax(0,1fr)]">
          <div
            className={
              "min-w-0 overflow-auto md:max-h-[780px] md:border-r md:border-line " +
              (active ? "max-md:hidden" : "")
            }
          >
            {rows.map((row) => (
              <Link
                key={row.id}
                className="flex w-full flex-col gap-1 border-b border-b-line border-l-4 border-l-transparent px-[22px] py-5 wrap-anywhere hover:bg-[#f8faf8] md:aria-[current=true]:border-l-brand md:aria-[current=true]:bg-[#edf4ef]"
                aria-current={current === row.id}
                href={url(row.id)}
                scroll={false}
              >
                <span className="flex flex-wrap items-center justify-between gap-3.5">
                  <Badge value={row.status} />
                  <small>{date(row.created_at)}</small>
                </span>
                <strong className="mt-2 text-[17px]">
                  {title(row.project_type)} · {row.city}
                </strong>
                <span>
                  {studio
                    ? money(row.budget)
                    : (studios.data?.find((s) => s.id === row.studio_id)
                        ?.name ?? "Studio #" + row.studio_id)}
                </span>
                <span className="truncate text-sm text-muted">
                  {row.description}
                </span>
              </Link>
            ))}
          </div>
          <section
            className={
              "min-w-0 p-[22px] wrap-anywhere lg:p-8 " +
              (active ? "" : "max-md:hidden")
            }
          >
            <Link
              className="mb-[22px] flex items-center gap-2 font-semibold md:hidden"
              href={url()}
            >
              <ArrowLeft />
              Inquiries
            </Link>
            <Thread
              key={current}
              id={current}
              profile={profile}
              studios={studios.data}
              changed={refresh}
              version={version}
            />
          </section>
        </div>
      )}
    </>
  );
}

function Stats({ version }: { version: number }) {
  const { data, error } = useData<{ median_seconds: number | null }>(
    "/inquiries/reply-stats?v=" + version,
  );
  return (
    <div className="flex items-center gap-3.5 text-brand md:border-l md:border-line md:pl-[18px]">
      <Clock3 className="size-[26px]" />
      <span>
        <strong className="text-[19px]">
          {data ? duration(data.median_seconds) : error ? "Unavailable" : "…"}
        </strong>
        <small>Median first reply · 30 days</small>
      </span>
    </div>
  );
}
