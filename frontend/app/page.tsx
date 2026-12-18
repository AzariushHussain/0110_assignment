"use client";
import { redirect } from "next/navigation";
import { useSession } from "@/components/session";
export default function Home() {
  const { ready, user } = useSession();
  if (!ready) return null;
  redirect(user ? "/inquiries" : "/login");
}
