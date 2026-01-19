# 🚀 Quick Setup Guide - Cerebras Edition

## ✅ What You Need to Do Now

### Step 1: Install Dependencies
```bash
pip install cerebras-cloud-sdk python-dotenv Flask flask-cors
```

### Step 2: Create Your `.env` File
Create a file called `.env` in the `backend/` folder with this content:

```bash
FLASK_APP=app.py
FLASK_ENV=development
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///app.db

# Cerebras API Configuration
CEREBRAS_API_KEY=your-actual-cerebras-api-key-here
```

**Replace `your-actual-cerebras-api-key-here` with your real Cerebras API key!**

### Step 3: Run the Evaluator

**Option A: Simple Version (Recommended for first time)**
```bash
cd evaluator
python evaluate_simple.py
```

**Option B: Full Version (More detailed output)**
```bash
cd evaluator
python evaluate.py
```

---

## 📊 What Will Happen

When you run the evaluator, it will:

1. ✅ Load your prompt from `prompts/extractor_v1.json`
2. ✅ Load test cases from `evaluator/eval_extractoe_v1.json`
3. ✅ Send each test to **Cerebras** (using `llama3.1-8b` model)
4. ✅ Compare results with expected outputs
5. ✅ Show you the accuracy score
6. ✅ Save results to `results/` folder

---

## 🎯 Expected Output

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

## 🔧 Changes Made for Cerebras

I've updated your code to use **Cerebras** instead of OpenAI:

### ✅ Updated Files:
1. **`evaluator/evaluate.py`** - Main evaluator now uses Cerebras
2. **`evaluator/evaluate_simple.py`** - Simple version uses Cerebras
3. **`requirements.txt`** - Changed from `openai` to `cerebras-cloud-sdk`
4. **`.env.example`** - Changed from `OPENAI_API_KEY` to `CEREBRAS_API_KEY`

### 🤖 Model Used:
- **Model**: `llama3.1-8b` (fast and efficient)
- **Temperature**: 0.1 (for consistent results)
- **Max Tokens**: 500

If you want to use the more powerful model you mentioned (`qwen-3-235b-a22b-instruct-2507`), you can change the model name in the code.

---

## 🎨 Optional: Use Different Cerebras Model

To use the Qwen model instead, edit `evaluate.py` line 55:

**Change from:**
```python
model="llama3.1-8b",
```

**To:**
```python
model="llama3.3-70b",  # or "qwen-3-235b-a22b-instruct-2507" if available
```

---

## ❓ Troubleshooting

**Error: "No module named 'cerebras'"**
```bash
pip install cerebras-cloud-sdk
```

**Error: "Invalid API key"**
- Check your `.env` file
- Make sure `CEREBRAS_API_KEY` is set correctly
- Get your API key from: https://cloud.cerebras.ai/

**Error: "File not found"**
- Make sure you're in the `backend/` directory
- Check that `prompts/extractor_v1.json` exists
- Check that `evaluator/eval_extractoe_v1.json` exists

---

## 🎯 Next Steps

1. **Install dependencies**: `pip install cerebras-cloud-sdk`
2. **Create `.env` file** with your Cerebras API key
3. **Run the evaluator**: `python evaluator/evaluate_simple.py`
4. **Check results** in the `results/` folder
5. **Iterate on your prompt** if accuracy is low

---

## 🚀 Ready to Go!

Everything is set up for Cerebras. Just:
1. Add your API key to `.env`
2. Run the evaluator
3. See your results!

**Cerebras is much faster than OpenAI, so your evaluations will run quickly!** ⚡
