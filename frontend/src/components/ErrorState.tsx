export default function ErrorState({ message }: { message: string }) {
  return (
    <div className="state error">
      <strong>Something went wrong</strong>
      <span>{message}</span>
    </div>
  );
}
