export default function Logo() {
  return (
    <span className="inline-flex items-center gap-1.5 text-[25px] font-[650] leading-none tracking-[-1.6px] text-[#133e34] md:gap-2.5 md:text-[31px] max-md:[&_svg]:h-[30px] max-md:[&_svg]:w-7">
      <svg
        width="37"
        height="38"
        viewBox="0 0 36 36"
        fill="currentColor"
        aria-hidden
      >
        <path d="M1 35V12L31 1v6L7 16v19zM10 35V18L31 10v6l-15 6v13zM19 35V24l12-5v6l-6 3v7z" />
      </svg>
      Formline
    </span>
  );
}
