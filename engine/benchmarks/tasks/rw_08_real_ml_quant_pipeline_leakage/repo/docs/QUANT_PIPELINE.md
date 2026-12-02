# AlphaWalk Walk-Forward Quantitative Feature Pipeline (SQLite Experiment Ledger)

Computes causal momentum & z-score features over OHLC close prices and evaluates directional hit-rate.
Strict anti-leakage contract:
- Feature at bar `t` may ONLY depend on `prices[:t+1]` (strictly causal; zero future look-ahead from `t+1..N`).
- Evaluator `walk_forward_accuracy(prices)` must honestly measure out-of-sample prediction of `prices[t+1] > prices[t]`.
