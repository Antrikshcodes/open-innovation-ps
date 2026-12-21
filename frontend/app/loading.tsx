export default function Loading() {
  return (
    <div className="stack" role="status">
      <span className="sr-only">Loading workspace</span>
      <div className="skeleton w-1/3 h-9" />
      <div className="tiles">
        {[1, 2, 3, 4].map((i) => (
          <div key={i} className="skeleton h-32" />
        ))}
      </div>
      <div className="skeleton h-72" />
    </div>
  );
}
