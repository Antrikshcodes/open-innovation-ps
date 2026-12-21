// A line drawing of a tower crane and the structural bays below it.
export function Blueprint() {
  return (
    <svg
      aria-hidden="true"
      className="blueprint"
      width="490"
      height="254"
      viewBox="0 0 490 254"
      fill="none"
      strokeWidth="1.05"
      stroke="currentColor"
      strokeLinejoin="round"
    >
      <defs>
        <pattern
          id="truss"
          width="18"
          height="16"
          patternUnits="userSpaceOnUse"
        >
          <path d="M0 16 9 0l9 16" />
        </pattern>
        <pattern id="mast" width="20" height="22" patternUnits="userSpaceOnUse">
          <path d="M0 0l20 22H0L20 0z" />
        </pattern>
        <pattern id="bays" width="31" height="27" patternUnits="userSpaceOnUse">
          <path d="M0 0h31v27H0zM4 4h23v23H4z" />
        </pattern>
      </defs>
      <g opacity=".42">
        <path d="M0 254v-39h45v-29h27v39h40V164h32v40h56v-22h41v62h80v-83h34v-31h31v19h104M54 215v-67h40v67M58 148v-8h31v8M65 140v-15M424 149V33h35v134M431 33V22h22v11M445 22V8" />
        {Array.from({ length: 8 }, (_, i) => (
          <path
            key={i}
            d={"M424 " + (41 + i * 12) + "h35M55 " + (154 + i * 8) + "h40"}
          />
        ))}
      </g>
      <g transform="translate(26 0)">
        <path d="M216 254V80h20v174M220 253V80m12 0v174M54 80V64h288v16z" />
        <path d="M216 88h20v176h-20z" fill="url(#mast)" />
        <path d="M54 64h288v16H54z" fill="url(#truss)" />
        <path d="M210 64l15-48 16 48zM225 16 57 64m168-48L141 64m84-48 98 48M225 16V7m-8 35h17m-22 14h26M208 88h37V80h-37zM342 79l-7-15M310 80v20h27V80M315 80v20m5-20v20m6-20v20m6-20v20" />
        <path d="M191 80v21h24V80M196 82v11h14V82M187 102h31M52 80h293" />
        <g stroke="#ff954f">
          <path
            d="M115 81h18v6h-18zM121 87v49m7-49v49M118 136h13l-4 10h-5zM125 146v5a5 5 0 1 0 5 5M225 7V3"
            strokeWidth="1.5"
          />
          <path d="M118 136h13l-4 10h-5z" fill="#ff954f" />
        </g>
      </g>
      <g fill="#202830">
        <path d="M302 254v-91l94-48 100 40v99z" />
        <path d="M396 115v139M302 163v91m0-85 94-47 100 40" />
        {Array.from({ length: 4 }, (_, i) => (
          <path
            key={i}
            d={
              "M302 " +
              (169 + i * 26) +
              "l94 -" +
              (47 - i * 10) +
              " 100 " +
              (40 - i * 8) +
              "v7l-100 -" +
              (40 - i * 8) +
              " -94 " +
              (47 - i * 10) +
              "z"
            }
          />
        ))}
        <path d="M322 254V153m4 101V152m21 102V140m5 114V138m21 116V127m5 127V125m42 129V125m6 129V128m24 126V137m7 117V140m25 114V150" />
        <path
          d="M302 163v-13l94-48 100 40v13M314 157v-13m36-5v-14m23 3v-14m23 1v-14m30 26v-13m31 25v-13"
          fill="none"
        />
        <path
          d="M85 254v-54l67-28 78 28v54M85 206l67-28 78 28M85 230l67-20 78 20M85 236l67-20 78 20M152 172v82m-26-71v71m-23-62v62m76-72v72m28-62v62M85 200v-13l67-28 78 28v13"
          fill="none"
        />
        <path d="M242 254v-29h87v29m-83-29v-7h73v7M259 225v29m28-29v29m25-29v29" />
      </g>
    </svg>
  );
}
