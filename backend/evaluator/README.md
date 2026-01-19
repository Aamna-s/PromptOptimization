# Prompt Evaluator

This module evaluates prompt performance against test cases for self-optimization.

## How It Works

1. **Loads Prompt Template**: Reads from `prompts/extractor_v1.json`
2. **Loads Test Cases**: Reads from `evaluator/eval_extractoe_v1.json`
3. **Calls LLM**: Uses OpenAI to generate outputs for each test case
4. **Compares Results**: Compares actual vs expected outputs
5. **Calculates Metrics**: Generates accuracy scores
6. **Saves Results**: Stores evaluation results in `results/` directory

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Create a `.env` file (copy from `.env.example`):
```bash
cp .env.example .env
```

3. Add your OpenAI API key to `.env`:
```
OPENAI_API_KEY=sk-your-actual-api-key-here
```

## Usage

Run the evaluator:
```bash
python evaluator/evaluate.py
```

## Output

The evaluator will:
- Print progress for each test case
- Show which tests passed/failed
- Display a summary with overall accuracy
- Save detailed results to `results/` directory

### Example Output:
```
============================================================
Evaluating Prompt: support_extraction v1
============================================================

Test Case 1/2
Input: Hi, my name is Sarah. My email is sarah@gmail.com...
✓ PASSED

Test Case 2/2
Input: This is Ahmed, contact me at ahmed@yahoo.com. My...
✓ PASSED

============================================================
EVALUATION SUMMARY
============================================================
Prompt: support_extraction v1
Total Tests: 2
Passed: 2
Failed: 0
Overall Accuracy: 100.00%

Field-Level Accuracy:
  - name: 100.00%
  - email: 100.00%
  - issue: 100.00%
============================================================
```

## File Structure

```
backend/
├── evaluator/
│   ├── evaluate.py              # Main evaluation script
│   └── eval_extractoe_v1.json   # Test cases
├── prompts/
│   └── extractor_v1.json        # Prompt template
├── results/                      # Evaluation results (auto-generated)
│   └── support_extraction_v1_20260112_111700.json
└── .env                         # Your API keys (not in git)
```

## Adding More Test Cases

Edit `evaluator/eval_extractoe_v1.json`:

```json
[
  {
    "input": "Your test input text here",
    "expected": {
      "name": "Expected Name",
      "email": "expected@email.com",
      "issue": "expected issue description"
    }
  }
]
```

## Improving Prompts

If accuracy is low (<80%), the evaluator will suggest:
1. Adding more specific instructions
2. Providing examples (few-shot learning)
3. Adjusting the output schema
4. Using a more powerful model

## Next Steps

1. Run evaluation on current prompt
2. Review results in `results/` directory
3. Iterate on prompt template in `prompts/extractor_v1.json`
4. Re-run evaluation to measure improvement
5. Track version history of prompts and their performance
