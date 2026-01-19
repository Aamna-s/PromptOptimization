"""
Inference API Routes
Run prompts against inputs
"""
from flask import Blueprint, jsonify, request
from storage.prompt_store import PromptStore
from cerebras.cloud.sdk import Cerebras
import os
from dotenv import load_dotenv

load_dotenv()

inference_bp = Blueprint('inference', __name__, url_prefix='/api/inference')
store = PromptStore()
client = Cerebras(api_key=os.getenv('CEREBRAS_API_KEY'))


@inference_bp.route('/<prompt_id>', methods=['POST'])
def run_inference(prompt_id):
    """
    Run inference using production version of a prompt
    
    Request body:
    {
        "input": "Hi, my name is Sarah..."
    }
    """
    try:
        data = request.get_json()
        input_text = data.get('input')
        
        if not input_text:
            return jsonify({'error': 'Input is required'}), 400
        
        # Get production version
        prompt = store.get_production_version(prompt_id)
        if not prompt:
            return jsonify({'error': 'No production version found'}), 404
        
        # Render prompt
        rendered_prompt = prompt.template.replace('{{input}}', input_text)
        
        # Call LLM
        response = client.chat.completions.create(
            model="qwen-3-235b-a22b-instruct-2507",
            messages=[
                {"role": "system", "content": "You are a helpful assistant that extracts structured data. Always return valid JSON."},
                {"role": "user", "content": rendered_prompt}
            ],
            temperature=0.1,
            max_tokens=500
        )
        
        content = response.choices[0].message.content.strip()
        
        # Clean up response
        if content.startswith('```'):
            content = content.split('```')[1]
            if content.startswith('json'):
                content = content[4:]
            content = content.strip()
        
        import json as json_lib
        output = json_lib.loads(content)
        
        return jsonify({
            'success': True,
            'prompt_id': prompt_id,
            'version': prompt.version,
            'input': input_text,
            'output': output
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@inference_bp.route('/<prompt_id>/v/<int:version>', methods=['POST'])
def run_inference_version(prompt_id, version):
    """
    Run inference using a specific version of a prompt
    
    Request body:
    {
        "input": "Hi, my name is Sarah..."
    }
    """
    try:
        data = request.get_json()
        input_text = data.get('input')
        
        if not input_text:
            return jsonify({'error': 'Input is required'}), 400
        
        # Get specific version
        prompt = store.load_version(prompt_id, version)
        if not prompt:
            return jsonify({'error': 'Version not found'}), 404
        
        # Render prompt
        rendered_prompt = prompt.template.replace('{{input}}', input_text)
        
        # Call LLM
        response = client.chat.completions.create(
            model="qwen-3-235b-a22b-instruct-2507",
            messages=[
                {"role": "system", "content": "You are a helpful assistant that extracts structured data. Always return valid JSON."},
                {"role": "user", "content": rendered_prompt}
            ],
            temperature=0.1,
            max_tokens=500
        )
        
        content = response.choices[0].message.content.strip()
        
        # Clean up response
        if content.startswith('```'):
            content = content.split('```')[1]
            if content.startswith('json'):
                content = content[4:]
            content = content.strip()
        
        import json as json_lib
        output = json_lib.loads(content)
        
        return jsonify({
            'success': True,
            'prompt_id': prompt_id,
            'version': version,
            'input': input_text,
            'output': output
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
