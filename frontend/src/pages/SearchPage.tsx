import { useMemo, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { getPaymentTypes, getZones, searchTrips } from "../api/client";
import ErrorState from "../components/ErrorState";
import LoadingState from "../components/LoadingState";
import Pagination from "../components/Pagination";
import ResultsTable from "../components/ResultsTable";
import SearchFilters, { defaultFilters, type FilterState } from "../components/SearchFilters";

function toParams(filters: FilterState, page: number) {
  const params = new URLSearchParams();
  Object.entries(filters).forEach(([key, value]) => {
    if (value !== "" && value !== false) params.set(key, String(value));
  });
  params.set("page", String(page));
  params.set("page_size", "50");
  return params;
}

export default function SearchPage({ authVersion, token }: { authVersion: number; token: string }) {
  const [filters, setFilters] = useState(defaultFilters);
  const [submittedFilters, setSubmittedFilters] = useState(defaultFilters);
  const [page, setPage] = useState(1);
  const params = useMemo(() => toParams(submittedFilters, page), [submittedFilters, page]);
  const hasToken = token.trim().length > 0;

  const zones = useQuery({ queryKey: ["zones", authVersion], queryFn: () => getZones(token), enabled: hasToken });
  const payments = useQuery({ queryKey: ["payments", authVersion], queryFn: () => getPaymentTypes(token), enabled: hasToken });
  const results = useQuery({
    queryKey: ["search", authVersion, params.toString()],
    queryFn: () => searchTrips(params, token),
    enabled: hasToken,
  });

  return (
    <div className="page">
      <section className="page-hero search-hero">
        <div>
          <p className="eyebrow">Trip Explorer</p>
          <h1>Search yellow taxi trips</h1>
          <p className="page-lead">
            Filter NYC TLC trips by date, route, fare, distance, and payment type.
          </p>
        </div>
        <div className="hero-metrics" aria-label="Search defaults">
          <div>
            <span>Default month</span>
            <strong>Jan 2024</strong>
          </div>
          <div>
            <span>Page size</span>
            <strong>50 rows</strong>
          </div>
        </div>
      </section>
      <SearchFilters
        filters={filters}
        zones={zones.data ?? []}
        paymentTypes={payments.data ?? []}
        onChange={setFilters}
        onSubmit={() => {
          setPage(1);
          setSubmittedFilters(filters);
        }}
      />
      {!hasToken && (
        <>
          <div className="state access-state">
            <strong>UI is public. Queries are locked.</strong>
            <span>Enter the API bearer token in the top bar to load zones, run searches, and open records.</span>
          </div>
          <section className="panel placeholder-panel" aria-label="Placeholder search preview">
            <div className="section-toolbar">
              <div>
                <p className="eyebrow">Placeholder</p>
                <h2>Paper preview of search results</h2>
              </div>
              <span className="data-chip">No API query</span>
            </div>
            <div className="placeholder-table">
              <div>
                <span>Pickup zone</span>
                <strong>Lorem ipsum terminal</strong>
              </div>
              <div>
                <span>Dropoff zone</span>
                <strong>Dolor sit avenue</strong>
              </div>
              <div>
                <span>Total</span>
                <strong>$24.80</strong>
              </div>
              <div>
                <span>Status</span>
                <strong>Token required</strong>
              </div>
            </div>
          </section>
        </>
      )}
      {results.isLoading && <LoadingState />}
      {results.isError && <ErrorState message="The API could not return search results." />}
      {results.data && (
        <section className="results-section" aria-label="Search results">
          <div className="section-toolbar">
            <div>
              <p className="eyebrow">Results</p>
              <h2>{results.data.total.toLocaleString()} trips found</h2>
            </div>
            <span className="data-chip">Page {page}</span>
          </div>
          <ResultsTable items={results.data.items} />
          <Pagination page={page} pageSize={results.data.page_size} total={results.data.total} onPageChange={setPage} />
        </section>
      )}
    </div>
  );
}
