# LLM Categories (ACL)

Stimuli and code for a cloze-style evaluation of category knowledge in language
models. Each probe word (e.g. *dog*) is tested on two relationships:

- **superordinate** – the category the probe belongs to (*a dog is an animal*)
- **cohyponym** – another member of the same category (*a dog is like a cat*)

For every item the correct target is compared against an easy and a hard
distractor, using two measures:

- **sum logprob** – summed log-probability of the target tokens given the prompt
- **embed sim** – Pearson correlation between the probe and target embeddings

An item is scored correct when the target beats the distractor on that measure.

## Layout

```
data/ACL/     stimuli and the evaluation sets built from them (see data/ACL/README.md)
src/          pipeline scripts, in the order listed below
```

The scripts also create these folders when they run. `models/`, `tokenizer/`,
`results/` and `mem_analysis*/` are ignored by git because of their size.

```
models/  tokenizer/     local copy of GPT-2 built by build_model.py
results/<model>/        eval_results.jsonl, one folder per evaluated model
summary/                accuracy tables
mem_analysis_small/     fitted mixed-effects models (.nc) and their metadata
outputs/                contrasts, cell means and figures
```

## Setup

```bash
pip install -r requirements.txt
```

The model-building and evaluation scripts also need
[PsychAI](https://github.com/cracrazjf/PsychAI), which is not on PyPI. Install it
by following the instructions in that repository. Preparing the data,
summarising, fitting the statistical models and plotting do not need it.

## Pipeline

Run every script from the repository root; all paths are relative to it.

| Step | Command | Reads | Writes |
| --- | --- | --- | --- |
| 1. Build evaluation sets | `python src/prepare_dataset.py` | `data/ACL/LLM_Categories_stim.xlsx`, `data/ACL/stimuli_with_categories.jsonl` | `data/ACL/plain_eval_data/` |
| 2. Build GPT-2 | `python src/build_model.py` | GPT-2 weights from the Hugging Face Hub | a GPT-2 model folder and tokenizer, at the paths set in the script |
| 3. Evaluate a model | `python src/evaluate.py` | an evaluation set and a model | `results/<model>/eval_results.jsonl` |
| 4. Score accuracy | `python src/summarize.py` | `results/*/eval_results.jsonl`, the stimulus workbook | `summary/accuracy.csv`, `accuracy_melted.csv`, `accuracy_summary.csv` |
| 5. Fit mixed-effects models | `python src/run_mem.py` | `summary/accuracy_melted.csv` | `mem_analysis_small/*.nc`, `*.json` |
| 6. Contrasts and cell means | `python src/analyze.py --nc_embed <file.nc> --nc_lp <file.nc>` | `summary/accuracy_melted.csv`, the two fitted models | `outputs/*.csv` |
| 7. Figures | `python src/plot.py` | `outputs/analysis{1,2,3}_cell_means__*.csv` | `outputs/*.png` |

Things to know before running:

- **Step 1** only rebuilds `plain_eval_data/`. `stimuli_with_categories.jsonl`
  is produced by `create_raw_data()`, which is commented out in `main()`;
  uncomment it to regenerate that file from the workbook. To build the chat
  version, call `prepare_evaluation_data(eval_type="chat",
  output_dir="./data/ACL/chat_eval_data")`.
- **Steps 2 and 3** have model names, data paths and output paths set inside the
  script, and several of them point at the machine the experiments were run on
  (`/root/autodl-tmp/...`). Edit them for your setup. `evaluate.py` runs GPT-2
  on CPU by default (`evaluate_lm()`); call `evaluate_llm()` in `main()` for the
  larger models.
- **Step 6** runs the contrasts by default. The cell-means tables that
  `plot.py` reads come from `predict_average_mean()`, which is commented out in
  `main()`.
- **Step 7** reads cell-means files by their exact timestamped names; update the
  three filenames at the top of each plotting function to match your own run.
- `src/autodl_config.py` is an optional helper that points the Hugging Face and
  PyTorch caches at the AutoDL data disk and switches to the `hf-mirror.com`
  endpoint. Nothing imports it.

## Models

Each evaluated model has its own folder under `results/`. The analysis scripts
use these folder names:
`gpt2`, `gemma2_9b_base`, `mistral_7b_base`, `mistral_7b_instruct`,
`olmo3_7b_base`, `olmo3_7b_instruct`, `llama3.1_8b_base`,
`llama3.1_8b_instruct`, `qwen3_8b_base`, `qwen3_8b_instruct`.

## License

Code is released under the MIT License; see `LICENSE`.
