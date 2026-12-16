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

**Inspect without installing anything.** Open the [S1 output](S1/results/desensitized_output.csv), [S3 training log](S3/results/logs.txt), [S4 planning artifacts](S4/results_P2C/artifacts/) or [S5 annotated source](S5/case1/results/src/). The [keyword visualization](keywords.html) and [survey and data terms](#data-and-model-terms) accompany the manuscript.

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

These are the identifiers passed to the API by the current scripts. They do not establish the provider's historical model snapshot. The commands for S1–S5 require the API setup below. S6 trains locally.

| Scenario and entry point                                           | Input                                                              | Model and operation                                                                                    | Saved output                                                                                                     |
| ------------------------------------------------------------------ | ------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------- |
| [S1](S1/) · `python S1/S1.py`                                    | Simulated rainfall records from `S1/data/`                       | `deepseek-v4-pro` aggregates and masks fields                                                        | Hourly CSV and JSON in `S1/results/`                                                                           |
| [S2](S2/) · `python S2/S2.py`                                    | Two depth series and one flow series extracted from Astlingen SWMM | `deepseek-v4-flash` infers rules and generates 288 five-minute records                               | Synthetic CSV and JSON in `S2/results/`                                                                        |
| [S3](S3/) · `python S3/S3.py`                                    | MATLAB shallow-water example and task description                  | `deepseek-v4-flash` plans the modules. `deepseek-v4-pro` generates and repairs the code.           | PyTorch modules and entry point in `S3/results/`                                                               |
| [S4](S4/) · `python S4/S4_P2C.py`                                | `Paper.md` and `Ji.inp`                                        | `deepseek-v4-pro` plans, analyzes, generates and reviews the project                                 | Plans, patches and Python project in `S4/results_P2C/`                                                         |
| [S5](S5/case1/) · `python S5/case1/S5.py`                        | Four water-hammer simulation scripts                               | `deepseek-v4-flash` produces the specification and documentation. `deepseek-v4-pro` adds comments. | JSON, documentation and annotated scripts in `S5/case1/results/`                                               |
| [S6](S6/) · `(cd S6 && python federated_learning_example_v2.py)` | Authorized local `original_data.csv`                             | PyTorch MLP with three simulated FedAvg clients. No runtime LLM.                                       | `S6/federated_model_config.pth`. The earlier `federated_learning_example.py` writes `federated_model.pth`. |

## API setup for regeneration

The generators use the OpenAI Python SDK with `https://api.deepseek.com`. They need network access, an account with access to the configured models and sufficient usage credit. Requests can incur charges and transmit data, source code or article text. Only submit authorized inputs. Model availability and generated outputs can change.

[.env.example](.env.example) documents a suggested variable name. **The scripts use literal key placeholders and do not load environment files.** Setting the variable alone has no effect. In a private working copy of the selected generator, add `import os` if missing and replace only the placeholder argument in `OpenAI(...)` with `api_key=os.environ["DEEPSEEK_API_KEY"],`. Then set the key for this shell session without putting it in command history.

```sh
export DEEPSEEK_API_KEY="$(python -c 'from getpass import getpass; print(getpass("DeepSeek API key: "))')"
# For S3, select the Python interpreter that has PyTorch installed.
export TORCH_PYTHON="$(python -c 'import sys; print(sys.executable)')"
```

Run the selected generator from the table, then clear the key with `unset DEEPSEEK_API_KEY`.

Keep secrets outside the repository. Inspect generated code before running it. S3 automatically executes generated Python during validation, so run that generator in an isolated environment with limited access to files and credentials.

## Execution notes

A clean pip installation on macOS ARM64 passed `pip check`, S2 SWMM extraction (8,927 rows) and the one-epoch S3 CPU example. These checks did not include API calls or full model training.

- **Environment.** [environment.yml](environment.yml) selects Python 3.12.13 and installs the direct dependencies from requirements.txt. The pins describe a reference environment. Transitive packages and platform builds can vary. The SDK and PyTorch pins were selected for this environment and do not identify the original experiments' package versions.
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

The [Python dependencies](requirements.txt) are installed separately. Each package retains its own license. Consult the installed distribution's license files for the selected version, including any bundled native libraries. The OpenAI Python SDK is the client library. S1–S5 send requests to the [DeepSeek API](https://platform.deepseek.com/). Use of the service and its outputs is subject to the applicable provider agreement. This repository supplies no API credentials or model service access.
