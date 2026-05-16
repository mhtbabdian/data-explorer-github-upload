import { useState } from "react";
import { NavLink, Route, Routes } from "react-router-dom";
import { getStoredAccessToken, storeAccessToken } from "./api/client";
import SearchPage from "./pages/SearchPage";
import DetailPage from "./pages/DetailPage";
import StatisticsPage from "./pages/StatisticsPage";

export default function App() {
  const [accessToken, setAccessToken] = useState(() => getStoredAccessToken());
  const [tokenDraft, setTokenDraft] = useState("");
  const [authVersion, setAuthVersion] = useState(0);
  const hasAccessToken = accessToken.trim().length > 0;

  function saveToken(nextToken: string) {
    storeAccessToken(nextToken);
    setAccessToken(nextToken.trim());
    setTokenDraft("");
    setAuthVersion((version) => version + 1);
  }

  return (
    <div className="app-shell">
      <header className="topbar">
        <NavLink className="brand-lockup" to="/search" aria-label="Data Explorer search">
          <span className="brand-mark">DE</span>
          <span>
            <strong>Data Explorer</strong>
            <small>NYC yellow taxi trips</small>
          </span>
        </NavLink>
        <nav aria-label="Primary navigation">
          <NavLink to="/search">Search</NavLink>
          <NavLink to="/statistics">Statistics</NavLink>
        </nav>
        <form
          className="token-form"
          onSubmit={(event) => {
            event.preventDefault();
            saveToken(tokenDraft);
          }}
        >
          <label>
            API token
            <input
              autoComplete="off"
              placeholder={hasAccessToken ? "Token saved" : "Enter bearer token"}
              type="password"
              value={tokenDraft}
              onChange={(event) => setTokenDraft(event.target.value)}
            />
          </label>
          <button type="submit">{hasAccessToken ? "Update" : "Unlock"}</button>
          {hasAccessToken && (
            <button className="secondary-button" type="button" onClick={() => saveToken("")}>
              Clear
            </button>
          )}
        </form>
      </header>
      <main>
        <Routes>
          <Route path="/" element={<SearchPage authVersion={authVersion} token={accessToken} />} />
          <Route path="/search" element={<SearchPage authVersion={authVersion} token={accessToken} />} />
          <Route path="/records/:id" element={<DetailPage authVersion={authVersion} token={accessToken} />} />
          <Route path="/statistics" element={<StatisticsPage authVersion={authVersion} token={accessToken} />} />
        </Routes>
      </main>
    </div>
  );
}
