# Epoch AI price and benchmark panel of language models (llm-benchmark-efficiency)

The data behind Epoch AI's data insight [LLM inference prices have fallen rapidly but unequally across tasks](https://epoch.ai/data-insights/llm-inference-price-trends) (March 2025): one row per model and price, with the date the price applied, the blended price in US dollars per million tokens, and scores on MMLU, GPQA Diamond, HumanEval, MATH-500, Chatbot Arena Elo and MATH level 5. The byte source pinned here is Epoch's repository [epoch-research/llm-benchmark-efficiency](https://github.com/epoch-research/llm-benchmark-efficiency).

## Pinned identity

| Field | Value |
| --- | --- |
| Repository | `epoch-research/llm-benchmark-efficiency` |
| Commit | `34b923314338360d1b1bbed6ec30d9299e54fdae` (13 March 2025) |
| `data/aa_data_with_math5.csv` | 2,784 bytes, SHA-256 `323cda04c6711662f24ce11a12a3b26c4529df12da701f35765e68f0bc608899` |
| `data/epoch_ai_price_data_not_in_aa_with_benchmarks.csv` | 1,855 bytes, SHA-256 `e3164f4ec72f8ec7a995c998251729b8e4f4630ec989197f7559d26ca9771f76` |

## Licence

The repository has no licence file, and most scores and prices come from Artificial Analysis. No bytes are mirrored in this registry. Cite Epoch AI and Artificial Analysis.

## Coverage notes

The first file has 38 models released between March 2023 and February 2025. The second has 35 rows collected by Epoch AI from November 2021; some of its dates are when a price was observed, later than the model's release (Claude 2, Gemini 1.0 Pro, Llama 2 and Cohere's models among them). Epoch's notebook concatenates the two files and treats every date as a date of availability. HumanEval has implausible values for Llama-3-Instruct-70B (18) and Gemini-1.5-Flash-8B (12).

## Consumers

- `medium-blog/second-mover-cost`: `DiogoRibeiro7/Medium-Blog`, folder `second-mover-cost`, fetched and checked by `fetch.py`.
