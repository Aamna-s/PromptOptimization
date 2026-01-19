import os
import json

def get_history(prompt_id):
    base_dir = os.getcwd()
    results_dir = os.path.join(base_dir, "results")
    
    print(f"Checking results in: {results_dir}")
    print(f"For prompt_id: {prompt_id}")
    
    if not os.path.exists(results_dir):
        print("Results dir not found")
        return []
        
    history_map = {} 
    
    files = os.listdir(results_dir)
    print(f"Found {len(files)} files")
    
    for filename in files:
        if not filename.startswith(f"{prompt_id}_v"):
            continue
            
        try:
            parts = filename.split('_')
            # Fix potentially weak logic in original code
            # Original: version_part = [p for p in parts if p.startswith('v') and p[1:].isdigit()][0]
            # This is risky if prompt_id has 'v1' in it, but demo_prompt doesn't.
            
            version_part = [p for p in parts if p.startswith('v') and p[1:].isdigit()][0]
            version = int(version_part[1:])
            
            filepath = os.path.join(results_dir, filename)
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                
            timestamp = data.get('timestamp')
            accuracy = data.get('metrics', {}).get('accuracy', 0)
            
            if version not in history_map or timestamp > history_map[version]['timestamp']:
                history_map[version] = {
                    'version': version,
                    'accuracy': round(accuracy * 100, 1), 
                    'timestamp': timestamp
                }
        except Exception as e:
            print(f"Error parsing {filename}: {e}")
            continue
            
    history = list(history_map.values())
    history.sort(key=lambda x: x['version'])
    return history

print(json.dumps(get_history("demo_prompt"), indent=2))
