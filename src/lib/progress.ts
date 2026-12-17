import {useCallback, useSyncExternalStore} from 'react';

const KEY = 'acs-studied';

function read(): string[] {
  try {
    const v = JSON.parse(localStorage.getItem(KEY) ?? '[]');
    return Array.isArray(v) ? v.map(String) : [];
  } catch {
    return [];
  }
}

const listeners = new Set<() => void>();
let snapshot = read();

function subscribe(fn: () => void) {
  listeners.add(fn);
  return () => listeners.delete(fn);
}

function write(next: string[]) {
  snapshot = next;
  try {
    localStorage.setItem(KEY, JSON.stringify(next));
  } catch {
    /* storage unavailable: progress lasts for this visit only */
  }
  listeners.forEach((l) => l());
}

/** Which lectures the reader has marked as studied (kept in this browser only). */
export function useStudied() {
  const studied = useSyncExternalStore(subscribe, () => snapshot);
  const toggle = useCallback((n: number) => {
    const k = String(n);
    write(snapshot.includes(k) ? snapshot.filter((x) => x !== k) : [...snapshot, k]);
  }, []);
  return {studied, isStudied: (n: number) => studied.includes(String(n)), toggle};
}
