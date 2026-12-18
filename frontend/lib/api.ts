export type Role = "studio" | "client";
export type Profile = { id: number; role: Role; name: string; email: string };
export const types = [
  "residential",
  "commercial",
  "hospitality",
  "institutional",
  "healthcare",
  "industrial",
] as const;
export type Kind = (typeof types)[number];
export const statuses = {
  new: "New",
  replied: "Replied",
  proposal_sent: "Proposal sent",
  declined: "Declined",
};
export type Status = keyof typeof statuses;
export type Studio = {
  id: number;
  name: string;
  minimum_budget: string;
  project_types: Kind[];
};
export type Brief = {
  studio_id: number;
  project_type: Kind;
  budget: string;
  timeline: string;
  description: string;
  city: string;
};
export type Inquiry = Brief & {
  id: number;
  created_at: string;
  status: Status;
  outside_criteria: boolean;
  contact_shared_at: string | null;
};
export type Detail = Inquiry & {
  messages: { id: number; sender: Role; created_at: string; body: string }[];
  contact: { email: string; phone: string } | null;
};

type Token = { access_token: string; expires_in: number };
let access = "";

// An access token belongs to one browser login. Never retry a previous
// account's request with credentials from a new login in another tab.
const sessionKey = "formline-session-change";
function notifyTabs() {
  try {
    localStorage.setItem(sessionKey, String(Date.now()));
  } catch {
    /* Storage may be disabled. */
  }
}

export function onAccountChange() {
  const listener = (event: StorageEvent) => {
    if (event.key === sessionKey) window.location.reload();
  };
  window.addEventListener("storage", listener);
  return () => window.removeEventListener("storage", listener);
}
let pending: Promise<boolean> | undefined;

async function request(
  path: string,
  method: string,
  body?: unknown,
  token?: string,
) {
  const headers = new Headers();
  if (body !== undefined) headers.set("Content-Type", "application/json");
  if (token) headers.set("Authorization", "Bearer " + token);
  return fetch(path.startsWith("/auth/") ? path : "/api" + path, {
    method,
    headers,
    body: JSON.stringify(body),
    credentials: "same-origin",
    cache: "no-store",
  });
}

async function read<T>(response: Response): Promise<T> {
  if (!response.ok) {
    const error = await response.json().catch(() => null);
    const detail = error?.detail;
    throw new Error(
      typeof detail === "string"
        ? detail
        : (detail?.[0]?.msg ??
            "Could not reach the service. Please try again."),
    );
  }
  return response.status === 204 ? (undefined as T) : response.json();
}

// The browser holds the HttpOnly cookie. Serialize rotations across tabs.
async function exclusive<T>(action: () => Promise<T>): Promise<T> {
  return navigator.locks
    ? await navigator.locks.request("formline-session", action)
    : action();
}

export function restore(): Promise<boolean> {
  if (!pending) {
    pending = exclusive(async () => {
      const response = await request("/auth/refresh", "POST");
      if (response.status === 401) {
        access = "";
        return false;
      }
      access = (await read<Token>(response)).access_token;
      return true;
    }).finally(() => {
      pending = undefined;
    });
  }
  return pending;
}

export async function login(role: Role, email: string, password: string) {
  return exclusive(async () => {
    const result = await request("/auth/login", "POST", {
      role,
      email,
      password,
    });
    if (result.status === 401)
      throw new Error("Check your role, email and password.");
    access = (await read<Token>(result)).access_token;
    notifyTabs();
  });
}

export async function logout() {
  await exclusive(async () => {
    await read<void>(await request("/auth/logout", "POST"));
    access = "";
    notifyTabs();
  });
}

export async function api<T>(
  path: string,
  method = "GET",
  body?: unknown,
): Promise<T> {
  const token = access;
  let response = await request(path, method, body, token);
  if (response.status === 401 && token) {
    if (access === token) await restore();
    if (access) response = await request(path, method, body, access);
    if (response.status === 401) {
      access = "";
      window.dispatchEvent(new Event("session-ended"));
      throw new Error("Session expired. Please sign in again.");
    }
  }
  return read<T>(response);
}

export const money = (value: string) =>
  new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 2,
    minimumFractionDigits: 0,
  }).format(Number(value));

export const title = (name: string) => name[0].toUpperCase() + name.slice(1);
export const errorText = (error: unknown) =>
  error instanceof Error ? error.message : "Please try again.";
