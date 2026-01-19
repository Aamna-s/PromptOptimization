# Visual Guide: How evaluate.py Works

## 🎯 The Goal
Test if your AI prompt correctly extracts customer information.

---

## 📊 The Flow Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    START: Run evaluate.py                    │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│  STEP 1: Load Prompt Template                               │
│  ┌───────────────────────────────────────────────────────┐  │
│  │ File: prompts/extractor_v1.json                       │  │
│  │ Contains: "Extract name, email, issue from {{input}}"│  │
│  └───────────────────────────────────────────────────────┘  │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│  STEP 2: Load Test Cases                                    │
│  ┌───────────────────────────────────────────────────────┐  │
│  │ File: evaluator/eval_extractoe_v1.json                │  │
│  │ Contains: 2 test cases with input + expected output   │  │
│  └───────────────────────────────────────────────────────┘  │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
         ┌───────────────────────────────┐
         │  FOR EACH TEST CASE (Loop)    │
         └───────┬───────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────┐
│  STEP 3: Prepare the Prompt                                 │
│  ┌───────────────────────────────────────────────────────┐  │
│  │ Template: "Extract from {{input}}"                    │  │
│  │ Input: "Hi, my name is Sarah..."                      │  │
│  │ Result: "Extract from Hi, my name is Sarah..."        │  │
│  └───────────────────────────────────────────────────────┘  │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│  STEP 4: Call OpenAI API                                    │
│  ┌───────────────────────────────────────────────────────┐  │
│  │ Send: The prepared prompt                             │  │
│  │ Receive: {"name": "Sarah", "email": "sarah@...", ... }│  │
│  └───────────────────────────────────────────────────────┘  │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│  STEP 5: Compare Results                                    │
│  ┌───────────────────────────────────────────────────────┐  │
│  │ Expected: {name: "Sarah", email: "sarah@gmail.com"}   │  │
│  │ Actual:   {name: "Sarah", email: "sarah@gmail.com"}   │  │
│  │ Match? ✓ YES → PASS                                   │  │
│  └───────────────────────────────────────────────────────┘  │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
                 ┌───────────────┐
                 │ More tests?   │
                 └───┬───────┬───┘
                     │ YES   │ NO
                     │       │
                     ▼       ▼
              (Loop back)  Continue
                             │
                             ▼
┌─────────────────────────────────────────────────────────────┐
│  STEP 6: Calculate Final Score                              │
│  ┌───────────────────────────────────────────────────────┐  │
│  │ Total Tests: 2                                         │  │
│  │ Passed: 2                                              │  │
│  │ Failed: 0                                              │  │
│  │ Accuracy: 100%                                         │  │
│  └───────────────────────────────────────────────────────┘  │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│  STEP 7: Save Results                                       │
│  ┌───────────────────────────────────────────────────────┐  │
│  │ File: results/support_extraction_v1_20260112.json     │  │
│  │ Contains: Full report with all test results           │  │
│  └───────────────────────────────────────────────────────┘  │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                    END: Show Summary                         │
│  ✓ All tests passed!                                        │
│  Accuracy: 100%                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔍 Detailed Example: One Test Case

### Your Files:

**Input File 1: prompts/extractor_v1.json**
```json
{
  "template": "Extract name, email, and issue from:\n{{input}}\nReturn JSON."
}
```

**Input File 2: evaluator/eval_extractoe_v1.json**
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

