import json
import os
from datetime import datetime
from typing import Dict, List, Any
from cerebras.cloud.sdk import Cerebras
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class PromptEvaluator:
    """Evaluates prompt performance against test cases"""
    
    def __init__(self, prompt_file: str, eval_file: str):
        """
        Initialize the evaluator
        
        Args:
            prompt_file: Path to the prompt JSON file
            eval_file: Path to the evaluation test cases JSON file
        """
        self.prompt_file = prompt_file
        self.eval_file = eval_file
        self.prompt_data = self._load_json(prompt_file)
        self.test_cases = self._load_json(eval_file)
        
        # Initialize Cerebras client
        self.client = Cerebras(api_key=os.getenv('CEREBRAS_API_KEY'))
        
    def _load_json(self, filepath: str) -> Any:
        """Load JSON file"""
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def _save_json(self, data: Any, filepath: str):
        """Save data to JSON file"""
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def _render_prompt(self, template: str, input_text: str) -> str:
        """Render prompt template with input"""
        return template.replace('{{input}}', input_text)
    
    def _call_llm(self, prompt: str) -> Dict:
        """
        Call LLM with the prompt using Cerebras
        
        Args:
            prompt: The rendered prompt text
            
        Returns:
            Parsed JSON response from LLM
        """
        try:
            # Prepare schema string
            schema_str = json.dumps(self.prompt_data.get('output_schema', {}), indent=2)
            
            system_prompt = f"You are a helpful assistant that extracts structured data. Return the output in valid JSON matching this schema:\n{schema_str}"

            response = self.client.chat.completions.create(
                model="qwen-3-235b-a22b-instruct-2507",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=500
            )
            
            content = response.choices[0].message.content.strip()
            
            # Try to parse JSON from response
            # Sometimes LLM wraps JSON in markdown code blocks
            if content.startswith('```'):
                content = content.split('```')[1]
                if content.startswith('json'):
                    content = content[4:]
                content = content.strip()
            
            return json.loads(content)
            
        except json.JSONDecodeError as e:
            print(f"JSON decode error: {e}")
            print(f"Response content: {content}")
            return {"error": "Invalid JSON response"}
        except Exception as e:
            print(f"LLM call error: {e}")
            return {"error": str(e)}
    

    def _log_debug(self, msg: str):
        with open("debug_log.txt", "a", encoding="utf-8") as f:
            f.write(msg + "\n")

    def _compare_outputs(self, actual: Dict, expected: Dict) -> Dict:
        """
        Compare actual output with expected output
        """
        self._log_debug(f"DEBUG COMPARE: Actual={actual} vs Expected={expected}")
        
        result = {
            "match": True,
            "field_scores": {},
            "missing_fields": [],
            "extra_fields": [],
            "incorrect_values": []
        }
        
        # Check for missing fields
        for key in expected.keys():
            if key not in actual:
                result["missing_fields"].append(key)
                result["match"] = False
                result["field_scores"][key] = 0.0
                self._log_debug(f"MISSING FIELD: {key}")
            else:
                # Compare values
                expected_val = expected[key]
                actual_val = actual[key]
                
                self._log_debug(f"Checking field '{key}': ExpType={type(expected_val)} ActType={type(actual_val)}")
                self._log_debug(f"ExpValue='{expected_val}' ActValue='{actual_val}'")

                # Case 1: Lists (Order-independent check)
                if isinstance(expected_val, list) and isinstance(actual_val, list):
                    exp_set = {str(x).lower().strip() for x in expected_val}
                    act_set = {str(x).lower().strip() for x in actual_val}
                    
                    intersection = exp_set.intersection(act_set)
                    
                    if len(intersection) >= len(exp_set) * 0.8: 
                         result["field_scores"][key] = 1.0
                         self._log_debug(f"LIST MATCH: {key}")
                    else:
                         result["field_scores"][key] = len(intersection) / len(exp_set) if exp_set else 0
                         if result["field_scores"][key] < 1.0:
                             result["incorrect_values"].append({
                                "field": key,
                                "expected": expected_val,
                                "actual": actual_val
                             })
                             result["match"] = False
                             self._log_debug(f"LIST MISMATCH: {key} (intersection={intersection})")
                             
                # Case 2: Strings (Fuzzy containment check)
                elif isinstance(expected_val, str) and isinstance(actual_val, str):
                    exp_norm = expected_val.lower().strip()
                    act_norm = actual_val.lower().strip()
                    
                    if exp_norm == act_norm or exp_norm in act_norm:
                        result["field_scores"][key] = 1.0
                        self._log_debug(f"STRING MATCH: {key}")
                    else:
                        result["field_scores"][key] = 0.0
                        result["incorrect_values"].append({
                            "field": key,
                            "expected": expected_val,
                            "actual": actual_val
                        })
                        result["match"] = False
                        self._log_debug(f"STRING MISMATCH: {key}. '{exp_norm}' not in '{act_norm}'")
                
                # Case 3: Other types (Exact match)
                else:
                    if expected_val == actual_val:
                        result["field_scores"][key] = 1.0
                        self._log_debug(f"EXACT MATCH: {key}")
                    else:
                        result["field_scores"][key] = 0.0
                        result["incorrect_values"].append({
                            "field": key,
                            "expected": expected_val,
                            "actual": actual_val
                        })
                        result["match"] = False
                        self._log_debug(f"EXACT MISMATCH: {key}")
        
        # Check for extra fields
        for key in actual.keys():
            if key not in expected and key != "error":
                result["extra_fields"].append(key)
        
        return result
    
    def evaluate(self) -> Dict:
        """
        Run evaluation on all test cases
        
        Returns:
            Evaluation results with metrics
        """
        results = {
            "prompt_id": self.prompt_data.get("prompt_id"),
            "version": self.prompt_data.get("version"),
            "timestamp": datetime.now().isoformat(),
            "test_cases": [],
            "metrics": {
                "total_tests": len(self.test_cases),
                "passed": 0,
                "failed": 0,
                "accuracy": 0.0,
                "field_accuracy": {}
            }
        }
        
        field_totals = {}
        field_correct = {}
        
        print(f"\n{'='*60}")
        print(f"Evaluating Prompt: {self.prompt_data.get('prompt_id')} v{self.prompt_data.get('version')}")
        print(f"{'='*60}\n")
        
        for idx, test_case in enumerate(self.test_cases, 1):
            print(f"Test Case {idx}/{len(self.test_cases)}")
            print(f"Input: {test_case['input'][:50]}...")
            
            # Render prompt with input
            rendered_prompt = self._render_prompt(
                self.prompt_data['template'],
                test_case['input']
            )
            
            # Call LLM
            actual_output = self._call_llm(rendered_prompt)
            
            # Compare outputs
            comparison = self._compare_outputs(actual_output, test_case['expected'])
            
            # Store test case result
            test_result = {
                "test_id": idx,
                "input": test_case['input'],
                "expected": test_case['expected'],
                "actual": actual_output,
                "comparison": comparison,
                "passed": comparison['match']
            }
            results['test_cases'].append(test_result)
            
            # Update metrics
            if comparison['match']:
                results['metrics']['passed'] += 1
                print("✓ PASSED")
            else:
                results['metrics']['failed'] += 1
                print("✗ FAILED")
                if comparison['incorrect_values']:
                    for error in comparison['incorrect_values']:
                        print(f"  - {error['field']}: expected '{error['expected']}', got '{error['actual']}'")
            
            # Track field-level accuracy
            for field, score in comparison['field_scores'].items():
                field_totals[field] = field_totals.get(field, 0) + 1
                field_correct[field] = field_correct.get(field, 0) + score
            
            print()
        
        # Calculate overall accuracy
        results['metrics']['accuracy'] = results['metrics']['passed'] / results['metrics']['total_tests']
        
        # Calculate field-level accuracy
        for field in field_totals:
            results['metrics']['field_accuracy'][field] = field_correct[field] / field_totals[field]
        
        return results
    
    def save_results(self, results: Dict, output_dir: str = "results"):
        """Save evaluation results to file"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{results['prompt_id']}_v{results['version']}_{timestamp}.json"
        filepath = os.path.join(output_dir, filename)
        
        self._save_json(results, filepath)
        print(f"\n{'='*60}")
        print(f"Results saved to: {filepath}")
        print(f"{'='*60}\n")
        
        return filepath
    
    def print_summary(self, results: Dict):
        """Print evaluation summary"""
        print(f"\n{'='*60}")
        print("EVALUATION SUMMARY")
        print(f"{'='*60}")
        print(f"Prompt: {results['prompt_id']} v{results['version']}")
        print(f"Total Tests: {results['metrics']['total_tests']}")
        print(f"Passed: {results['metrics']['passed']}")
        print(f"Failed: {results['metrics']['failed']}")
        print(f"Overall Accuracy: {results['metrics']['accuracy']*100:.2f}%")
        print(f"\nField-Level Accuracy:")
        for field, accuracy in results['metrics']['field_accuracy'].items():
            print(f"  - {field}: {accuracy*100:.2f}%")
        print(f"{'='*60}\n")


def main():
    """Main execution function"""
    # Define file paths
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    prompt_file = os.path.join(base_dir, "prompts", "extractor_v1.json")
    eval_file = os.path.join(base_dir, "evaluator", "eval_extractoe_v1.json")
    
    # Create evaluator
    evaluator = PromptEvaluator(prompt_file, eval_file)
    
    # Run evaluation
    results = evaluator.evaluate()
    
    # Print summary
    evaluator.print_summary(results)
    
    # Save results
    results_dir = os.path.join(base_dir, "results")
    evaluator.save_results(results, results_dir)
    
    # Suggest improvements if accuracy is low
    if results['metrics']['accuracy'] < 0.8:
        print("⚠️  Accuracy is below 80%. Consider:")
        print("  1. Adding more specific instructions to the prompt")
        print("  2. Providing examples in the prompt (few-shot learning)")
        print("  3. Adjusting the output schema")
        print("  4. Using a more powerful model")


if __name__ == "__main__":
    main()
