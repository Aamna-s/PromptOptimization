"""
API routes for dataset management and generation
"""
from flask import Blueprint, jsonify, request
import os
import json
import random
from cerebras.cloud.sdk import Cerebras
from dotenv import load_dotenv
from storage.prompt_store import PromptStore

# Load env vars
load_dotenv()

datasets_bp = Blueprint('datasets', __name__, url_prefix='/api/datasets')
store = PromptStore()

def _get_eval_file(prompt_id):
    """Get the path to the generic evaluation file for a prompt"""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_dir, "evaluator", f"eval_{prompt_id}.json")

@datasets_bp.route('/<prompt_id>', methods=['GET'])
def get_dataset(prompt_id):
    """Get text cases for a prompt"""
    try:
        filepath = _get_eval_file(prompt_id)
        if not os.path.exists(filepath):
            return jsonify({'cases': []}), 200
        
        with open(filepath, 'r', encoding='utf-8') as f:
            cases = json.load(f)
            
        return jsonify({'cases': cases}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@datasets_bp.route('/<prompt_id>/add', methods=['POST'])
def add_case(prompt_id):
    """Add a manual test case"""
    try:
        data = request.get_json()
        input_data = data.get('input')
        expected = data.get('expected')
        
        if not input_data:
             return jsonify({'error': 'Input is required'}), 400
             
        filepath = _get_eval_file(prompt_id)
        
        cases = []
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8') as f:
                cases = json.load(f)
        
        new_case = {
            "input": input_data,
            "expected": expected
        }
        cases.append(new_case)
        
        # Ensure dir exists
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(cases, f, indent=2, ensure_ascii=False)
            
        return jsonify({'success': True, 'case': new_case}), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@datasets_bp.route('/<prompt_id>/generate', methods=['POST'])
def generate_cases(prompt_id):
    """
    Generate synthetic test cases using LLM (Cerebras)
    """
    try:
        count = request.json.get('count', 3)
        client = Cerebras(api_key=os.getenv('CEREBRAS_API_KEY'))
        
        # 1. Fetch prompt context
        # We need the template/schema to know what kind of data to generate
        metadata = store.get_metadata(prompt_id)
        if not metadata or not metadata.get('latest_version'):
            return jsonify({'error': 'Prompt not found'}), 404
            
        latest_ver = metadata['latest_version']
        prompt_obj = store.load_version(prompt_id, latest_ver)
        if not prompt_obj:
            return jsonify({'error': 'Version retrieval failed'}), 404
            
        template = prompt_obj.template
        schema = json.dumps(prompt_obj.output_schema, indent=2)
        
        # 2. Construct Meta-Prompt
        meta_prompt = f"""
        You are an expert Data Generator.
        I need you to generate {count} diverse, realistic test cases for the following Prompt Template and Output Schema.
        
        ---
        PROMPT TEMPLATE:
        {template}
        
        EXPECTED OUTPUT SCHEMA:
        {schema}
        ---
        
        RETURN JSON ONLY.
        Return a list of objects, where each object has:
        - "input": A string value that would replace {{input}} in the template.
        - "expected": A JSON object matching the Output Schema, representing the ideal/correct output for that input.
        
        Example format:
        [
          {{ "input": "Sample text...", "expected": {{ "field": "value" }} }}
        ]
        """
        
        # 3. Call LLM
        response = client.chat.completions.create(
            model="qwen-3-235b-a22b-instruct-2507", # Use simpler model for generation
            messages=[
                {"role": "system", "content": "You are a helpful assistant that generates synthetic test data. Return only valid JSON array."},
                {"role": "user", "content": meta_prompt}
            ],
            temperature=0.7,
            max_tokens=2000
        )
        
        content = response.choices[0].message.content.strip()
        
        # Clean markdown
        if content.startswith("```"):
            content = content.split("```")[1]
            if content.strip().startswith("json"):
                content = content.strip()[4:]
        content = content.strip()
        
        generated_cases = json.loads(content)
        
        if not isinstance(generated_cases, list):
             generated_cases = [generated_cases]

        # 4. Save to file
        filepath = _get_eval_file(prompt_id)
        current_cases = []
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8') as f:
                current_cases = json.load(f)
                
        current_cases.extend(generated_cases)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(current_cases, f, indent=2, ensure_ascii=False)
            
        return jsonify({'success': True, 'added': len(generated_cases), 'cases': generated_cases}), 201
        
    except Exception as e:
        print(f"Data Gen Error: {e}")
        return jsonify({'error': str(e)}), 500
