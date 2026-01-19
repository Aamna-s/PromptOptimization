
import os
import json
from typing import List, Dict, Any
from cerebras.cloud.sdk import Cerebras
from dotenv import load_dotenv

load_dotenv()

class PromptOptimizer:
    """
    Optimizes prompt templates using feedback from evaluation results.
    """
    def __init__(self):
        self.client = Cerebras(api_key=os.getenv('CEREBRAS_API_KEY'))

    def optimize(self, current_template: str, output_schema: Dict, failed_cases: List[Dict]) -> str:
        """
        Generates an improved prompt template based on failures.
        
        Args:
            current_template: The current prompt template string.
            output_schema: The expected JSON output schema.
            failed_cases: List of dicts containing {input, expected, actual, error_analysis}.
            
        Returns:
            New improved prompt template string.
        """
        
        # 1. Format failed cases for the Meta-Prompt
        failures_str = ""
        for i, case in enumerate(failed_cases[:5]): # Limit to top 5 failures to fit context
            failures_str += f"""
--- FAILURE CASE {i+1} ---
INPUT: "{case.get('input')}"
EXPECTED OUTPUT: {json.dumps(case.get('expected'))}
ACTUAL OUTPUT: {json.dumps(case.get('actual'))}
"""

        # 2. Construct the Meta-Prompt (Opro-style)
        meta_prompt = f"""
You are an expert Prompt Engineer. 
Your goal is to rewrite a given PROMPT TEMPLATE to fix specific failure cases where the AI failed to produce the expected output.

--- CURRENT PROMPT TEMPLATE ---
{current_template}

--- OUTPUT SCHEMA (MUST BE PRESERVED) ---
{json.dumps(output_schema, indent=2)}

--- FAILED EXAMPLES ---
The current prompt failed on these inputs:
{failures_str}

--- INSTRUCTIONS ---
1. Analyze why the current prompt failed on the examples above (e.g., missed nuance, wrong format, hallucination).
2. Rewrite the PROMPT TEMPLATE to handle these cases correctly.
3. The new prompt MUST still generate data matching the OUTPUT SCHEMA.
4. Do NOT change the variable `{{input}}` placeholder. It must remain in the template.
5. Return ONLY the new prompt template text. Do not return Markdown or explanations.
"""

        # 3. Call LLM
        try:
            response = self.client.chat.completions.create(
                model="qwen-3-235b-a22b-instruct-2507", # Stronger model for reasoning
                messages=[
                    {"role": "system", "content": "You are a specialized optimization assistant. Return only the rewritten prompt template."},
                    {"role": "user", "content": meta_prompt}
                ],
                temperature=0.7,
            )
            
            new_template = response.choices[0].message.content.strip()
            
            # Cleanup potential markdown wrapping
            if new_template.startswith("```"):
                lines = new_template.split('\n')
                if lines[0].startswith("```"):
                    lines = lines[1:]
                if lines[-1].startswith("```"):
                    lines = lines[:-1]
                new_template = "\n".join(lines)
                
            return new_template.strip()
            
        except Exception as e:
            print(f"Optimization failed: {e}")
            raise e
