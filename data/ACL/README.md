# ACL data

Files the scripts expect in this folder:

| File | What it is | Made by |
| --- | --- | --- |
| `LLM_Categories_stim.xlsx` | Source stimuli. Sheets: `probes` (`instance`, `category`, `probe_determiner`), `categories` (`category`, `category_determiner`), `cohyponyms` (`probe`, `cohyp1`–`cohyp4`). | source file |
| `stimuli_with_categories.jsonl` | One row per probe with its four cohyponyms and their categories (`category1`–`category4`). | `create_raw_data()` in `src/prepare_dataset.py` |
| `plain_eval_data/superordinate.jsonl`, `plain_eval_data/cohyponym.jsonl` | Plain-text cloze items: every probe × condition × prompt template × metaprompt. | `prepare_evaluation_data(eval_type="base")` |
| `chat_eval_data/` | The same items as chat messages (a user turn with the prompt and an assistant turn with the target), for instruction-tuned models. | `prepare_evaluation_data(eval_type="chat", output_dir="./data/ACL/chat_eval_data")` |

Each evaluation row has `relationship`, `condition`, `meta_prompt_type`,
`prompt_type`, `input_text`, `probe`, `comparison` and `target`.

Conditions are scored in pairs by `src/summarize.py`: the first item
(`cohyp1` / `category1`) is the target, the third is the hard distractor and
the fourth is the easy one.
