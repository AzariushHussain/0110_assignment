import { useEffect, useRef, type ReactNode } from "react";
import { X } from "lucide-react";
export default function Modal({
  close,
  children,
}: {
  close: () => void;
  children: ReactNode;
}) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const dialog = ref.current!;
    dialog.showModal();
    return () => dialog.close();
  }, []);
  return (
    <dialog
      className="m-auto w-[min(540px,94vw)] rounded-[18px] bg-white px-5 py-7 text-ink backdrop:bg-[#0f2d2666] backdrop:backdrop-blur-[3px] md:p-9 [&_p]:mt-3 [&_p]:mb-[18px] [&_select]:w-full [&_label>*]:mt-1.5"
      ref={ref}
      onCancel={close}
      aria-labelledby="modal-title"
    >
      <button
        type="button"
        className="absolute top-4 right-4 rounded-full bg-[#f1f4ef] p-2.5"
        onClick={close}
        aria-label="Close"
      >
        <X />
      </button>
      {children}
    </dialog>
  );
}