```
┌──────────────────────────────────────────────────────────────┐
│ 1. Load Template                                             │
│    "Extract name, email, and issue from:\n{{input}}\n..."    │
└──────────────────────────────────────────────────────────────┘
                            ↓
┌──────────────────────────────────────────────────────────────┐
│ 2. Load Test Case                                            │
│    Input: "Hi, my name is Sarah..."                          │
│    Expected: {name: "Sarah", email: "sarah@gmail.com", ...}  │
└──────────────────────────────────────────────────────────────┘
                            ↓
┌──────────────────────────────────────────────────────────────┐
│ 3. Replace {{input}} in template                             │
│    "Extract name, email, and issue from:                     │
│     Hi, my name is Sarah. My email is sarah@gmail.com...     │
│     Return JSON."                                            │
└──────────────────────────────────────────────────────────────┘
                            ↓
┌──────────────────────────────────────────────────────────────┐
│ 4. Send to OpenAI                                            │
│    Request: The full prompt above                            │
│    Response: {                                               │
│      "name": "Sarah",                                        │
│      "email": "sarah@gmail.com",                             │
│      "issue": "cannot log in"                                │
│    }                                                         │
└──────────────────────────────────────────────────────────────┘
                            ↓
┌──────────────────────────────────────────────────────────────┐
│ 5. Compare                                                   │
│    ┌────────────┬──────────────────┬──────────────────┬────┐ │
│    │ Field      │ Expected         │ Actual           │ ✓  │ │
│    ├────────────┼──────────────────┼──────────────────┼────┤ │
│    │ name       │ Sarah            │ Sarah            │ ✓  │ │
│    │ email      │ sarah@gmail.com  │ sarah@gmail.com  │ ✓  │ │
│    │ issue      │ cannot log in    │ cannot log in    │ ✓  │ │
│    └────────────┴──────────────────┴──────────────────┴────┘ │
│    Result: PASS ✓                                            │
└──────────────────────────────────────────────────────────────┘
```

---

## 📁 File Structure Explained

```
backend/
│
├── prompts/
│   └── extractor_v1.json          ← Your AI instructions
│       {
│         "template": "Extract name, email, issue from {{input}}"
│       }
│
├── evaluator/
│   ├── evaluate.py                ← The main code (complex version)
│   ├── evaluate_simple.py         ← Simple version with comments
│   └── eval_extractoe_v1.json     ← Your test cases
│       [
│         {
│           "input": "Customer message...",
│           "expected": {"name": "...", "email": "..."}
│         }
│       ]
│
├── results/                        ← Auto-created when you run tests
│   └── support_extraction_v1_20260112_111700.json
│       {
│         "accuracy": 1.0,
│         "passed": 2,
│         "failed": 0
│       }
│
└── .env                            ← Your API key
    OPENAI_API_KEY=sk-...
```

---

## 🚀 How to Run

### Option 1: Simple Version (Recommended for learning)
```bash
cd evaluator
python evaluate_simple.py
```

### Option 2: Full Version (More features)
```bash
cd evaluator
python evaluate.py
```

---

## 📝 What You'll See

```
Loading prompt template...
✓ Loaded prompt: support_extraction

Loading test cases...
✓ Loaded 2 test cases

============================================================
RUNNING TESTS
============================================================

Test 1/2
Input: Hi, my name is Sarah. My email is sarah@gmail.com...
  ✓ PASSED

Test 2/2
Input: This is Ahmed, contact me at ahmed@yahoo.com. My...
  ✓ PASSED

============================================================
RESULTS
============================================================
Total Tests: 2
Passed: 2
Failed: 0
Accuracy: 100.0%
============================================================

✓ Results saved to results/simple_results.json
```

---

## 🎓 Key Concepts

### 1. Template with Placeholder
```
"Extract from {{input}}"
         ↑
    This gets replaced with actual customer message
```

### 2. Test Case Structure
```json
{
  "input": "What the customer said",
  "expected": "What you want the AI to extract"
}
```

### 3. Comparison Logic
```
For each field (name, email, issue):
  If actual == expected:
    ✓ Correct
  Else:
    ✗ Wrong
```

---

## ❓ Still Have Questions?

### Q: Which file should I run?
**A:** Start with `evaluate_simple.py` - it's easier to understand!

### Q: What if I get an error?
**A:** Make sure:
1. You installed openai: `pip install openai==0.28.0`
2. You created `.env` file with your API key
3. You're in the `evaluator/` directory when running

### Q: Can I test my own prompts?
**A:** Yes! Just:
1. Create a new prompt file in `prompts/`
2. Create matching test cases in `evaluator/`
3. Update the file names in the code

---

## 🎯 Bottom Line

**evaluate.py does this:**
1. Reads your prompt template
2. Reads your test cases
3. Asks OpenAI to process each test
4. Checks if OpenAI got it right
5. Gives you a score

**That's it!** 🎉
