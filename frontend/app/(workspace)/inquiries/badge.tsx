import { statuses, type Status } from "@/lib/api";
const colors: Record<Status, string> = {
  new: "bg-[#e6effc] text-[#36588a]",
  replied: "bg-[#f1f4f0] text-[#3e6955]",
  proposal_sent: "bg-[#f2ecf9] text-[#65408f]",
  declined: "bg-[#fbebe6] text-[#8e4634]",
};
export function Badge({ value }: { value: Status }) {
  return (
    <span
      className={
        "rounded-md px-2.5 py-[5px] text-[13px] font-semibold " + colors[value]
      }
    >
      {statuses[value]}
    </span>
  );
}
