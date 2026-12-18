"use client";
import { redirect, usePathname } from "next/navigation";
import { useSession } from "@/components/session";
export default function InquiriesLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const { user } = useSession();
  const pathname = usePathname();
  if (!user) redirect("/login?next=" + encodeURIComponent(pathname));
  return children;
}
