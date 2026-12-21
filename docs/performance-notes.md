# What the local rehearsal measured

These measurements describe the tested workstation and a small controlled input. They cannot predict field accuracy, live camera delay, concurrent throughput or battery life.

## Test conditions

The presenter identified the target as a MacBook Pro M5 with 16 GB RAM. The test process reported Darwin arm64, macOS 27.3, Python 3.12.15 and OpenCV 5.1.0. Sandbox restrictions prevented independent chip and RAM identification. All reported Mac runs used the pinned BuildVision Hazards v0.3 ONNX file through OpenCV DNN on CPU. The production frontend ran with Node 24.17.0.

The prepared input was a local 1280 × 720 AVI with 240 frames at 10 fps. Eight synthetic stills each repeat for three seconds. The monitor sampled two frames per video second. The guided analysis starts new tracks at known cuts and applies the training polygon. The standalone preflight does neither. Keep these runs separate.

## Measurements

| Operation | Observation | Method |
| --- | --- | --- |
| Detector initialization | 50.36 ms | One new detector in a Python process after imports. Timed load and digest checks once. Filesystem cache was uncontrolled |
| Sample retrieval and prediction | 58.12 ms median, 54.66–63.89 ms range | One initial frame excluded. Timed retrieval and prediction for each of the remaining 47 samples with a monotonic clock |
| Frame processing without video decoding | 54.9 ms first, 51.6 ms median thereafter | Separate preflight measured 48 pipeline calls, including tracking, overlay, JPEG, observation writes and empty zone lookup. No alert writes in this run |
| Peak resident memory | 315 MiB | macOS process high-water mark from getrusage after a temporary database fixture and raw prediction loop. Includes interpreter and libraries, excludes browser and other processes |
| Guided job | 3.12 seconds elapsed | One warmed run from POST through observed completion, polling at 250 ms intervals. Includes media decoding, stores, HTTP and polling delay |
| Frontend build | 34 JS chunks, 1,593,329 bytes raw, 493,316 bytes gzip | Summed every .js file under .next/static/chunks after the production build and compressed each separately. A route downloads only its required subset |

To repeat the pipeline measurement after [preparation](DEMO.md), run the following from the repository root.

```bash
(cd backend && SITEGUARD_ENGINE=opencv .venv/bin/python preflight.py data/samples/synthetic-ppe-test.avi)
```

## Initial scripts by route

The final local production build served all ten operator routes with HTTP 200. Count unique script sources under `/_next/static/` in each HTML response. Compress each referenced file separately with Python gzip and sum its byte length. The same shared script can appear on several routes. This estimates payload size and excludes styles, images, HTML, dynamic imports and cache reuse.

| Route | Script files | Estimated gzip bytes |
| --- | ---: | ---: |
| Overview | 15 | 357,197 |
| Live monitoring | 10 | 208,579 |
| Risk timeline | 12 | 225,470 |

The overview includes interactive charts. The monitor has a smaller initial script payload. No rendering bottleneck was established, so this pass retained the existing chart library.

## Loopback API

After the guided run and one review, an HTTPX client issued 30 sequential GET requests per endpoint over a reused connection. There were 11 stored incidents and no active analysis. Times include reading the response body. The 95th percentile uses the 29th sorted measurement. No concurrency or network latency beyond loopback was simulated.

| Endpoint | Median (ms) | p95 (ms) |
| --- | ---: | ---: |
| Health | 0.43 | 0.54 |
| Dashboard stats | 1.60 | 1.90 |
| Analytics | 1.17 | 1.49 |
| Session timeline | 0.87 | 0.97 |

## Change supported by measurements

A compliance question previously loaded full incident records, then fetched a dashboard snapshot. It needs only two totals. In a temporary SQLite database, insert 2,500 current open records with 500-character notes and one sample row with two compliant and one violation observation. Time 20 sequential calls to `facts(repo, Intent(topic="compliance", days=7))` with a monotonic clock, excluding fixture setup.

| Same fixture | Median before | Median after |
| --- | ---: | ---: |
| Local compliance answer | 11.27 ms | 0.36 ms |

The new query sums assessed samples within the same UTC window. A [regression test](../backend/tests/test_assistant.py) fails if this topic loads incident history. The result is specific to that fixture and excludes HTTP or external language services.

The monitor permits one camera frame in flight and skips unchanged preview payloads on video polls. Its time shortcuts fetch at most 60 alert summaries. They do not preload evidence images. Browser checks cover layout and interaction. We have no browser frame-rate profile, physical camera round-trip distribution, multi-camera load test or long-session memory trace. Measure those separately on representative equipment before setting operating limits.
