"""Fixed operating point for the RF100 construction safety v1 test split."""

from app.detection.tracking import overlap

LABELS = ("helmet", "no_helmet", "no_vest", "person", "vest")
AXIS = (*LABELS, "background")


def targets(path, width, height):
    for line in path.read_text().splitlines():
        label, x, y, w, h = map(float, line.split())
        if not label.is_integer() or not 0 <= label < len(LABELS) or min(w, h) <= 0:
            raise ValueError(f"Invalid label in {path}")
        yield LABELS[int(label)], (
            (x - w/2)*width, (y - h/2)*height,
            (x + w/2)*width, (y + h/2)*height,
        )


def ratio(n, d):
    return round(n/d, 4) if d else None


class Score:
    def __init__(self):
        self.matrix = [[0 for _ in AXIS] for _ in AXIS]

    def add(self, truth, predictions):
        remaining = list(truth)
        pending = sorted(predictions, key=lambda d: -d.score)
        # Match same class first. Pair leftover substitutions for diagnostics.
        for require_class in (True, False):
            unmatched = []
            for hit in pending:
                options = ((overlap(box, hit.box), i) for i, (label, box) in enumerate(remaining)
                           if not require_class or label == hit.label)
                iou, index = max(options, default=(0, None))
                if iou >= 0.5:
                    actual, _ = remaining.pop(index)
                    self.matrix[AXIS.index(actual)][AXIS.index(hit.label)] += 1
                else:
                    unmatched.append(hit)
            pending = unmatched
        for label, _ in remaining:
            self.matrix[AXIS.index(label)][-1] += 1
        for hit in pending:
            self.matrix[-1][AXIS.index(hit.label)] += 1

    def report(self):
        metrics = {}
        for i, name in enumerate(LABELS):
            tp = self.matrix[i][i]
            fp = sum(row[i] for row in self.matrix) - tp
            fn = sum(self.matrix[i]) - tp
            metrics[name] = dict(tp=tp, fp=fp, fn=fn, precision=ratio(tp, tp+fp),
                                 recall=ratio(tp, tp+fn), f1=ratio(2*tp, 2*tp+fp+fn))
        return dict(axis=AXIS, actual_by_predicted=self.matrix, classes=metrics)
