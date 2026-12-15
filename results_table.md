| Version | Avg input tokens | Avg output tokens | Est. cost per 1,000 Qs (Rs) | Avg latency (s) | Good answers (/15) |
|---|---|---|---|---|---|
| Baseline (all 15) | 1007 | 39 | 36.92 | 1.04 | 13 |
| Mine (all 15, incl. skipped) | 216 | 28 | 12.36 | 1.61 | 12 |
| Mine (only 13 LLM calls) | 249 | 32 | 14.26 | 1.86 | - |

- Input tokens saved: 79% (average of all 15 questions)
- Estimated cost saved: 67%
- LLM skipped for 2 of 15 questions (order-status), 0 tokens for those
- Cost formula: (avg_input x 0.3 / 1M + avg_output x 2.5 / 1M) x 1000 x 92.22
- Price: Google AI Studio list price, USD to INR rate from Google, date 15 Dec 2026
- Free tier was used, so cost is an estimate, not a real bill
- Thinking tokens are not counted, so real cost may be slightly higher
- Bad answers (hand marked) Baseline: [5, 11], Mine: [5, 6, 11]
- Latency difference is within noise for 15 questions on the free tier
