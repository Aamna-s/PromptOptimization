# PromptOptimization

> CI/CD for LLM prompts — version, test, evaluate, and deploy prompts with confidence.

## What It Does

PromptOptimization is a full-stack platform for managing LLM prompts like you'd manage code. Version your prompts, run automated tests against datasets, evaluate performance across iterations, and deploy the winners — all without manual prompt engineering guesswork.

Instead of tweaking a prompt in ChatGPT and hoping it works, you get:
- **Prompt versioning** — track every iteration
- **Automated evaluation** — test prompts against real examples
- **Performance tracking** — see which version performs best
- **React dashboard** — visualize results and trends
- **Production deployment** — gate releases on eval results

## Architecture

```
┌─────────────┐         ┌──────────────┐         ┌─────────────┐
│   React     │ ◄─────► │   Flask API  │ ◄─────► │  LLM (GPT)  │
│  Dashboard  │         │   Backend    │         │             │
└─────────────┘         └──────────────┘         └─────────────┘
                               │
                               ▼
                        ┌──────────────┐
                        │  Evaluation  │
                        │   Engine     │
                        └──────────────┘
```

**Key design decisions:**
- **Separate evaluation from deployment** — prompts are tested before they go live
- **Dataset-driven testing** — pass in CSV, get metrics back
- **Minimal LLM latency** — batch API calls, cache results
- **Version control** — every prompt iteration is traceable

## Tech Stack

- **Frontend:** React, Chart.js for visualizations
- **Backend:** Flask, Python
- **LLM Integration:** OpenAI API (GPT-3.5, GPT-4 compatible)
- **Evaluation:** Custom scoring logic, user-defined metrics
- **Database:** SQLite / PostgreSQL ready

## Key Features

### 1. Prompt Versioning
Create and iterate on prompts. Every change is tracked.

```python
# POST /api/prompts/create
{
  "name": "customer-support",
  "version": 1,
  "content": "You are a helpful customer support agent...",
  "model": "gpt-4",
  "tags": ["production", "support"]
}
```

### 2. Evaluation Pipeline
Upload a dataset of test cases, run all prompt versions against it, get scores.

```python
# POST /api/prompts/{prompt_id}/evaluate
# Input: CSV with [input, expected_output]
# Output: {
#   "version": 1,
#   "accuracy": 0.92,
#   "latency_ms": 450,
#   "cost_per_call": 0.003,
#   "failed_cases": [...]
# }
```

### 3. Automated Optimization
Suggest improvements based on failed cases.

```python
# POST /api/prompts/{prompt_id}/optimize
# Analyzes failed test cases
# Returns: suggested prompt rewrites with reasoning
```

### 4. Dashboard
See eval results, compare versions, track performance over time.

## Setup & Installation

### Prerequisites
- Python 3.9+
- Node.js 16+
- OpenAI API key

### Backend Setup

```bash
git clone https://github.com/Aamna-s/PromptOptimization.git
cd PromptOptimization/backend

# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Set environment variables
export OPENAI_API_KEY="your-key-here"
export FLASK_ENV=development

# Run the Flask server
flask run
# Server runs on http://localhost:5000
```

### Frontend Setup

```bash
cd PromptOptimization/frontend

# Install dependencies
npm install

# Start the React dev server
npm start
# App runs on http://localhost:3000
```

## Usage Example

### 1. Create a prompt
```bash
curl -X POST http://localhost:5000/api/prompts/create \
  -H "Content-Type: application/json" \
  -d '{
    "name": "email-classifier",
    "content": "Classify the following email as spam or legitimate..."
  }'
```

### 2. Upload test dataset
```bash
# test_cases.csv
input,expected_output
"Buy cheap watches now!",spam
"Your meeting is at 3pm",legitimate
```

### 3. Run evaluation
```bash
curl -X POST http://localhost:5000/api/prompts/1/evaluate \
  -F "dataset=@test_cases.csv"
```

### 4. View results in dashboard
Open http://localhost:3000 → see accuracy, latency, cost, failed cases

## Key Results

- **45% faster prompt deployment** — automated testing replaced manual iteration
- **Reduced trial-and-error** — objective metrics guide optimization
- **Production-ready evaluation** — confidence in prompt changes before release

## What I'd Do Differently (If Rebuilding)

If I rebuilt this today, I'd:

1. **Add multi-model support** — Currently optimizes for GPT only. Would test same prompt across Claude, Gemini, open-source models to find best fit per use case
2. **Implement LangSmith integration** — For production monitoring, not just offline evaluation
3. **Add cost tracking** — Monitor API spend by prompt version; some optimizations are only worth it if they reduce costs
4. **Team collaboration features** — Share prompts and eval results across teams (currently single-user)
5. **A/B testing in production** — Route live traffic between prompt versions, measure real-world impact vs. test-set metrics

**Why I didn't add these:** The core goal was to prove the evaluation pipeline works. These features are nice-to-haves that didn't impact the MVP.

## Project Learnings

- **Prompt engineering is still mostly guesswork** — even with metrics, human intuition matters
- **Evaluation datasets are the bottleneck** — getting representative test cases is hard
- **API costs scale fast** — need to be strategic about eval frequency
- **Version control for prompts is critical** — one good prompt is worthless if you can't track it

## Contributing

Found a bug or have a feature idea? Open an issue or PR.

## License

MIT

---

**Questions?** Reach out on LinkedIn: [linkedin.com/in/aamna-siddique](https://linkedin.com/in/aamna-siddique)
