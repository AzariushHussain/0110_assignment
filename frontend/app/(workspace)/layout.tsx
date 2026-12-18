"use client";
import { Suspense, type ReactNode } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { ArrowRight, LogOut } from "lucide-react";
import Logo from "@/components/logo";
import { useSession } from "@/components/session";

export default function WorkspaceLayout({ children }: { children: ReactNode }) {
  const { user, notice, ready, exit } = useSession();
  const pathname = usePathname();
  if (!ready)
    return (
      <main className="page-width py-7 md:pt-[52px] md:pb-20" role="status">
        Loading…
      </main>
    );
  return (
    <>
      <header className="border-b border-line bg-white">
        <div className="page-width flex min-h-[70px] flex-wrap items-center justify-between pt-3.5 md:h-[84px] md:flex-nowrap md:justify-start md:gap-[30px] md:pt-0 lg:gap-[68px]">
          <Logo />
          <nav className="order-3 mt-2 mr-auto flex h-[50px] w-full items-center gap-[26px] md:order-none md:mt-0 md:h-full md:w-auto">
            {user && (
              <Link
                href="/inquiries"
                className="inline-flex h-full items-center border-b-3 border-transparent pt-[3px] font-semibold text-muted hover:text-brand aria-[current=true]:border-brand aria-[current=true]:text-brand"
                aria-current={pathname.startsWith("/inquiries")}
              >
                Inquiries
              </Link>
            )}
            {user?.role !== "studio" && (
              <Link
                href="/studios"
                className="inline-flex h-full items-center border-b-3 border-transparent pt-[3px] font-semibold text-muted hover:text-brand aria-[current=true]:border-brand aria-[current=true]:text-brand"
                aria-current={pathname === "/studios"}
              >
                Studios
              </Link>
            )}
          </nav>
          {user ? (
            <div className="flex items-center gap-3.5 text-right font-semibold">
              <span className="max-md:max-w-[130px] max-md:wrap-anywhere">
                {user.name}
                <small className="capitalize">{user.role}</small>
              </span>
              <button
                className="rounded-full bg-[#f1f4ef] p-2.5"
                onClick={exit}
                aria-label="Sign out"
                title="Sign out"
              >
                <LogOut />
              </button>
            </div>
          ) : (
            <Link className="btn-primary" href="/login">
              Sign in <ArrowRight />
            </Link>
          )}
        </div>
      </header>
      <main className="page-width py-7 md:pt-[52px] md:pb-20">
        {notice && (
          <p className="my-3 text-sm text-[#9e3729]" role="alert">
            {notice}
          </p>
        )}
        <Suspense fallback={<p role="status">Loading…</p>}>{children}</Suspense>
      </main>
    </>
  );
}
