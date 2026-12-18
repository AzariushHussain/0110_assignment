export default function Feedback({
  error,
  retry,
}: {
  error?: string;
  retry: () => void;
}) {
  return error ? (
    <div role="alert" className="panel px-[18px] py-14 text-center">
      <p>{error}</p>
      <button className="btn-secondary mt-5" onClick={retry}>
        Retry
      </button>
    </div>
  ) : (
    <div className="panel px-[18px] py-14 text-center" role="status">
      Loading…
    </div>
  );
}
