"""
API routes for prompt evaluation and optimization
"""
from flask import Blueprint, jsonify, request
import os
import sys
import json

# Add parent directory to path to import evaluator
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from evaluator.evaluate import PromptEvaluator
from storage.prompt_store import PromptStore

evaluation_bp = Blueprint('evaluation', __name__, url_prefix='/api/evaluation')

@evaluation_bp.route('/run', methods=['POST'])
def run_evaluation():
    """
    Run evaluation on a specific prompt version
    
    Request body:
    {
        "prompt_id": "support_extraction",
        "version": 1
    }
    """
    try:
        data = request.get_json()
        prompt_id = data.get('prompt_id', 'extractor')
        version = data.get('version', 1)
        
        # Construct file paths
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        # PromptStore path: data/prompts/{prompt_id}/v{version}.json
        prompt_file = os.path.join(base_dir, "data", "prompts", prompt_id, f"v{version}.json")
        
        # Eval file: evaluator/eval_{prompt_id}_v{version}.json (Legacy/Flat structure for now, or need to decide where eval files live)
        # support both checks just in case
        eval_file_v = os.path.join(base_dir, "evaluator", f"eval_{prompt_id}_v{version}.json")
        eval_file_generic = os.path.join(base_dir, "evaluator", f"eval_{prompt_id}.json")
        
        if os.path.exists(eval_file_v):
            eval_file = eval_file_v
        else:
            eval_file = eval_file_generic
        
        # Check if files exist
        if not os.path.exists(prompt_file):
            return jsonify({'error': f'Prompt file not found: {prompt_file}'}), 404
        if not os.path.exists(eval_file):
            return jsonify({'error': f'Evaluation file not found: {eval_file}'}), 404
        
        # Run evaluation
        evaluator = PromptEvaluator(prompt_file, eval_file)
        results = evaluator.evaluate()
        
        # Save results
        results_dir = os.path.join(base_dir, "results")
        results_file = evaluator.save_results(results, results_dir)
        
        return jsonify({
            'success': True,
            'results': results,
            'results_file': results_file
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@evaluation_bp.route('/play', methods=['POST'])
def play_prompt():
    """
    Manually test a prompt with custom inputs (Playground feature)
    
    Request body:
    {
        "prompt_id": "demo_prompt",
        "version": 10,
        "inputs": {
            "input": "I love the new design..."
        }
    }
    """
    try:
        data = request.get_json()
        prompt_id = data.get('prompt_id')
        version = data.get('version')
        inputs = data.get('inputs', {})
        
        print(f"\n=== PLAYGROUND REQUEST ===")
        print(f"Prompt ID: {prompt_id}, Version: {version}")
        print(f"Inputs: {inputs}")
        
        if not prompt_id or version is None:
            return jsonify({'error': 'prompt_id and version are required'}), 400
        
        # Load the prompt
        store = PromptStore()
        prompt = store.load_version(prompt_id, version)
        
        if not prompt:
            return jsonify({'error': f'Prompt {prompt_id} v{version} not found'}), 404
        
        print(f"Template: {prompt.template[:100]}...")
        print(f"Output Schema: {prompt.output_schema}")
        
        # Render the template with provided inputs
        template = prompt.template
        for key, value in inputs.items():
            placeholder = f"{{{{{key}}}}}"
            template = template.replace(placeholder, str(value))
        
        # Add explicit JSON output instruction if schema is defined
        if prompt.output_schema:
            # Convert schema to a readable format for the LLM
            schema_str = json.dumps(prompt.output_schema, indent=2)
            template += f"\n\nRespond with a valid JSON object matching this structure:\n{schema_str}"
        
        print(f"Rendered template (last 300 chars): ...{template[-300:]}")
        
        # Call LLM using Cerebras (same as evaluator)
        from cerebras.cloud.sdk import Cerebras
        from dotenv import load_dotenv
        load_dotenv()
        
        api_key = os.getenv('CEREBRAS_API_KEY')
        if not api_key:
            return jsonify({'error': 'CEREBRAS_API_KEY not configured'}), 500
        
        client = Cerebras(api_key=api_key)
        
        print(f"Calling Cerebras LLM...")
        
        # Make the API call
        response = client.chat.completions.create(
            model="qwen-3-235b-a22b-instruct-2507",
            messages=[{"role": "user", "content": template}],
            response_format={"type": "json_object"} if prompt.output_schema else None
        )
        
        # Extract the response
        output_text = response.choices[0].message.content
        print(f"LLM Response (first 500 chars): {output_text[:500]}...")
        
        # Try to parse as JSON if schema is defined
        if prompt.output_schema:
            try:
                output = json.loads(output_text)
                print(f"Parsed JSON output keys: {output.keys() if isinstance(output, dict) else 'not a dict'}")
                print(f"Parsed JSON output: {json.dumps(output, indent=2)[:300]}...")
            except json.JSONDecodeError as e:
                print(f"JSON parse error: {e}")
                output = {"raw_response": output_text, "parse_error": f"Failed to parse as JSON: {str(e)}"}
        else:
            output = output_text
        
        print(f"=== RETURNING OUTPUT ===")
        print(f"Output type: {type(output)}")
        
        return jsonify({
            'success': True,
            'output': output,
            'rendered_prompt': template
        }), 200
        
    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        print(f"Play error: {e}")
        print(error_trace)
        return jsonify({'error': str(e), 'traceback': error_trace}), 500


@evaluation_bp.route('/results', methods=['GET'])
def get_results():
    """
    Get all evaluation results
    """
    try:
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        results_dir = os.path.join(base_dir, "results")
        
        if not os.path.exists(results_dir):
            return jsonify({'results': []}), 200
        
        # List all result files
        result_files = [f for f in os.listdir(results_dir) if f.endswith('.json')]
        result_files.sort(reverse=True)  # Most recent first
        
        results = []
        for filename in result_files:
            filepath = os.path.join(results_dir, filename)
            with open(filepath, 'r') as f:
                import json
                data = json.load(f)
                results.append({
                    'filename': filename,
                    'prompt_id': data.get('prompt_id'),
                    'version': data.get('version'),
                    'timestamp': data.get('timestamp'),
                    'accuracy': data.get('metrics', {}).get('accuracy'),
                    'total_tests': data.get('metrics', {}).get('total_tests'),
                    'passed': data.get('metrics', {}).get('passed'),
                    'failed': data.get('metrics', {}).get('failed')
                })
        
        return jsonify({'results': results}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@evaluation_bp.route('/results/<filename>', methods=['GET'])
def get_result_detail(filename):
    """
    Get detailed results for a specific evaluation
    """
    try:
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        filepath = os.path.join(base_dir, "results", filename)
        
        if not os.path.exists(filepath):
            return jsonify({'error': 'Result file not found'}), 404
        
        with open(filepath, 'r') as f:
            import json
            data = json.load(f)
        
        return jsonify(data), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@evaluation_bp.route('/prompts', methods=['GET'])
def list_prompts():
    """
    List all available prompts
    """
    try:
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        prompts_dir = os.path.join(base_dir, "prompts")
        
        if not os.path.exists(prompts_dir):
            return jsonify({'prompts': []}), 200
        
        # List all prompt files
        prompt_files = [f for f in os.listdir(prompts_dir) if f.endswith('.json')]
        
        prompts = []
        for filename in prompt_files:
            filepath = os.path.join(prompts_dir, filename)
            with open(filepath, 'r') as f:
                import json
                data = json.load(f)
                prompts.append({
                    'filename': filename,
                    'prompt_id': data.get('prompt_id'),
                    'version': data.get('version'),
                    'description': data.get('description'),
                    'status': data.get('status')
                })
        
        return jsonify({'prompts': prompts}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
