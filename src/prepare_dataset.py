import os
import json
import copy
import pandas as pd

def create_raw_data(path="./data/ACL/LLM_Categories_stim.xlsx"):
    df_dict = pd.read_excel(path, sheet_name=None)
    category_dict = dict(zip(df_dict["probes"]["instance"], df_dict["probes"]["category"]))

    raw_df = copy.deepcopy(df_dict["cohyponyms"])
    cohypo_cols = ["cohyp1", "cohyp2", "cohyp3", "cohyp4"]
    for i, c in enumerate(cohypo_cols, start=1):
        raw_df[f"category{i}"] = raw_df[c].map(category_dict)

    raw_df.to_json("./data/ACL/stimuli_with_categories.jsonl", orient="records", lines=True)

def prepare_evaluation_data(eval_type: str = "base", 
                            category_file: str = "./data/ACL/stimuli_with_categories.jsonl",
                            raw_file: str = "./data/ACL/LLM_Categories_stim.xlsx",
                            output_dir: str = "./data/ACL/plain_eval_data"):
    records = []
    with open(category_file, "r", encoding="utf-8") as f:
        for line in f:
            records.append(json.loads(line))

    df_dict = pd.read_excel(raw_file, sheet_name=None)
    probe_determiner_dict = dict(zip(df_dict["probes"]["instance"], df_dict["probes"]["probe_determiner"].fillna("")))
    category_determiner_dict = dict(zip(df_dict["categories"]["category"], df_dict["categories"]["category_determiner"].fillna("")))

    os.makedirs(output_dir, exist_ok=True)

    def superordinate():
        metaprompts = {"task specific": "Please complete the following sentence about the category label for the word that is provided. Respond as concisely as possible. ",
                       "neutral": "Please complete the following sentence in a natural and fluent way in English. Respond as concisely as possible. ",
                       "none": " "}

        prompt_templates = {
                "task specific 1": "{W} {X} is {Y}",
                "task specific 2": "{W} {X} is a kind of",
                "task specific 3": "{W} {X} is a type of",
                "task specific 4": "{W} {X} belongs to the category",
                "task specific 5": "{W} {X} is classified as {Y}",
                "control 1": "{X}",
                "control 2": "{X}:",
                "control 3": "{X} ->",
                "control 4": "{X} —",
                "control 5": "{X} and"
        }
        path = f"{output_dir}/superordinate.jsonl"
        conditions = ["category1", "category3", "category4"]
        with open(path, "w", encoding="utf-8") as f:
            for metaprompt_type, metaprompt in metaprompts.items():
                for prompt_type, prompt_template in prompt_templates.items():
                    for rec in records:
                        for i in range(len(conditions)):
                            probe = rec["probe"]
                            probe_determiner = probe_determiner_dict[probe]
                            category = rec[conditions[i]]
                            category_determiner = category_determiner_dict[category]

                            target = " " + category
                            if eval_type == "base":
                                input_text = prompt_template.format(W=probe_determiner, X=probe, Y=category_determiner).strip() + f"{target}."
                            else:
                                input_text = [
                                    {"role": "user", "content": metaprompt + prompt_template.format(W=probe_determiner, X=probe, Y=category_determiner).strip()},
                                    {"role": "assistant", "content": f"{target}."}
                                    ],

                            f.write(json.dumps({
                                "relationship": "superordinate",
                                "task": "cloze",
                                "condition": conditions[i],
                                "meta_prompt_type": metaprompt_type,
                                "prompt_type": prompt_type,
                                "input_text": metaprompt + input_text,
                                "probe": " " + probe,
                                "comparison": category,
                                "target": target,
                            }, ensure_ascii=False) + "\n")

    def cohyponym():
        metaprompts = {"task specific": "Please complete the following sentence about words and whether they belong to the same category. Respond as concisely as possible. ",
                       "neutral": "Please complete the following sentence in a natural and fluent way in English. Respond as concisely as possible. ",
                       "none": " "}

        prompt_templates = {
                "task specific 1": "{W} {X} is like {Y}",
                "task specific 2": "{W} {X} is similar to {Y}",
                "task specific 3": "Two words that belong to the same category are {X} and",
                "task specific 4": "Another word that belongs to the same category as {X} is",
                "task specific 5": "{X} is the same type of thing as",
                "control 1": "{X}",
                "control 2": "{X}:",
                "control 3": "{X} ->",
                "control 4": "{X} —",
                "control 5": "{X} and"
        }
        
        conditions = ["cohyp1", "cohyp2", "cohyp3", "cohyp4"]
        path = f"{output_dir}/cohyponym.jsonl"
        with open(path, "w", encoding="utf-8") as f:
            for metaprompt_type, metaprompt in metaprompts.items():
                for prompt_type, prompt_template in prompt_templates.items():
                    for rec in records:
                        for i in range(len(conditions)):
                            probe = rec["probe"]
                            probe_determiner = probe_determiner_dict[probe]
                            cohypo = rec[conditions[i]]
                            cohyp_determiner = probe_determiner_dict[cohypo]

                            target = " " + cohypo
                            if eval_type == "base":
                                input_text = prompt_template.format(W=probe_determiner, X=probe, Y=cohyp_determiner).strip() + f"{target}."
                            else:
                                input_text = [
                                    {"role": "user", "content": metaprompt + prompt_template.format(W=probe_determiner, X=probe, Y=cohyp_determiner).strip()},
                                    {"role": "assistant", "content": f"{target}."}
                                    ],

                            f.write(json.dumps({
                                "relationship": "cohyponym",
                                "task": "cloze",
                                "condition": conditions[i],
                                "meta_prompt_type": metaprompt_type,
                                "prompt_type": prompt_type,
                                "input_text": metaprompt + input_text,
                                "probe": " " + probe,
                                "comparison": cohypo,
                                "target": target,
                            }, ensure_ascii=False) + "\n")
    
    superordinate()
    cohyponym()

def main():
    # create_raw_data()
    prepare_evaluation_data(eval_type="base",
                            category_file="./data/ACL/stimuli_with_categories.jsonl",
                            raw_file="./data/ACL/LLM_Categories_stim.xlsx",
                            output_dir="./data/ACL/plain_eval_data")

if __name__ == "__main__":
    main()
