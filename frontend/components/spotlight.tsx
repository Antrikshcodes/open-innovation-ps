// Match object-fit: contain by using the JPEG's own coordinate system.
export function Spotlight({
  box,
  width,
  height,
}: {
  box: number[];
  width: number;
  height: number;
}) {
  const [l, t, r, b] = box;
  if (
    box.length !== 4 ||
    !box.every(Number.isFinite) ||
    l < 0 ||
    t < 0 ||
    r <= l ||
    b <= t ||
    r > width ||
    b > height
  )
    return null;
  const x = Math.max(0, l - 7),
    y = Math.max(0, t - 7),
    right = Math.min(width, r + 7),
    bottom = Math.min(height, b + 7);
  return (
    <svg
      aria-hidden="true"
      className="absolute inset-0 h-full w-full pointer-events-none"
      viewBox={`0 0 ${width} ${height}`}
      preserveAspectRatio="xMidYMid meet"
    >
      <path
        fill="#080c10"
        opacity={0.38}
        fillRule="evenodd"
        d={`M0 0H${width}V${height}H0ZM${x} ${y}H${right}V${bottom}H${x}Z`}
      />
      <rect
        x={x}
        y={y}
        width={right - x}
        height={bottom - y}
        rx={4}
        fill="none"
        stroke="white"
        strokeWidth={1.5}
        vectorEffect="non-scaling-stroke"
      />
    </svg>
  );
}
