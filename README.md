# LangGraph Security Evaluation

## Overview

This repository contains the experimental results,
methodological configurations, evaluation evidence,
and offline reproducibility utilities associated
with our research on LLM-based vulnerability
detection and repair using a LangGraph workflow.

The repository supports independent recalculation
of reported experimental metrics from preserved
historical evaluation records.

## Repository Structure

- configurations/: Experimental methodology,
  model configurations, retrieval configurations,
  and validation documentation.
- results/final_results/evidence/: Historical
  evaluation records supporting metric calculations.
- results/final_results/manuscript_tables/:
  Preserved original manuscript result tables.
- results/publication_view/: Corrected publication
  tables and documented reconciliation decisions.
- reproducibility/: Offline verification utilities,
  evaluation registry, and verification reports.

## Evaluation Datasets

The research uses:

- SecurityEval calibration dataset:
  53 pairs, 106 implementations, 39 CWEs.
- MoreFixes-based held-out dataset:
  90 pairs, 180 implementations, 65 CWEs.
  Python, Go, and TypeScript are equally represented.

Full benchmark source datasets are not included
in this release. Dataset redistribution permissions
have not been established.

The included historical evaluation records support
offline metric recalculation without downloading
the original benchmark source files.

## Reproducing the Results

Requirements: Python 3.

From the repository root, run:

    python3 reproducibility/scripts/verify_offline.py --dry-run

Then execute:

    python3 reproducibility/scripts/verify_offline.py

On Windows, python may be used instead of python3.

The verification utility checks recorded experimental
results and recalculates supported evaluation metrics.

No API credentials, LLM calls, Docker containers,
embedding generation, or live workflow execution
are required.

## Verification Results

The curated evaluation repository was verified with:

- PASS: 76
- FAIL: 0
- PARTIAL: 1
- NOT_APPLICABLE: 1

## Evidence Preservation

Historical evaluation records are retained where
required for offline verification.

Raw model-response records used for cost calculations
have been reduced to their relevant cost metadata.

The evaluation registry is a projection of the
original validation registry.

The complete workflow implementation and original
historical artifacts are maintained separately.

## Interpretation and Limitations

This repository supports offline results
reproducibility, not independent execution of the
original experimental workflow.

See REPRODUCIBILITY_LIMITATIONS.md for details.

The corrected publication view takes precedence
where documented corrections differ from the
preserved original manuscript tables.
