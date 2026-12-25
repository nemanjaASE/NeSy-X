---
title: 📚 Notebook Directory & Workflow
nav_order: 4
---

# 📚 Notebook Directory & Workflow

The notebooks in this directory live in three folders: `pipeline/` (the actual NeSy-X workflow, split into `preparation/` and `execution/` phases matching the framework's own two-phase design), `benchmarks/` (evaluation of individual stages on fixed datasets) and `demos/` (standalone visual aids that are not part of the framework's execution flow). Code used by more than one notebook lives in `shared/`.

## ⚙️ 1. `pipeline/preparation/` — Data Enrichment
These notebooks must be executed to "bake" the logic and weights into the Neo4j graph. Run these if you are not using a pre-configured database dump.

| Notebook | Purpose | Impact on Database |
|---|---|---|
| `preparation/01-calculate-weights.ipynb` | Calculates Information Content (IC) for each symptom based on disease frequency. | Adds `weight` property to `:Symptom` nodes. |
| `preparation/02-generate-embeddings.ipynb` | Generates high-dimensional vectors using the `multilingual-e5-large` model. | Adds `embedding` property to `:Symptom` nodes. |

## 🧪 2. `pipeline/execution/` — Layer Demonstrations (Individual Components)

![NeSy-X with uncertainty quantification](./assets/images/nesy-x-overview.svg)

The figure shows the research system implemented in the notebooks. The application's backend does not include the UQM yet.

These notebooks demonstrate each layer of the NeSy framework. They do not modify the database, and are numbered in the same order as the framework's Execution Phase steps. The notebooks process one case, from the patient's text in notebook 01 to the explanation in notebook 05, and pass their results on through `execution/results/`, so run them in order. Each notebook opens with a diagram of its input, processing and output.

- `execution/01-nlp-llm.ipynb` (Neural Layer)

  - **Focus**: Symptom extraction.

  - **Action**: Lets a local LLM read one patient text, lists the reported and the denied symptoms and saves them. The model and its instructions were chosen in `benchmarks/symptom-extraction/`.

- `execution/02-semantic-mapping.ipynb` (Neural Layer)

  - **Focus**: Mapping extracted symptoms to ontology concepts.

  - **Action**: Embeds symptoms with `multilingual-e5-large` and matches them against ontological symptom embeddings via cosine similarity. Saves the mapped symptoms for the next notebook.

- `execution/03-inference-and-scoring.ipynb` (Symbolic Layer)

  - **Focus**: Graph reasoning and ranking.

  - **Action**: Loads the symptoms mapped by `02-semantic-mapping.ipynb` and executes the IC-weighted, normalized scoring query against Neo4j to rank candidate diseases.

- `execution/04-uncertainty-quantification.ipynb` (Uncertainty Quantification Module)

  - **Focus**: How far the ranking can be trusted.

  - **Action**: Reads the mapping trace from `02-semantic-mapping.ipynb` and the inference result from `03-inference-and-scoring.ipynb` and assesses the case in four steps: *Check*, *Grade*, *Decide* and *Ask*. Saves a status (reliable, uncertain, cannot distinguish or insufficient evidence) with its reasons and follow-up questions. It does not change the ranking.

- `execution/05-xai-llm.ipynb` (Neural Layer)

  - **Focus**: Clinical transparency.

  - **Action**: Reads the uncertainty result from `04-uncertainty-quantification.ipynb` and the symptoms of the diseases it names, and lets an LLM turn them into plain text. The LLM does not change the disease, the status or the questions; the text is checked automatically and saved.

## 📊 3. `benchmarks/` — Stage Evaluation

Benchmarks evaluate one stage on a fixed dataset, independently of the single-case pipeline.

