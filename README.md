# LangGraph Security Evaluation

This private research repository contains the
finalized evaluation artifacts for the LangGraph-based
vulnerability detection and repair research.

## Repository Structure

| Directory | Contents |
|---|---|
| configurations/ | Experimental and methodological configurations |
| datasets/ | Finalized calibration and held-out datasets |
| experiments/ | Experimental methodology and offline verification |
| notebooks/ | Primary paper reproduction notebook |
| results/ | Historical evaluation evidence and publication tables |

## Evaluation Datasets

- Calibration: 53 pairs, 106 implementations, 39 CWEs.
- Held-out: 90 pairs, 180 implementations, 65 CWEs.
- Held-out languages: Python, Go, and TypeScript.

## Reproducing the Paper Results

Open [paper_reproduction.ipynb](notebooks/paper_reproduction.ipynb)
in Jupyter or Google Colab and execute all cells.

For Colab, first make the private repository available
in the session by uploading and extracting its ZIP file.

The notebook presents archived paper tables and executes
offline metric verification. No external LLM calls,
API credentials, or live workflow execution are required.

Alternatively, from the repository root:

    python3 experiments/verify_offline.py --repo-root .

## Evaluation Scope

The repository supports offline recalculation of
reported metrics from preserved historical evidence.

The complete workflow implementation is maintained
separately. Scientific and reproducibility limitations
are documented within the reproduction notebook.

Where documented corrections exist, the publication
view takes precedence over the original manuscript tables.
