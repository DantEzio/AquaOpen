# AquaOpen

AquaOpen is a demonstration repository for open-source workflows in water-system research. It shows how sensitive urban drainage data, mechanistic model outputs, research code, and paper-derived methods can be transformed into shareable artifacts with help from large language models (LLMs).

```mermaid
flowchart LR
    A[AquaOpen] --> D[Data sharing] & C[Code sharing] & M[Collaborative modeling]
    D --> S1[S1 · Data desensitization] & S2[S2 · Synthetic data]
    C --> S3[S3 · Modularization] & S4[S4 · Paper to code] & S5[S5 · Documentation]
    M --> S6[S6 · Federated learning]
```

The repository is organized into six scenarios:

- **S1**: desensitize low-sensitivity monitoring data.
- **S2**: generate physically plausible synthetic SWMM time series.
- **S3**: convert a MATLAB PINN example into modular Python code.
- **S4**: run a paper-to-code pipeline for a physics-guided UDS surrogate model.
- **S5**: generate open-source documentation and inline comments for simulation code.
- **S6**: build a shareable federated-learning model from local industrial data.

## Repository Layout

```text
AquaOpen/
|-- S1/                       # Data desensitization
|   |-- S1.py
|   |-- data/
|   `-- results/
|-- S2/                       # SWMM-based synthetic data generation
|   |-- S2.py
|   |-- data/
|   `-- results/
|-- S3/                       # MATLAB PINN to modular Python
|   |-- S3.py
|   |-- data/
|   `-- results/
|-- S4/                       # Paper-to-code pipeline
|   |-- S4_P2C.py
|   |-- data/
|   `-- results_P2C/
|-- S5/                       # Documentation and annotation
|   |-- case1/                # Entry point: S5.py
|   `-- case2/                # Reserved placeholder
`-- S6/                       # Federated-learning example
    |-- federated_learning_example.py
    |-- federated_learning_example_v2.py
    |-- original_data.csv
    `-- federated_model*.pth
```

## Requirements

Python 3.10+ is recommended. The examples use the OpenAI-compatible DeepSeek API through the `openai` Python SDK. Replace the placeholder API key in the scripts before running LLM-driven workflows.

Common packages:

```bash
pip install openai pandas numpy matplotlib torch scikit-learn scipy pyyaml
```

Scenario-specific packages:

```bash
pip install pyswmm networkx
```

`pyswmm` is required for SWMM extraction and simulation workflows in S2 and S4. CUDA is optional, but useful for the PyTorch training examples in S3, S4, and S6.

## Notes on Reproducibility and Safety

- The scripts contain placeholder API keys (`sk-xxxxxxxx...`). Replace them locally before running LLM-driven workflows.
- Generated files already exist in the repository for most scenarios, so readers can inspect expected outputs without rerunning API calls.
- SWMM binary/model outputs (`.out`, `.rpt`), PyTorch checkpoints (`.pth`), PNG figures, PDF files, and pickle state files are included as artifacts.
- S1 and S2 demonstrate data release alternatives: anonymized aggregation for lower-sensitivity data and synthetic generation for more sensitive hydraulic time series.
- S4 demonstrates method-level open sourcing: when original industrial code cannot be released, the paper method can still be translated into an executable, inspectable research framework.
