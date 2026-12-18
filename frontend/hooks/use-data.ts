import { useEffect, useState } from "react";
import { api, errorText } from "@/lib/api";
export function useData<T>(path: string) {
  const [result, setResult] = useState<{
    path: string;
    data?: T;
    error?: string;
  }>();
  const [revision, setRevision] = useState(0);
  useEffect(() => {
    let live = true;
    api<T>(path)
      .then((data) => {
        if (live) setResult({ path, data });
      })
      .catch((err) => {
        if (live) setResult({ path, error: errorText(err) });
      });
    return () => {
      live = false;
    };
  }, [path, revision]);
  return {
    ...(result?.path === path ? result : {}),
    reload: () => setRevision((v) => v + 1),
  };
}
