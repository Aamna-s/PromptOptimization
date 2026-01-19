"""
Prompt Management API Routes
"""
from flask import Blueprint, jsonify, request
from storage.prompt_store import PromptStore
from models.prompt import PromptVersion, PromptStatus
import os
import json

prompts_bp = Blueprint('prompts', __name__, url_prefix='/api/prompts')
store = PromptStore()


@prompts_bp.route('', methods=['POST'])
def create_prompt():
    """
    Create a new prompt or new version
    
    Request body:
    {
        "prompt_id": "support_extraction",
        "template": "Extract name, email...",
        "output_schema": {"name": "string", "email": "string"},
        "parent_version": 1,  // optional
        "rationale": "Improved accuracy"  // optional
    }
    """
    try:
        data = request.get_json()
        
        prompt_id = data.get('prompt_id')
        template = data.get('template')
        output_schema = data.get('output_schema')
        parent_version = data.get('parent_version')
        rationale = data.get('rationale', '')
        
        if not all([prompt_id, template, output_schema]):
            return jsonify({'error': 'Missing required fields'}), 400
        
        # Create new version
        new_version = store.create_new_version(
            prompt_id=prompt_id,
            template=template,
            output_schema=output_schema,
            parent_version=parent_version,
            rationale=rationale
        )
        
        return jsonify({
            'success': True,
            'version': new_version.to_dict()
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@prompts_bp.route('/<prompt_id>', methods=['GET'])
def get_prompt(prompt_id):
    """Get latest version of a prompt"""
    try:
        prompt = store.get_latest_version(prompt_id)
        
        if not prompt:
            return jsonify({'error': 'Prompt not found'}), 404
        
        return jsonify(prompt.to_dict()), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@prompts_bp.route('/<prompt_id>/versions', methods=['GET'])
def list_versions(prompt_id):
    """List all versions of a prompt"""
    try:
        versions = store.list_versions(prompt_id)
        
        if not versions:
            return jsonify({'error': 'Prompt not found'}), 404
        
        # Load all versions
        version_data = []
        for v in versions:
            prompt = store.load_version(prompt_id, v)
            if prompt:
                version_data.append(prompt.to_dict())
        
        return jsonify({
            'prompt_id': prompt_id,
            'versions': version_data
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@prompts_bp.route('/<prompt_id>/versions/<int:version>', methods=['GET'])
def get_version(prompt_id, version):
    """Get a specific version of a prompt"""
    try:
        prompt = store.load_version(prompt_id, version)
        
        if not prompt:
            return jsonify({'error': 'Version not found'}), 404
        
        return jsonify(prompt.to_dict()), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@prompts_bp.route('/<prompt_id>/versions/<int:version>/status', methods=['PUT'])
def update_status(prompt_id, version):
    """
    Update the status of a prompt version
    
    Request body:
    {
        "status": "production"  // draft, testing, production, deprecated
    }
    """
    try:
        data = request.get_json()
        new_status = data.get('status')
        
        if not new_status:
            return jsonify({'error': 'Status is required'}), 400
        
        # Load the version
        prompt = store.load_version(prompt_id, version)
        if not prompt:
            return jsonify({'error': 'Version not found'}), 404
        
        # Update status
        try:
            prompt.status = PromptStatus(new_status)
        except ValueError:
            return jsonify({'error': 'Invalid status'}), 400
        
        # If promoting to production, deprecate other production versions
        if prompt.status == PromptStatus.PRODUCTION:
            versions = store.list_versions(prompt_id)
            for v in versions:
                if v != version:
                    other_prompt = store.load_version(prompt_id, v)
                    if other_prompt and other_prompt.is_production():
                        other_prompt.deprecate()
                        store.save_version(other_prompt)
        
        # Save updated version
        store.save_version(prompt)
        
        return jsonify({
            'success': True,
            'version': prompt.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@prompts_bp.route('/<prompt_id>/production', methods=['GET'])
def get_production(prompt_id):
    """Get the production version of a prompt"""
    try:
        prompt = store.get_production_version(prompt_id)
        
        if not prompt:
            return jsonify({'error': 'No production version found'}), 404
        
        return jsonify(prompt.to_dict()), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@prompts_bp.route('', methods=['GET'])
def list_all_prompts():
    """List all prompts"""
    try:
        prompt_ids = store.list_all_prompts()
        
        prompts_info = []
        for prompt_id in prompt_ids:
            metadata = store.get_metadata(prompt_id)
            if metadata:
                prompts_info.append(metadata)
        
        return jsonify({'prompts': prompts_info}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@prompts_bp.route('/<prompt_id>/metadata', methods=['GET'])
def get_metadata(prompt_id):
    """Get metadata for a prompt"""
    try:
        metadata = store.get_metadata(prompt_id)
        
        if not metadata:
            return jsonify({'error': 'Prompt not found'}), 404
        
        return jsonify(metadata), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@prompts_bp.route('/<prompt_id>/history', methods=['GET'])
def get_history(prompt_id):
    """Get evaluation history/accuracy trend for a prompt"""
    try:
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        results_dir = os.path.join(base_dir, "results")
        
        if not os.path.exists(results_dir):
            return jsonify({'history': []}), 200
            
        # Find all result files for this prompt
        # Pattern: {prompt_id}_v{version}_{timestamp}.json
        history_map = {} # version -> {accuracy, timestamp}
        
        for filename in os.listdir(results_dir):
            if not filename.startswith(f"{prompt_id}_v"):
                continue
                
            try:
                # Parse filename
                parts = filename.split('_')
                # Find "v" part
                version_part = [p for p in parts if p.startswith('v') and p[1:].isdigit()][0]
                version = int(version_part[1:])
                
                # Read file for accuracy
                filepath = os.path.join(results_dir, filename)
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    
                timestamp = data.get('timestamp')
                accuracy = data.get('metrics', {}).get('accuracy', 0)
                
                # Keep only the latest run for each version
                if version not in history_map or timestamp > history_map[version]['timestamp']:
                    history_map[version] = {
                        'version': version,
                        'accuracy': round(accuracy * 100, 1), # Percentage
                        'timestamp': timestamp
                    }
            except Exception as e:
                # specific file error, skip
                print(f"Error parsing {filename}: {e}")
                continue
                
        # Convert to list and sort
        history = list(history_map.values())
        history.sort(key=lambda x: x['version'])
        
        return jsonify({'history': history}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
