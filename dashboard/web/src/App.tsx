import { createContext, useCallback, useContext, useState, type ReactNode } from "react";
import { HashRouter, NavLink, Route, Routes, useNavigate } from "react-router-dom";
import { useApi } from "./api";
import { EditDrawer } from "./components/EditDrawer";
import type { Application, Health } from "./types";
import Overview from "./pages/Overview";
import Pipeline from "./pages/Pipeline";
import FunnelPage from "./pages/Funnel";
import Runs from "./pages/Runs";
import Learning from "./pages/Learning";
import Mocks from "./pages/Mocks";
import LinkedIn from "./pages/LinkedIn";
import NotePage from "./pages/Note";
import SearchPage from "./pages/Search";
import Leads from "./pages/Leads";
import Prep from "./pages/Prep";
import Review from "./pages/Review";

const HealthContext = createContext<Health | null>(null);
export const useHealth = () => useContext(HealthContext);

/** Opens the edit drawer for an application and calls `reload` after a save
 * or a conflict, so the page shows what is on disk. */
export function useEditor(reload: () => void) {
  const health = useHealth();
  const [app, setApp] = useState<Application | null>(null);
  const close = useCallback(() => setApp(null), []);
  const drawer = app ? (
    <EditDrawer
      app={app}
      writable={health?.writable ?? false}
      today={health?.today ?? new Date().toISOString().slice(0, 10)}
      onClose={close}
      onSaved={() => {
        setApp(null);
        reload();
      }}
      onConflict={reload}
    />
  ) : null;
  return { open: setApp, drawer };
}

function SearchBox() {
  const nav = useNavigate();
  const [q, setQ] = useState("");
  return (
    <form
      onSubmit={(e) => {
        e.preventDefault();
        if (q.trim().length >= 2) nav(`/search?q=${encodeURIComponent(q.trim())}`);
      }}
    >
      <input className="search" placeholder="Search the vault" value={q} onChange={(e) => setQ(e.target.value)} aria-label="Search the vault" />
    </form>
  );
}

const NAV: [string, string][] = [
  ["/", "Today"],
  ["/leads", "Lead inbox"],
  ["/prep", "Interview prep"],
  ["/pipeline", "Pipeline"],
  ["/funnel", "Funnel"],
  ["/review", "Weekly review"],
  ["/runs", "Agent runs"],
  ["/learning", "Learning & certs"],
  ["/mocks", "Mock interviews"],
  ["/linkedin", "LinkedIn"],
];

function Layout({ children }: { children: ReactNode }) {
  const health = useHealth();
  return (
    <div className="shell">
      <aside className="side">
        <div className="brand">Career dashboard</div>
        <nav>
          {NAV.map(([to, label]) => (
            <NavLink key={to} to={to} end={to === "/"}>
              {label}
            </NavLink>
          ))}
        </nav>
        <div className="foot small muted">
          {health ? (
            <>
              Vault <code>{health.vault_name}</code>
              <br />
              {health.writable ? "Applications: editable" : "Read-only"}
            </>
          ) : (
            "Connecting…"
          )}
        </div>
      </aside>
      <main className="main">
        <div className="topbar">
          <div />
          <SearchBox />
        </div>
        {health && !health.ok && <div className="error">The vault folder isn't mounted at {health.vault}. Check VAULT_PATH in your .env.</div>}
        {children}
      </main>
    </div>
  );
}

export default function App() {
  const { data: health } = useApi<Health>("/api/health");
  return (
    <HealthContext.Provider value={health}>
      <HashRouter>
        <Layout>
          <Routes>
            <Route path="/" element={<Overview />} />
            <Route path="/pipeline" element={<Pipeline />} />
            <Route path="/leads" element={<Leads />} />
            <Route path="/prep" element={<Prep />} />
            <Route path="/review" element={<Review />} />
            <Route path="/funnel" element={<FunnelPage />} />
            <Route path="/runs" element={<Runs />} />
            <Route path="/learning" element={<Learning />} />
            <Route path="/mocks" element={<Mocks />} />
            <Route path="/linkedin" element={<LinkedIn />} />
            <Route path="/note" element={<NotePage />} />
            <Route path="/search" element={<SearchPage />} />
          </Routes>
        </Layout>
      </HashRouter>
    </HealthContext.Provider>
  );
}
