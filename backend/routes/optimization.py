
from flask import Blueprint, jsonify, request
import os
import sys

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from optimizer.minimize import PromptOptimizer
from storage.prompt_store import PromptStore

optimization_bp = Blueprint('optimization', __name__, url_prefix='/api/optimize')
store = PromptStore()
optimizer = PromptOptimizer()

@optimization_bp.route('/run', methods=['POST'])
def run_optimization():
    """
    Run optimization for a prompt.
    Currently assumes the client sends the failed cases or we run eval first.
    For simplicity, let's accept failed cases from the client or just run a quick eval loop here.
    """
    try:
        data = request.get_json()
        prompt_id = data.get('prompt_id')
        base_version = data.get('version') # Version to improve upon
        failed_cases = data.get('failed_cases', []) 
        
        if not prompt_id or not base_version:
            return jsonify({'error': 'prompt_id and version required'}), 400
            
        # Load current prompt
        current_prompt = store.load_version(prompt_id, base_version)
        if not current_prompt:
            return jsonify({'error': 'Prompt version not found'}), 404
            
        # If no failed cases provided, we can't optimize (in this mvp)
        if not failed_cases:
            return jsonify({'error': 'No failed cases provided for context'}), 400
            
        # Run Optimization
        print(f"Optimizing {prompt_id} v{base_version} based on {len(failed_cases)} failures...")
        new_template = optimizer.optimize(
            current_template=current_prompt.template,
            output_schema=current_prompt.output_schema,
            failed_cases=failed_cases
        )
        
        # Create New Version
        rationale = f"Auto-optimized from v{base_version} based on {len(failed_cases)} failures."
        new_version = store.create_new_version(
            prompt_id=prompt_id,
            template=new_template,
            output_schema=current_prompt.output_schema,
            parent_version=base_version,
            rationale=rationale
        )

        # --- VALIDATE: Run Evaluation on New Version ---
        print(f"Validating new version v{new_version.version}...")
        
        # Paths
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        prompt_file = os.path.join(base_dir, "data", "prompts", prompt_id, f"v{new_version.version}.json")
        
        # Eval file lookup (same logic as evaluation.py)
        eval_file = os.path.join(base_dir, "evaluator", f"eval_{prompt_id}.json")
        if not os.path.exists(eval_file):
             # Fallback try prompt specific
             eval_file = os.path.join(base_dir, "evaluator", f"eval_{prompt_id}_v{base_version}.json")

        eval_results = {}
        if os.path.exists(eval_file):
            from evaluator.evaluate import PromptEvaluator
            evaluator = PromptEvaluator(prompt_file, eval_file)
            eval_results = evaluator.evaluate()
            
            # Save results so history graph picks it up
            results_dir = os.path.join(base_dir, "results")
            evaluator.save_results(eval_results, results_dir)
        
        return jsonify({
            'success': True,
            'original_version': base_version,
            'new_version': new_version.to_dict(),
            'evaluation_results': eval_results
        }), 200
        
    except Exception as e:
        print(f"Optimization Error: {e}")
        return jsonify({'error': str(e)}), 500
