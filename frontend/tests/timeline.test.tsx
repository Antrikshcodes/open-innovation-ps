import assert from "node:assert/strict";
import { test } from "node:test";
import { renderToStaticMarkup as render } from "react-dom/server";
import { frameLabel, moments, timecode, type Flag } from "@/lib/timeline";
import { ClipLinks } from "@/components/clip-moments";
import { Spotlight } from "@/components/spotlight";
import { TimeRail } from "@/components/time-rail";
test("focus follows portrait evidence coordinates and ignores invalid boxes", () => {
  const view = (box: number[]) =>
    render(<Spotlight box={box} width={540} height={960} />);
  assert.match(view([1, 2, 530, 960]), /viewBox="0 0 540 960"/);
  assert.match(view([1, 2, 530, 960]), /x="0" y="0" width="537" height="960"/);
  assert.equal(view([5, 3, 541, 800]), "");
  assert.equal(view([1, 2, 0, 300]), "");
});
test("review shortcuts use detected offsets, group ties and disclose truncation", () => {
  const items = [
    { offset: 0, id: "a" },
    { offset: 9, id: "b" },
    { offset: 9, id: "c" },
  ] as Flag[];
  const html = render(<ClipLinks items={items} session="x" total={4} />);
  assert.equal(html.match(/<a /g)?.length, 2);
  assert.match(html, /First 3 of 4 alerts/);
  assert.match(html, /Review 00:09.000 · 2 alerts/);
  assert.match(html, /session=x&amp;alert=b/);
  assert.equal(render(<ClipLinks items={[]} session="x" total={0} />), "");
});
test("clip time zero and midnight are distinct from elapsed processing time", () => {
  const t = "2026-01-02T00:00:03.050Z";
  assert.equal(frameLabel({ timestamp: t, offset: 0 }), "00:00.000");
  assert.equal(frameLabel({ timestamp: t, offset: null }), "00:00:03.050");
  assert.equal(timecode(59.9999), "01:00.000");
});
test("coincident alerts remain selectable without covering each other", () => {
  const items = [0, 0, 1.5].map((offset) => ({ offset })) as Flag[];
  assert.deepEqual(moments(items), [
    { time: 0, indices: [0, 1] },
    { time: 1.5, indices: [2] },
  ]);
  const html = render(<TimeRail items={items} index={1} pick={() => {}} />);
  assert.equal(html.match(/<button/g)?.length, 2);
  assert.match(html, /00:00.000 · 2 alerts" aria-pressed="true"/);
});
