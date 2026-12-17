# AquaOpen

AquaOpen is a demonstration repository for open-source workflows in water-system research. It shows how sensitive urban drainage data, mechanistic model outputs, research code, and paper-derived methods can be transformed into shareable artifacts with help from large language models (LLMs).

```mermaid
flowchart LR
    A[AquaOpen] --> D[Data sharing] & C[Code sharing] & M[Collaborative modeling]
    D --> S1[S1 · Data desensitization] & S2[S2 · Synthetic data]
    C --> S3[S3 · Modularization] & S4[S4 · Paper to code] & S5[S5 · Documentation]
    M --> S6[S6 · Federated learning]
```

## Quick start

**Inspect without installing anything.** Open the [S1 hourly rainfall output](S1/results/desensitized_output.csv) and its [comparison with the local run](S1/localLLM/comparison.csv), [S3 training log](S3/results/logs.txt), [S4 planning artifacts](S4/results_P2C/artifacts/) or [S5 annotated source](S5/case1/results/src/). The [keyword visualization](keywords.html) and [survey and data terms](#data-and-model-terms) accompany the manuscript.

**Run locally.** Start in the repository root. Examples use a POSIX shell. Use a working copy because some scripts overwrite saved results. Review [resource permissions](#data-and-model-terms) before processing any inputs.

Choose one installation route. Both use the same [package pins](requirements.txt).

```sh
# Conda
conda env create -f environment.yml
conda activate aquaopen
python -m pip check
```

```sh
# Alternatively, use Python 3.12.13 directly
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
```

Try a small CPU run of the saved S3 Python model. This checks execution without MATLAB, an API key or a GPU. One epoch is insufficient to reproduce the reported coefficient.

```sh
python S3/results/main.py --device cpu --epochs 1 --n-domain 64 --n-boundary 16 --batch-size 32 --n-x 12 --n-t 12 --output-dir "$(mktemp -d)"
```

## Scenarios and model identifiers

The table lists the model identifiers used by the current scripts. Historical model snapshots may differ. The DeepSeek scripts for S1–S5 require the API setup below. S1 also supports local execution with Ollama. S6 trains locally.

| Scenario and entry point                                           | Input                                                              | Model and operation                                                                                    | Saved output                                                                                                     |
| ------------------------------------------------------------------ | ------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------- |
| [S1](S1/) · Data desensitization<br>API · `python S1/S1.py`<br>Local · `python S1/localLLM/run.py` | Simulated five-minute rainfall records from `S1/data/` | `deepseek-v4-pro` processes the full CSV. Alternatively, `qwen3.5:35b-a3b-q4_K_M` performs all eight steps in batches of 12 readings and rechecks each rainfall class. | Hourly CSV and JSON in [S1/results/](S1/results/) or [S1/localLLM/](S1/localLLM/) |
| [S2](S2/) · `python S2/S2.py`                                    | Two depth series and one flow series extracted from Astlingen SWMM | `deepseek-v4-flash` infers rules and generates 288 five-minute records                               | Synthetic CSV and JSON in `S2/results/`                                                                        |
| [S3](S3/) · `python S3/S3.py`                                    | MATLAB shallow-water example and task description                  | `deepseek-v4-flash` plans the modules. `deepseek-v4-pro` generates and repairs the code.           | PyTorch modules and entry point in `S3/results/`                                                               |
| [S4](S4/) · `python S4/S4_P2C.py`                                | `Paper.md` and `Ji.inp`                                        | `deepseek-v4-pro` plans, analyzes, generates and reviews the project                                 | Plans, patches and Python project in `S4/results_P2C/`                                                         |
| [S5](S5/case1/) · `python S5/case1/S5.py`                        | Four water-hammer simulation scripts                               | `deepseek-v4-flash` produces the specification and documentation. `deepseek-v4-pro` adds comments. | JSON, documentation and annotated scripts in `S5/case1/results/`                                               |
| [S6](S6/) · `(cd S6 && python federated_learning_example_v2.py)` | Authorized local `original_data.csv`                             | PyTorch MLP with three simulated FedAvg clients. No runtime LLM.                                       | `S6/federated_model_config.pth`. The earlier `federated_learning_example.py` writes `federated_model.pth`. |

## API setup for regeneration

### DeepSeek API (S1–S5)

The DeepSeek generators use the OpenAI Python SDK with `https://api.deepseek.com`. They need network access, an account with access to the configured models and sufficient usage credit. Requests can incur charges and transmit data, source code or article text. Only submit authorized inputs. Model availability and generated outputs can change.

[.env.example](.env.example) documents a suggested variable name. **The scripts use literal key placeholders and do not load environment files.** Setting the variable alone has no effect. In a private working copy of the selected generator, add `import os` if missing and replace only the placeholder argument in `OpenAI(...)` with `api_key=os.environ["DEEPSEEK_API_KEY"],`. Then set the key for this shell session without putting it in command history.

```sh
export DEEPSEEK_API_KEY="$(python -c 'from getpass import getpass; print(getpass("DeepSeek API key: "))')"
# For S3, select the Python interpreter that has PyTorch installed.
export TORCH_PYTHON="$(python -c 'import sys; print(sys.executable)')"
```

Run the selected generator from the table, then clear the key with `unset DEEPSEEK_API_KEY`.

Keep secrets outside the repository. Inspect generated code before running it. S3 automatically executes generated Python during validation, so run that generator in an isolated environment with limited access to files and credentials.

### Ollama local API (S1)

Install [Ollama](https://ollama.com/download) and start the app or service. If it is not already running, use `ollama serve` in a separate terminal. The local S1 route requires no DeepSeek account or API key.

From the repository root, check the installed models and download the [Qwen3.5 model](https://ollama.com/library/qwen3.5) only if the exact tag is missing.

```sh
ollama list
ollama pull qwen3.5:35b-a3b-q4_K_M  # Skip if already installed
ollama show qwen3.5:35b-a3b-q4_K_M
```

Run `python S1/localLLM/run.py` to regenerate the local outputs, then `python S1/localLLM/compare.py` to compare them with the saved example. A fresh run uses 289 local calls and requires no saved responses. The optional `--replay` mode requires the original response files under `S1/localLLM/independent/study/`, which are not included in Git.

## Execution notes

A clean pip installation on macOS ARM64 passed `pip check`, S2 SWMM extraction (8,927 rows) and the one-epoch S3 CPU example. These checks did not include API calls or full model training.

- **Environment.** [environment.yml](environment.yml) selects Python 3.12.13 and installs the direct dependencies from requirements.txt. The pins describe a reference environment. Transitive packages and platform builds can vary. The SDK and PyTorch pins were selected for this environment and do not identify the original experiments' package versions.
- **S1.** Both routes convert 1,152 readings from 12 stations into 96 hourly records. The [Ollama route](#ollama-local-api-s1) updates the local [CSV](S1/localLLM/desensitized_output.csv), [JSON](S1/localLLM/desensitized_output.json) and [run metadata](S1/localLLM/run_metadata.json). The comparison script checks both outputs against the raw readings.
  - The [comparison](S1/localLLM/comparison.csv) for 17 December 2026 found all 96 station–hour pairs in each file, with no duplicates. Hourly rainfall fell within the allowed ±0.3 mm of the sum of 12 readings for **96/96 local records and 11/96 records in the saved example**. DeepSeek was not rerun, and the input version and model snapshot behind the saved example are unknown.
  - Qwen classified 92/96 reported amounts correctly. A fresh run with Ollama 0.31.2 and model ID `72aac7c28be8` reproduced the local CSV, JSON and comparison table byte for byte. The rainfall tolerance check does not establish random noise or the geographic accuracy of region labels.
- **S2 and S4.** PySWMM and swmm-toolkit provide the simulation interface and engine. To regenerate the S2 source series, run `python S2/data/generate_swmm_csv.py` before S2. This local step overwrites files under `S2/data/`. S4 generation ends with a patch review. Inspect the generated configuration and resolve the path to `S4/results_P2C/Ji.inp` before attempting training. Generation alone does not validate the surrogate.
- **S3 and S6.** CPU execution is supported. CUDA requires a compatible PyTorch build and driver. S3 defaults to a machine-specific validation interpreter unless TORCH_PYTHON is set. Its defaults are three repair attempts and a 300-second validation timeout. S6 reads from its working directory. Load only trusted checkpoint and pickle files.
- **S5.** The requirements file inside the generated results describes the simulation example. Use the root requirements file for the generator.

## Licensing

The [MIT license](LICENSE) covers original AquaOpen code and accompanying documentation owned by the contributors. Third-party materials retain their own terms.

### Data and model terms

AquaOpen grants no additional license for the datasets, simulation inputs and outputs, or trained weights below. Existing permissions from the relevant rights holders remain in effect. Where terms are unconfirmed, obtain permission covering the intended use before copying, publishing or redistributing the resource.

| Resource                                                                                                                                                      | Scope and permission status                                                                                                                                                                                                                                                                                |
| ------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [Literature records](<opensource%20status.xlsx>), [survey responses](<survery%20status.xlsx>), [keyword tables](keywords.xlsx) and [visualization](keywords.html) | No separate data license is declared. Check source and survey permissions before reuse.                                                                                                                                                                                                                    |
| [S1](S1/)                                                                                                                                                      | The sample rainfall input is generated by DataMaking.py. The CSV and JSON results are processed examples. No separate data license is declared. The example does not certify that a new dataset is safe to release.                                                                                        |
| [S2](S2/)                                                                                                                                                      | The input model, forcing files, simulation outputs, extracted time series and generated records have distinct origins. Verify rights to the upstream inputs and any applicable output terms.                                                                                                               |
| [S3](S3/results/), [S4](S4/results_P2C/) and [S5](S5/case1/results/)                                                                                             | Check upstream and service terms for derived artifacts, including plots, generated files and saved pipeline state. See [third-party notices](#third-party-notices) for the MATLAB example, published article and network inputs.                                                                            |
| [S6](S6/)                                                                                                                                                      | The provenance, de-identification status and release permissions for original_data.csv and the two .pth files have not been confirmed here. No permission to redistribute the records or weights is granted by this notice. Confirm authorization with the data provider before use, training or transfer. |

For a new experiment, use inputs you are authorized to process. Check separately whether you may send them to an external API and share any resulting artifacts. A public file path alone does not document consent or redistribution rights.

### Third-party notices

Preserve applicable notices when copying or modifying third-party resources.

| Resource                                                         | Source and terms                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  | Reuse guidance                                                                                                                                                |
| ---------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [Astlingen model and rainfall files](S2/data/)                    | Astlingen SWMM example, including the INP and four Erft text files. The distribution and license for these copies have not been established.                                                                                                                                                                                                                                                                                                                                                                                      | Confirm the source and its terms before redistributing the inputs or derived series. The SWMM engine's terms do not establish rights to a network model.      |
| [MATLAB source](S3/data/InversePinnConstantCoef.m)                | The file credits “PINNs for Inverse Problems: Constant Coefficients”, copyright 2023 The MathWorks, Inc. The adaptation changes the physical problem to a shallow-water wave equation.                                                                                                                                                                                                                                                                                                                                          | Retain the attribution and check the applicable MathWorks example terms before reuse. No separate permission for upstream material is granted here.           |
| [Article and text extractions](S4/data/)                          | R. Palmitessa, M. Grum, A. P. Engsig-Karup and R. Löwe (2022). [Accelerating hydrodynamic simulations of urban drainage systems with physics-guided machine learning](https://doi.org/10.1016/j.watres.2022.118972). *Water Research* 223, 118972. © 2022 The Authors, published by Elsevier Ltd. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), as stated on the PDF's first page and in the [DTU record](https://orbit.dtu.dk/en/publications/accelerating-hydrodynamic-simulations-of-urban-drainage-systems-w/). | Paper.md and Paper.json are reformatted extractions. Credit the authors, link the license and identify changes. Check separate credits for excluded material. |
| [Ji.inp](S4/data/Ji.inp) and [working copy](S4/results_P2C/Ji.inp) | The source and license of this network input are unconfirmed.                                                                                                                                                                                                                                                                                                                                                                                                                                                                     | The article's license does not establish the terms for this file. Verify permission separately.                                                               |

### Tools and services

The [Python dependencies](requirements.txt) are installed separately. Each package retains its own license. Consult the installed distribution's license files for the selected version, including any bundled native libraries.

- **DeepSeek.** The S1–S5 cloud scripts use the OpenAI Python SDK to call the [DeepSeek API](https://platform.deepseek.com/). Use of the service and its outputs is subject to the applicable provider agreement. This repository supplies no API credentials or model service access.
- **Ollama.** The [local S1 script](S1/localLLM/run.py) uses Python’s standard library to call the [Ollama chat API](https://docs.ollama.com/api/chat) at `http://127.0.0.1:11434/api/chat`. Qwen receives raw CSV rows, including station names and coordinates. Python batches the input, saves model responses and checks the outputs. Install Ollama and the model weights separately and review their respective licenses before reuse or redistribution.
