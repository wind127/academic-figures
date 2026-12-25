// Synthetic counts, no model or benchmark. Run from the repository root:
// python skills/academic-figures/scripts/compose.py examples/calibration/draw.js examples/calibration out 182
const W = 820, H = 418;
const stages = ["Before", "After"], classes = ["Cat", "Dog", "Fox"];
const navy = "#102947", teal = "#096F72", orange = "#D86111";
const top = 53, cellW = 96, cellH = 76, size = classes.length;
const width = size * cellW, height = size * cellH;
const focus = {actual: "Fox", predicted: "Dog", label: "Foxes misclassified as dogs"};

// Use the actual class as denominator. Keep the source keys for every row.
if (rows.length !== stages.length * size * size ||
    new Set(rows.map(d => d.id)).size !== rows.length) {
  throw Error("Expected one uniquely identified record per cell");
}
const keys = data => data.map(d => d.id);
const cells = stages.map(stage => classes.flatMap(row => {
  const records = rows.filter(d => d.stage === stage && d.actual === row);
  if (records.length !== size || records.some(d => !/^\d+$/.test(d.count))) {
    throw Error("Invalid counts for " + stage + " " + row);
  }
  const total = records.reduce((sum, d) => sum + Number(d.count), 0);
  if (!Number.isSafeInteger(total) || !total) throw Error("Invalid row total");
  return records.map(d => ({
    id: d.id, row, col: d.predicted, value: 100 * Number(d.count) / total,
    total, source: keys(records)
  }));
}));
const totals = new Set(cells.flat().map(d => d.total));
if (totals.size !== 1) throw Error("This example assumes equal class sizes");
const pct = v => Number(v.toFixed(1)) + "%";

rect(0, 0, W, H, "white");
const highlights = cells.map((data, i) => {
  const x = [74, 452][i], id = stages[i].toLowerCase();
  text(x + width/2, 26, stages[i], 24, 700, navy);
  plots.heat({
    id, data, rowKeys: classes, colKeys: classes,
    x, y: top, w: width, h: height, font: 10.8,
    rowTitle: "Actual", colTitle: "Predicted class", unit: "%",
    ticks: [0, 25, 50, 75, 100], colorbar: i === 1, labels: false
  });

  // Keep both panels on one scale. Add high-contrast values and thin gutters.
  group(id + "-labels", () => {
    for (let k = 1; k < size; ++k) {
      const a = x + k * cellW, b = top + k * cellH;
      line(a, top, a, top + height, "white", 2);
      line(x, b, x + width, b, "white", 2);
    }
    for (const cell of data) {
      const a = x + classes.indexOf(cell.col) * cellW;
      const b = top + classes.indexOf(cell.row) * cellH;
      const cx = a + cellW/2, cy = b + cellH/2;
      const mark = cell.row === focus.actual && cell.col === focus.predicted;
      if (mark) rect(a + 5, b + 5, cellW - 10, cellH - 10, "none", orange, 3.5);
      text(cx, cy, pct(cell.value), 21, mark ? 700 : 400, cell.value > 55 ? "white" : navy);
      bind(cell.id + "-percent", cell.source, {numerator: cell.id, denominator: cell.total}, [cx, cy]);
    }
  });
  return data.find(d => d.row === focus.actual && d.col === focus.predicted);
});

group("comparison", () => {
  const [before, after] = highlights;
  rect(149, 349, 24, 19, "none", orange, 3);
  text(186, 358, focus.label, 21, 700, navy, "start");
  text(558, 358, pct(before.value), 23, 700, navy, "end");
  arrow(571, 358, 610, 358, teal, 2.6, 9);
  text(623, 358, pct(after.value), 23, 700, teal, "start");
  bind("comparison", highlights.flatMap(d => d.source),
       {before: before.value, after: after.value}, [590, 358]);
});
text(W/2, 394, "Synthetic data   ·   " + cells[0][0].total +
     " cases per class   ·   Each row sums to 100%", 16, 400, "#415772");