import assert from "node:assert/strict";
import { test } from "node:test";
import { renderToStaticMarkup as render } from "react-dom/server";
import { Badge, ErrorBox } from "@/components/common";
import { Range } from "@/components/charts";
import { Ranking } from "@/components/breakdown";
import { Button } from "@/components/ui/button";
import { cameraError } from "@/lib/api";

test("failure states include a retry action only when one exists", () => {
  assert.equal(render(<ErrorBox />), "");
  assert.match(
    render(<ErrorBox error="Offline" retry={() => {}} />),
    /role="alert".*Retry/,
  );
  assert.doesNotMatch(render(<ErrorBox error="Denied" />), /button/);
});
test("rankings show a real empty state and order counts by frequency", () => {
  assert.match(
    render(<Ranking title="Zones" items={{}} />),
    /No matching incidents/,
  );
  const list = render(<Ranking title="Zones" items={{ B: 2, A: 4 }} />);
  assert.ok(list.indexOf(">A<") < list.indexOf(">B<"));
  assert.match(list, /width:50%/);
});
test("date selector preserves the chosen UTC window", () => {
  const selector = render(<Range days={30} set={() => {}} />);
  assert.match(selector, /aria-label="Analysis period"/);
  assert.match(selector, /selected="">30 days/);
});
test("incident content is escaped and disabled controls stay disabled", () => {
  assert.doesNotMatch(render(<Badge value="<script>" />), /<script>/);
  assert.match(render(<Button disabled>Analyze video</Button>), /disabled=""/);
});
test("camera advice distinguishes permission denial from missing hardware", () => {
  assert.match(cameraError(new DOMException("", "NotAllowedError")), /denied/);
  assert.match(
    cameraError(new DOMException("", "NotFoundError")),
    /scan again/,
  );
});
