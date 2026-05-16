export default function LoadingState() {
  return (
    <div className="state loading-state" role="status">
      <span className="spinner" aria-hidden="true" />
      <strong>Loading data...</strong>
    </div>
  );
}
