"use client";
import {
  createContext,
  useContext,
  useState,
  useEffect,
  type ReactNode,
} from "react";
import {
  api,
  login,
  logout,
  onAccountChange,
  restore,
  type Profile,
  type Role,
} from "@/lib/api";

type Session = {
  user: Profile | null;
  ready: boolean;
  notice: string;
  enter: (role: Role, email: string, password: string) => Promise<void>;
  exit: () => Promise<void>;
};
const SessionContext = createContext<Session | null>(null);
export function useSession() {
  const value = useContext(SessionContext);
  if (!value) throw new Error("SessionProvider is missing");
  return value;
}
export function SessionProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<Profile | null>(null);
  const [notice, setNotice] = useState("");
  const [ready, setReady] = useState(false);
  useEffect(() => {
    let live = true;
    const unsubscribe = onAccountChange();
    const reset = () => {
      setUser(null);
      setNotice("Your session ended. Sign in to continue.");
    };
    window.addEventListener("session-ended", reset);
    restore()
      .then(async (ok) => {
        if (ok && live) {
          const profile = await api<Profile>("/auth/me");
          if (live) {
            setUser(profile);
          }
        }
      })
      .catch(() => {
        if (live)
          setNotice(
            "Unable to restore your session. Check the API connection.",
          );
      })
      .finally(() => {
        if (live) setReady(true);
      });
    return () => {
      live = false;
      unsubscribe();
      window.removeEventListener("session-ended", reset);
    };
  }, []);
  async function enter(role: Role, email: string, password: string) {
    await login(role, email, password);
    const profile = await api<Profile>("/auth/me");
    setUser(profile);
    setNotice("");
  }
  async function exit() {
    try {
      await logout();
      // Discard the previous account's route cache and return destination.
      window.location.replace("/login");
    } catch {
      setNotice("Could not sign out. Please try again.");
    }
  }

  return (
    <SessionContext.Provider value={{ user, ready, notice, enter, exit }}>
      {children}
    </SessionContext.Provider>
  );
}