- `benchmarks/symptom-extraction/` — compares local language models on extracting present and denied symptoms, with a model selection set for choosing the model and the prompt and a separate final evaluation set.
- `benchmarks/semantic-mapping/` — compares embedding models and selects acceptance thresholds for symptom mapping.
- `benchmarks/disease-inference/` — evaluates disease ranking and the absent-symptom filter on a frozen snapshot of the graph, reporting ties and abstentions explicitly.
- `benchmarks/uqm/` — tests whether the UQM status separates correct from incorrect answers, on cases with a known answer, and selects the UQM thresholds on the development part.

## 🎨 4. `demos/` — Visual Aids

Standalone notebooks that support exploration and reporting but are not required to run the framework.

- `demos/embeddings-visualization.ipynb` — projects symptom embeddings into 2D (t-SNE + K-Means) for an interactive Plotly view of the vector space. Writes to `demos/results/`.
- `demos/embedding-similarity.ipynb` — visualizes the cosine similarity behind the semantic-mapping threshold: the angle between two term embeddings, and a PCA projection of related/unrelated terms around a shared anchor. Writes to `demos/results/`.

# ⚙️ Setting Up the Local Jupyter Kernel

This folder has its own dedicated environment — separate from `backend/`, managed with [`uv`](https://docs.astral.sh/uv/) via `notebooks/pyproject.toml` and `notebooks/uv.lock`, so every clone reproduces the same set of packages. `uv` also downloads Python 3.12 itself, so you don't need Python pre-installed.

## 🛠️ Option 1: Manual Setup (Step-by-Step)

**1. Navigate to the `notebooks/` directory:**

```
  cd NeSy-X/notebooks
```

**2. Install `uv`** (skip if already installed):

- **macOS / Linux:**
  ```bash
  curl -LsSf https://astral.sh/uv/install.sh | sh
  ```
- **Windows (PowerShell):**
  ```powershell
  powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
  ```

**3. Install dependencies:**

```bash
uv sync --extra dev
```

This creates a `.venv` in `notebooks/` and installs the exact versions pinned in `uv.lock` (including `nbstripout` and `nbconvert` from the `dev` extra).

**4. Install the Jupyter kernel:**

```bash
uv run python -m ipykernel install --user --name=nesy-notebooks --display-name="NeSy Notebooks (venv)"
```

**5. Select the Kernel in VS Code:**

1. Open any `.ipynb` file.
2. Click **Select Kernel** in the top-right corner.
3. Navigate to **Jupyter Kernel** ->  **NeSy Notebooks (venv)**.

{: .note }
If the kernel does not appear immediately, restart VS Code and try selecting the kernel again.

### Adding a new dependency

1. `uv add <package-name>` (or `uv add --optional dev <package-name>` for a dev-only tool). This installs it and updates `pyproject.toml` and `uv.lock` for you.
2. Commit both `pyproject.toml` and `uv.lock`.

## 🤖  Option 2: Automated Setup (One-Click Script)

We've included ready-to-run setup scripts in this folder — just double-click or run them to install everything automatically. They assume `uv` is already installed (step 2 above) and will tell you if it isn't.

---

### 🖥️ Windows

**Option A: Double-click (easiest)**

1. Find `setup.bat` in the `notebooks/` folder
2. Double-click it — it will automatically:
   - Install dependencies with `uv`
   - Register the Jupyter kernel
   - Show you next steps

**Option B: Run from terminal**

```
setup.bat
```

---

### 🍎 macOS

**Option A: Double-click (easiest)**

1. Find `setup.sh` in the `notebooks/` folder
2. Right-click → **Open With** → **Terminal**

**Option B: Run from terminal**

```bash
chmod +x setup.sh
./setup.sh
```

---

### 🐧 Linux

**Run from terminal:**

```bash
chmod +x setup.sh
./setup.sh
```

{: .note }
`chmod +x` is only needed once to make the script executable. On macOS and Linux, both platforms use the same `setup.sh` script.

---

💡 No need to edit or create anything — scripts are pre-configured for this project.

---

**⬅ Previous:** [🧬 Biomedical Ontologies and Graph Representation](./ontology.md) &nbsp;|&nbsp; **Next ➡:** [🦙 Ollama — Setup Guide](./ollama_setup.md)
