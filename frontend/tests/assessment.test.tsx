import assert from "node:assert/strict";
import { test } from "node:test";
import { renderToStaticMarkup as render } from "react-dom/server";
import { Assessment } from "@/components/assessment";

const helmet = { label: "Helmet not detected", confidence: 0.84, samples: 2 };
const vest = {
  label: "Uncertain detection",
  confidence: null,
  reason: "Overlapping workers",
};
test("a partial streak never renders a confirmed violation", () => {
  const html = render(
    <Assessment state="uncertain" helmet={helmet} vest={vest} />,
  );
  assert.match(html, /Unable to determine/);
  assert.match(html, /Possible missing helmet/);
  assert.match(html, /84% · 2\/3 samples/);
  assert.match(html, /Overlapping workers/);
  assert.doesNotMatch(html, /badge (violation|compliant)/);
});
test("rechecked cues display their origin separately from their score", () => {
  const html = render(
    <Assessment
      state="uncertain"
      helmet={{ ...helmet, rechecked: true }}
      vest={vest}
    />,
  );
  assert.match(html, /84% · 2\/3 samples · Upper-body crop/);
  assert.equal(html.match(/Upper-body crop/g)?.length, 1);
});

test("confirmed decision follows track state", () => {
  const html = render(
    <Assessment
      state="violation"
      helmet={{ ...helmet, samples: 3 }}
      vest={vest}
    />,
  );
  assert.match(html, /PPE violation/);
  assert.match(html, /Helmet not detected/);
  assert.doesNotMatch(html, /Possible missing/);
});
