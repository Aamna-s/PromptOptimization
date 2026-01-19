# Simple Explanation of evaluate.py

## What Does This Code Do?

Imagine you're teaching a robot to read customer support messages and extract:
- Customer's name
- Customer's email
- What problem they have

You need to test if the robot is doing a good job!

## The Flow (Step by Step)

### Step 1: Load the Prompt Template
```
Read from: prompts/extractor_v1.json
This file says: "Hey robot, extract name, email, and issue from this text: {{input}}"
```

### Step 2: Load Test Cases
```
Read from: evaluator/eval_extractoe_v1.json
This file has examples like:
- Input: "Hi, my name is Sarah. My email is sarah@gmail.com and I cannot log in."
- Expected Answer: name=Sarah, email=sarah@gmail.com, issue=cannot log in
```

### Step 3: Ask the Robot (OpenAI)
```
For each test case:
1. Put the customer message into the prompt
2. Send it to OpenAI
3. Get back what OpenAI extracted
```

### Step 4: Check if Robot is Correct
```
Compare what OpenAI said vs what we expected:
- Did it get the name right? ✓ or ✗
- Did it get the email right? ✓ or ✗
- Did it get the issue right? ✓ or ✗
```

### Step 5: Calculate Score
```
If 2 out of 2 test cases passed = 100% accuracy! 🎉
If 1 out of 2 test cases passed = 50% accuracy 😕
```

### Step 6: Save Results
```
Save a report to results/ folder with:
- Which tests passed/failed
- Overall accuracy score
- Suggestions for improvement
```

---

## Code Breakdown (Simplified)

### Part 1: The PromptEvaluator Class
This is like a "grading machine" that does all the work.

```python
class PromptEvaluator:
    def __init__(self, prompt_file, eval_file):
        # Load the prompt template
        # Load the test cases
        # Connect to OpenAI
```

**What it does:** Sets everything up when you start the grader.

---

### Part 2: Helper Functions

#### `_load_json(filepath)`
```python
def _load_json(self, filepath):
    # Open a JSON file and read it
```
**Simple version:** "Read a file and give me the data inside"

#### `_render_prompt(template, input_text)`
```python
def _render_prompt(self, template, input_text):
    # Replace {{input}} with actual customer message
```
**Example:**
- Template: `"Extract from: {{input}}"`
- Input: `"Hi, I'm Sarah"`
- Result: `"Extract from: Hi, I'm Sarah"`

#### `_call_llm(prompt)`
```python
def _call_llm(self, prompt):
    # Send prompt to OpenAI
    # Get back the extracted data
```
**What it does:** Asks OpenAI to extract name, email, and issue.

#### `_compare_outputs(actual, expected)`
```python
def _compare_outputs(self, actual, expected):
    # Check if actual matches expected
    # Return score for each field
```
**Example:**
- Expected: `{name: "Sarah", email: "sarah@gmail.com"}`
- Actual: `{name: "Sarah", email: "sarah@gmail.com"}`
- Result: ✓ Perfect match!

---

### Part 3: Main Evaluation Function

```python
def evaluate(self):
    # For each test case:
    #   1. Render the prompt
    #   2. Call OpenAI
    #   3. Compare results
    #   4. Calculate scores
    # Return final report
```

**What it does:** Runs all the tests and creates a report card.

---

### Part 4: The main() Function

```python
def main():
    # 1. Find the prompt and test files
    # 2. Create the evaluator
    # 3. Run the evaluation
    # 4. Print the results
    # 5. Save to results/ folder
```

**What it does:** This is what runs when you type `python evaluator/evaluate.py`

---

## Visual Example

Let's trace through ONE test case:

### Input Files:

**prompts/extractor_v1.json:**
```json
{
  "template": "Extract name, email, and issue from:\n{{input}}\nReturn JSON."
}
```

**evaluator/eval_extractoe_v1.json:**
```json
[
  {
    "input": "Hi, my name is Sarah. My email is sarah@gmail.com and I cannot log in.",
    "expected": {
      "name": "Sarah",
      "email": "sarah@gmail.com",
      "issue": "cannot log in"
    }
  }
]
```

### What Happens:

1. **Load prompt template** ✓
2. **Load test case** ✓
3. **Render prompt:**
   ```
   Extract name, email, and issue from:
   Hi, my name is Sarah. My email is sarah@gmail.com and I cannot log in.
   Return JSON.
   ```
4. **Send to OpenAI** → Get back:
   ```json
   {
     "name": "Sarah",
     "email": "sarah@gmail.com",
     "issue": "cannot log in"
   }
   ```
5. **Compare:**
   - name: "Sarah" == "Sarah" ✓
   - email: "sarah@gmail.com" == "sarah@gmail.com" ✓
   - issue: "cannot log in" == "cannot log in" ✓
6. **Result:** Test PASSED! 🎉

### Output:
```
Test Case 1/1
Input: Hi, my name is Sarah. My email is sarah@gmail.com...
✓ PASSED

Overall Accuracy: 100.00%
```

---

## The Key Parts You Need to Understand

### 1. You Have Two JSON Files:

| File | Purpose | What's Inside |
|------|---------|---------------|
| `prompts/extractor_v1.json` | The instructions for AI | "Extract name, email, issue from {{input}}" |
| `evaluator/eval_extractoe_v1.json` | Test cases | Input text + Expected answers |

### 2. The Code Does This:

```
For each test case:
  ┌─────────────────────────────────────┐
  │ 1. Take the input text              │
  │ 2. Put it in the prompt template    │
  │ 3. Send to OpenAI                   │
  │ 4. Get back extracted data          │
  │ 5. Compare with expected answer     │
  │ 6. Mark as PASS or FAIL             │
  └─────────────────────────────────────┘

Calculate overall score
Save results to file
```

### 3. You Run It Like This:

```bash
python evaluator/evaluate.py
```

And it prints:
```
Test Case 1/2
✓ PASSED

Test Case 2/2
✓ PASSED

Overall Accuracy: 100%
```

---

## What You Need to Do

### Minimum Setup:

1. **Install OpenAI:**
   ```bash
   pip install openai==0.28.0
   ```

2. **Add your API key to `.env`:**
   ```
   OPENAI_API_KEY=sk-your-key-here
   ```

3. **Run it:**
   ```bash
   python evaluator/evaluate.py
   ```

That's it! The code will test your prompt automatically.

---

## Common Questions

**Q: Why do I need this?**
A: To test if your AI prompt works correctly before using it in production.

**Q: What if a test fails?**
A: The code will show you what went wrong and suggest improvements to your prompt.

**Q: Can I add more test cases?**
A: Yes! Just add more objects to `evaluator/eval_extractoe_v1.json`.

**Q: Do I need the Flask API?**
A: No! You can just run `python evaluator/evaluate.py` directly.

---

## Still Confused?

Think of it this way:

- **Your prompt** = A recipe for extracting customer info
- **Test cases** = Sample customer messages with correct answers
- **evaluate.py** = A robot that checks if the recipe works

The robot:
1. Follows your recipe on each sample
2. Checks if it got the right answer
3. Gives you a grade (accuracy score)
4. Tells you if you need to improve the recipe
