# Frontier AI models, 2025-2026: score, cost and spending anchors

Two small tables compiled by hand on 8 December 2026, every row with its source URL. They hold the figures that the Medium-Blog study `second-mover-cost` sets beside Epoch AI's 2021-2025 price panel: how much Google's later Gemini models cost against the earlier ones, and the scale of the spending around them.

* `raw/model_observations.csv`: Artificial Analysis Intelligence Index score, cost per index task and token prices of Gemini 3 Pro Preview, 3 Flash Preview, 3.5 Flash, 4 Argon, 4 Carbon and 4 Neon, and of GPT-6 Astra, one row per model, index date and reasoning setting.
* `raw/anchors.csv`: scalar figures. Alphabet's capital expenditure for 2025, its 2026 guidance as given in February and in July 2026, Q3 2026 and the trailing twelve months; DeepSeek-V3's training run (2.788M H800 GPU hours, $5.576M at an assumed $2 an hour); Epoch AI's trend rates (price of fixed performance, the faster fall right after a new state of the art, pre-training compute efficiency, frontier training compute and training cost, shares of development cost); Gundlach et al.'s estimates for inference efficiency and frontier running prices; and Artificial Analysis coding-agent costs and scores of 18 November 2026.

## Things to know before using it

* Artificial Analysis revises its index. A score belongs to the index of the date in `index_as_of`, and scores from different dates are not comparable: Gemini 4 Carbon (high) scores 59 on 28 October and 60 on 18 November 2026 with no new model, and Gemini 4 Neon (xhigh) 61 on 18 November and 62 on 8 December.
* Two scores are implied by a gap that the source states, not printed: Gemini 3 Pro Preview (73, from "a 2-point drop" to Gemini 3 Flash's 71) and Carbon on 18 November (60, from Neon being "1 point ahead"). The note column says so.
* Costs per task are at standard prices unless the note says a launch discount applies. Launch discounts of 50% ran on Gemini 4 Argon and Carbon.
* Several of Alphabet's figures come from press and filing summaries (Reuters, Quartr), not from the filings themselves. The DeepSeek-V3 cost covers only the final training run; the report says it excludes prior research and ablation experiments.
* Epoch AI's rates are trend estimates with uncertainty, quoted at their central value.

Cite Artificial Analysis, Epoch AI, Alphabet, DeepSeek-AI and the other sources named per row.

First consumer: `Medium-Blog/second-mover-cost`.
