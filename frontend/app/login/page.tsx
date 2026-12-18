"use client";
import { useEffect, useState, type FormEvent } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import {
  ArrowRight,
  ArrowUpRight,
  Building2,
  Eye,
  EyeOff,
  LockKeyhole,
  Mail,
  UserRound,
} from "lucide-react";
import Logo from "@/components/logo";
import { useSession } from "@/components/session";
import { errorText, type Role } from "@/lib/api";
import House from "./house";

export default function LoginPage() {
  const { user, ready, enter, notice } = useSession();
  const router = useRouter();
  useEffect(() => {
    if (!user) return;
    const params = new URLSearchParams(window.location.search);
    const next = params.get("next") ?? "";
    const studio = params.get("studio");
    if (user.role === "client" && studio && /^\d+$/.test(studio)) {
      router.replace("/studios?inquire=" + studio);
    } else {
      router.replace(
        /^\/inquiries(?:\/\d+)?$/.test(next) ? next : "/inquiries",
      );
    }
  }, [user, router]);
  const [role, setRole] = useState<Role>("client");
  const [show, setShow] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  async function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    if (!ready || busy || user) return;
    const values = new FormData(e.currentTarget);
    setBusy(true);
    setError("");
    try {
      await enter(
        role,
        String(values.get("email")).trim(),
        String(values.get("password")),
      );
    } catch (err) {
      setError(errorText(err));
    } finally {
      setBusy(false);
    }
  }
  return (
    <main className="min-h-svh bg-[#fdfcf9] md:grid md:grid-cols-[42%_58%] lg:grid-cols-2">
      <aside className="relative isolate bg-[#bacfc8] md:overflow-hidden">
        <House />
        <div className="absolute top-[18px] left-[6%] md:top-[clamp(30px,5.8vh,70px)] md:left-[8%] [&>span]:text-[27px] md:[&>span]:text-4xl">
          <Logo />
        </div>
      </aside>
      <section className="grid place-items-center px-[6%] pt-9 pb-[34px] md:px-[9%] md:py-16">
        <form onSubmit={submit} className="w-full max-w-[410px]">
          <h1 className="text-[42px] font-[475] tracking-[-0.045em] md:text-[clamp(46px,4vw,60px)]">
            Welcome back
          </h1>
          <p className="mt-[5px] text-muted xs:text-base">
            Sign in to manage your project inquiries.
          </p>
          <div
            className="my-[22px] grid grid-cols-2 rounded-[11px] bg-[#eeefe9] p-[5px] md:mt-8 md:mb-7"
            role="group"
            aria-label="Account type"
          >
            <button
              type="button"
              className="h-11 rounded-lg text-[#68716a] aria-pressed:bg-white aria-pressed:text-brand aria-pressed:shadow-sm"
              aria-pressed={role === "client"}
              onClick={() => setRole("client")}
            >
              <UserRound />
              Client
            </button>
            <button
              type="button"
              className="h-11 rounded-lg text-[#68716a] aria-pressed:bg-white aria-pressed:text-brand aria-pressed:shadow-sm"
              aria-pressed={role === "studio"}
              onClick={() => setRole("studio")}
            >
              <Building2 />
              Studio
            </button>
          </div>
          <label htmlFor="email">Email address</label>
          <div className="icon-field">
            <Mail />
            <input
              id="email"
              name="email"
              type="email"
              autoComplete="email"
              placeholder="you@example.com"
              required
            />
          </div>
          <label htmlFor="password">Password</label>
          <div className="icon-field">
            <LockKeyhole />
            <input
              id="password"
              name="password"
              type={show ? "text" : "password"}
              autoComplete="current-password"
              placeholder="Enter your password"
              required
            />
            <button
              type="button"
              className="h-[42px]"
              aria-label={show ? "Hide password" : "Show password"}
              onClick={() => setShow(!show)}
            >
              {show ? <EyeOff /> : <Eye />}
            </button>
          </div>
          {(error || notice) && (
            <p className="my-3 text-sm text-[#9e3729]" role="alert">
              {error || notice}
            </p>
          )}
          <button
            className="btn-primary mt-7 min-h-[54px] w-full gap-3 text-base"
            disabled={!ready || busy || !!user}
          >
            {busy ? "Signing in…" : "Sign in"}
            <ArrowRight />
          </button>
          <div className="mt-6 border-t border-[#e0e4dd] pt-5 text-center text-[13px] text-muted xs:text-sm md:mt-8 md:pt-[26px]">
            Looking for a studio?{" "}
            <Link
              href="/studios"
              className="ml-1 inline-flex items-center gap-1 align-bottom font-bold text-brand hover:underline [&_svg]:size-[17px]"
            >
              Browse studios <ArrowUpRight />
            </Link>
          </div>
        </form>
      </section>
    </main>
  );
}

