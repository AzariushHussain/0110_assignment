import { notFound } from "next/navigation";
import { Inbox } from "../inbox";
export default async function InquiryPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  if (!/^[1-9]\d*$/.test(id) || Number(id) > 2147483647) notFound();
  return <Inbox active={Number(id)} />;
}
