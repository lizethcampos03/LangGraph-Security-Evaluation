# Model Configuration

All values are from frozen records in `source code/assets/retrieval/` and the experiment evidence; hashes are those checked by the workflow at start-up
(`multilingual_workflow.py:63-66`).

## Final production models (historical and integrated settings are identical)
| Role | Model ID | Provider routing | Reasoning | Max output tokens | Other |
|---|---|---|---|---|---|
| Mechanism discovery, detection, detection feedback | `deepseek/deepseek-v4.1-flash-1017` | `deepinfra/fp8` only, `allow_fallbacks: false`, `require_parameters: true`, `quantizations: [fp8]` | enabled, effort `xhigh` | 65536 | `response_format: json_object`, `stream: false` |
| Repair and repair feedback (condition R3) | same | same | same | 65536 | same |
| Embedding | OpenAI `text-embedding-3-large` | direct OpenAI API | — | — | 3072 dimensions |

Frozen records: detector `frozen_detector_selection.json` (SHA-256 `85e6e853…`), repair model `frozen_repair_model_selection.json` (`7340ccc2…`), repair architecture
`frozen_repair_architecture.json` (`3fc86c6a…`), retrieval `frozen_retrieval_configuration.json` (`f75d5383…`).
No fallback model is configured: `transport.chat` asserts that the response model equals the requested model and that the provider is DeepInfra.

## Model-selection candidates (not production models)
| Stage | Candidates | Settings (from `model_configurations.json` / records) |
|---|---|---|
| Detection (A0, A3) | DeepSeek V4.1 Flash; GLM-5.3 `z-ai/glm-5.3:batch` (Together); Qwen3.8 27B `qwen/qwen3.8-27b:batch` | DeepSeek synchronous; GLM and Qwen batch endpoints. A0 F1 GLM 86.02, DeepSeek 82.98, Qwen 76.92; A3 DeepSeek and GLM both 95.15 |
| Repair (R3) | DeepSeek, Qwen, GLM | frozen-suite validated successes 38 / 39 / 34; corrected-suite 42 / 41 / 36 (of 49) |
| Selection outcome | DeepSeek selected for detection and repair | detection: identical A3 effectiveness, higher first-attempt validity, lower cost; repair: corrected effectiveness, functionality, reliability, cost |
A `moonshotai/kimi-k3.1-pro:batch` entry exists in the A0 configuration file; it is not part of the manuscript comparison.

## Comparative baselines
- Adapted Gong et al.: `deepseek/deepseek-v4.1-flash-1017` with the same provider settings (`tools/Gong et al/README.md`). The Claude-based Gong baseline is superseded.
- Bandit 1.9.4 and CodeQL 2.27.4 are not LLMs.

## Fallback and variability
No provider fallback. Output is stochastic; provider availability, quantization routing and pricing can change, so exact outputs are not reproducible and
the pinned model ID may no longer be served. Costs reported in the manuscript are provider-reported LLM costs only.
