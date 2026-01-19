
import os
import sys
from evaluator.evaluate import PromptEvaluator

def main():
    base_dir = os.path.abspath(".")
    
    # Correct paths for the demo_prompt
    prompt_file = os.path.join(base_dir, "data", "prompts", "demo_prompt", "v1.json")
    eval_file = os.path.join(base_dir, "evaluator", "eval_demo_prompt.json")
    
    print(f"Checking prompt file: {prompt_file}")
    if not os.path.exists(prompt_file):
        print("PROMPT FILE NOT FOUND")
        return

    print(f"Checking eval file: {eval_file}")
    if not os.path.exists(eval_file):
        print("EVAL FILE NOT FOUND")
        return

    print("Starting evaluation...")
    evaluator = PromptEvaluator(prompt_file, eval_file)
    results = evaluator.evaluate()
    
    evaluator.print_summary(results)

if __name__ == "__main__":
    main()
