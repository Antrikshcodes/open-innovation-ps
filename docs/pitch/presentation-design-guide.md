# Presenting SiteGuard on a projector

Use [SiteGuard-AI.pptx](SiteGuard-AI.pptx) in widescreen 16:9. The slide text and speaker notes are editable. The dashboard, model output and crops are images. The [architecture diagram](architecture-explanation.md) is available separately for questions.

## Visual system

- Use charcoal `#15191E` for the opening, evidence and close. Set white copy against charcoal. Use safety orange `#FF8A32` for W9 and the key message.
- On warm white `#F5F4F0`, use charcoal headings, slate `#46505A` copy and deep orange `#A24107` for emphasis. Leave application severity colours and text intact.
- Use Arial throughout. The opening is 51 pt, main slide headings 34 pt and body text generally 18–26 pt. Use 11 pt only for credits and source captions. Keep titles on one line and allow roughly 5% inset for text.
- Keep the screen still while someone reads an overlay. Use a pointer to locate an anchor. Avoid transitions on the comparison. Test the projector from the last row and use slide 6 if the overlay is too small.
- The opening call is an illustrative scenario. Keep the synthetic label visible. Never redraw boxes, change a prediction or fill an empty chart for visual balance.

## Slide layout

| Slide | Composition | What to point out |
| --- | --- | --- |
| 1 | Dark cover with product, tagline and presenter at left. Unmarked synthetic scene at right | Let the audience count five people |
| 2 | Crop the same frame on the left. Set the imagined caller’s words in dark orange on the right | Several workers could fit the description |
| 3 | Place three short operator actions beside a wide crop of the empty console | Local demo and Try synthetic reel |
| 4 | Give most of the dark slide to the full evidence JPEG. Keep W9 and the finding at right | Point to the bottom of W9’s box and follow the red boundary |
| 5 | Align four plain stage names with their explanations. Emphasize the PPE rule | Distinguish a missing prediction from a prediction of missing gear |
| 6 | Pair W9 and W5 crops at the same scale. Describe the review controls at right | Read the two question marks for W5 |
| 7 | Place the proposed pilot on the left with the three evaluation measures on the right | Ask how many interruptions a supervisor could tolerate |
| 8 | Use a single large decision statement, the pilot ask and a readable repository address | Keep the address visible during questions |

## Screenshot checklist

Use a fresh [local demo](http://127.0.0.1:3100). Record only approved media. Hide personal tabs, downloads and system notifications. Wait for images to decode and transient notices to clear. Capture the application window at 1440 × 900 or larger. Keep the demo label or add a factual caption when cropping. Record the run and video offset with each export.

- [ ] **Overview** at `/`. Keep Local demo, Try synthetic reel, zero incidents and the unassessed compliance value. Existing [desktop](../screens/overview-1440.png) and [mobile](../screens/overview-390.png) captures are available.
- [ ] **Live monitoring** at `/monitor`. Select **Synthetic reel**, **Run sample analysis**. Capture the annotated preview and then **Session summary** and **Worker detections**. For a camera alternative, use only a consenting subject in a safe setting.
- [ ] **Restricted zones** at `/zones`. Show the saved **Training area** under the synthetic profile after the analysis. Leave it unchanged.
- [ ] **Risk timeline** at `/timeline`. Select a multiple-alert marker, capture the timestamp and alert sequence, then **Focus W…** and **Next alert** at the same moment. Preserve both the focused UI and the full annotated image via **Full size**.
- [ ] **Review alert**. Capture the trigger, evidence and the temporary worker ID. Add a nonpersonal note and use **Mark reviewed**. Capture confirmation or open the record under **Incidents** at `/incidents` for its history.
- [ ] **Analytics** at `/analytics`. Include the period, incident categories and assessed observation context. A zone-only result should stay zone-only.
- [ ] **Reports** at `/reports` and **Safety assistant** at `/assistant` are optional backups. Save a daily PDF and capture a local preset answer with its incident reference. Keep rehearsal exports separate from site records.

## Media attribution and reuse

Slides 1, 2, 4 and 6 use **Simuletic, [CCTV Construction PPE Compliance Detection Dataset](https://github.com/Simuletic/cctv-ppe-compliance-detection-dataset/tree/c196a62478bf9789d2e71fe47dff42133b4a6010)**, synthetic validation image `ppe_0032.jpg`, under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). The presentation resizes the image and crops a detail. The [reel builder](../../backend/sample_clip.py) scales the image, labels it and repeats it. SiteGuard adds the detector outputs and a training polygon. Slide 6 crops two regions of that same saved frame. Credits and source links are in the slide notes.

Use those images only for permitted noncommercial purposes. Confirm event, recording and distribution terms before showing them. Retain the credits when exporting or sharing the deck. For other uses, substitute appropriately licensed media, run it through the product and update all observations, narration and captions. The slide 3 screenshot comes from the repository’s own console.
