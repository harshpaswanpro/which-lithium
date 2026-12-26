# Which lithium?

> **Which old battery packs are worth opening for a test?** A small score opens 30 packs in 100 and sends about one to the wrong line.

A truck of old battery packs arrives at a recycler. Some hold nickel and cobalt, some only iron phosphate, and each kind needs its own process. Many labels are gone, and some of the others are wrong. Which packs are worth opening for a test?

**[Open the yard](https://harshpaswanpro.github.io/which-lithium/)**

![A painted truck, two skips and old battery packs on a roller line](assets/yard.jpg)

**Sort ten packs.** Each one goes on the scale. You see its label, voltage and weight, and you send it to the nickel skip or the iron phosphate skip, or pay to open it. Then compare four rules on trucks of 100 packs.

![A pack on the scale after one cell was tested](assets/sort.jpg)
![A hundred packs on the ground, two in the wrong place](assets/compare.jpg)

## Why I made it

In November 2026 the head of an Indian recycler [told S&P Global](https://www.spglobal.com/energy/en/news-research/latest-news/metals/111026-end-of-life-ev-batteries-to-dominate-indias-recycling-feedstock-by-decade-end-recyclekaro-ceo) that nickel (NMC) packs hold valuable metals while iron phosphate (LFP) packs hold none, and that LFP pays only with a process made for it. Another recycler says that it accepts mixed and unidentified packs. I wondered how a yard can tell them apart quickly. Voltage does not settle it: 15 iron phosphate cells and 13 nickel cells both give about 48 volts. I do not know how any real plant does it.

## What it found

Average of 400 simulated trucks with 100 packs, when one test costs ₹150:

| Rule | Packs in the wrong place | Packs opened | Cost |
|---|---|---|---|
| Trust the label, guess the rest | 16 | 0 | ₹54,500 |
| Trust the label, test the rest | 6.1 | 40 | ₹22,800 |
| Test every pack | 0 | 100 | ₹15,000 |
| **Score, test the unsure ones** | **1.1** | **30** | **₹6,700** |

- **A wrong label costs more than a missing one.** Everyone tests a pack without a label. The one with a wrong label goes straight through.
- **Cheap signs together do most of the work.** Voltage, weight in a litre, origin and label are each weak. A small model that reads all four leaves only 30 packs to open.
- **The gain depends on the test.** At ₹50 a test, the score saves only ₹2,000 against testing every pack.

![Voltage and weight of scooter packs, and the cost of each rule](assets/rules.png)

## How it works

- `src/lithium/model.py` makes trucks of packs from scooters, e-rickshaws and storage boxes. A quarter of the packs have dead cells that lower the voltage.
- The score is a logistic regression, learned from 60 other simulated trucks. It asks for a test when the likely mistake costs more than the test.
- `web/` runs the same model in the browser. A test checks that it matches Python.

```
pip install -e ".[dev]"
python -m lithium      # writes reports/, assets/rules.png and web/data.json
pytest -q
npm install && npm run build
```

## Limits

All packs and costs are made up (`config.yml`). I had no company data. In the simulation the model learns from packs like the ones it later sees, which is kinder than real life. Real packs can also be swollen, wet or still charged, so safety checks come first. A real trial would start with a table of the packs that were already opened: label, voltage, size, weight and what was inside.

A practice project by Harsh Paswan. Not connected to any company.

**[See all my projects](https://harshpaswanpro.github.io/)** in one room.
