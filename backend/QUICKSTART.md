# Quick Start: Self-Improving Prompt Optimization API

## ✅ What's Built So Far

### Phase 1: Foundation ✓
- Flask API with Cerebras integration
- Basic evaluation system

### Phase 2: Versioned Prompt Management ✓
- Prompt versioning with metadata
- File-based storage
- REST API for CRUD operations
- Inference endpoints

---

## 🚀 How to Run

### 1. Start the Server
```bash
python app.py
```

The API will be available at `http://localhost:5000`

### 2. Create Your First Prompt
```bash
curl -X POST http://localhost:5000/api/prompts \
  -H "Content-Type: application/json" \
  -d '{
    "prompt_id": "support_extraction",
    "template": "Extract name, email, and issue from:\n{{input}}\nReturn JSON.",
    "output_schema": {
      "name": "string",
      "email": "string",
      "issue": "string"
    }
  }'
```

### 3. Promote to Production
```bash
curl -X PUT http://localhost:5000/api/prompts/support_extraction/versions/1/status \
  -H "Content-Type: application/json" \
  -d '{"status": "production"}'
```

### 4. Run Inference
```bash
curl -X POST http://localhost:5000/api/inference/support_extraction \
  -H "Content-Type: application/json" \
  -d '{
    "input": "Hi, my name is Sarah. My email is sarah@gmail.com and I cannot log in."
  }'
```

---

## 📁 Project Structure

```
backend/
├── app.py                    # Main Flask application
├── .env                      # Your API keys
│
├── models/
│   └── prompt.py            # Prompt version model
│
├── storage/
│   └── prompt_store.py      # File-based storage
│
├── routes/
│   ├── prompts.py           # Prompt management API
│   ├── inference.py         # Inference API
│   └── evaluation.py        # Evaluation API
│
├── evaluator/
│   └── evaluate.py          # Evaluation script
│
└── data/                    # Auto-created
    └── prompts/             # Versioned prompts stored here
        └── {prompt_id}/
            ├── v1.json
            ├── v2.json
            └── metadata.json
```

---

## 🎯 Next Steps

### Phase 3: Enhanced Evaluation (Coming Next)
- [ ] Deterministic validators
- [ ] LLM-based judges
- [ ] Multi-dimensional scoring

### Phase 4: Self-Improvement Loop
- [ ] Failure analysis
- [ ] Automatic prompt generation
- [ ] A/B testing

---

## 📖 Documentation

- **API Docs**: See `API_DOCS.md`
- **Implementation Plan**: See artifacts in `.gemini/antigravity/brain/`

---

## ✨ Features Available Now

✅ Create versioned prompts  
✅ Track lineage (parent-child relationships)  
✅ Promote/deprecate versions  
✅ Run inference with production or specific versions  
✅ List all prompts and versions  
✅ File-based storage (no database needed)  

---

## 🔧 Testing

Try these commands to test the system:

```bash
# List all prompts
curl http://localhost:5000/api/prompts

# Get latest version
curl http://localhost:5000/api/prompts/support_extraction

# Get all versions
curl http://localhost:5000/api/prompts/support_extraction/versions

# Get production version
curl http://localhost:5000/api/prompts/support_extraction/production
```
