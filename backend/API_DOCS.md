# API Documentation

## Base URL
`http://localhost:5000/api`

---

## Prompt Management

### Create New Prompt Version
```http
POST /api/prompts
Content-Type: application/json

{
  "prompt_id": "support_extraction",
  "template": "Extract name, email, and issue from:\n{{input}}\nReturn JSON.",
  "output_schema": {
    "name": "string",
    "email": "string",
    "issue": "string"
  },
  "parent_version": 1,  // optional
  "rationale": "Improved accuracy by adding examples"  // optional
}
```

### Get Latest Version
```http
GET /api/prompts/{prompt_id}
```

### List All Versions
```http
GET /api/prompts/{prompt_id}/versions
```

### Get Specific Version
```http
GET /api/prompts/{prompt_id}/versions/{version}
```

### Update Version Status
```http
PUT /api/prompts/{prompt_id}/versions/{version}/status
Content-Type: application/json

{
  "status": "production"  // draft, testing, production, deprecated
}
```

### Get Production Version
```http
GET /api/prompts/{prompt_id}/production
```

### List All Prompts
```http
GET /api/prompts
```

---

## Inference

### Run with Production Version
```http
POST /api/inference/{prompt_id}
Content-Type: application/json

{
  "input": "Hi, my name is Sarah. My email is sarah@gmail.com and I cannot log in."
}
```

### Run with Specific Version
```http
POST /api/inference/{prompt_id}/v/{version}
Content-Type: application/json

{
  "input": "Hi, my name is Sarah. My email is sarah@gmail.com and I cannot log in."
}
```

---

## Evaluation

### Run Evaluation
```http
POST /api/evaluation/run
Content-Type: application/json

{
  "prompt_id": "extractor",
  "version": 1
}
```

### Get All Results
```http
GET /api/evaluation/results
```

### Get Specific Result
```http
GET /api/evaluation/results/{filename}
```

### List All Prompts
```http
GET /api/evaluation/prompts
```

---

## Example Workflow

### 1. Create Initial Prompt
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

### 2. Promote to Production
```bash
curl -X PUT http://localhost:5000/api/prompts/support_extraction/versions/1/status \
  -H "Content-Type: application/json" \
  -d '{"status": "production"}'
```

### 3. Run Inference
```bash
curl -X POST http://localhost:5000/api/inference/support_extraction \
  -H "Content-Type: application/json" \
  -d '{
    "input": "Hi, I am John Doe, email john@example.com. My account is locked."
  }'
```

### 4. Create Improved Version
```bash
curl -X POST http://localhost:5000/api/prompts \
  -H "Content-Type: application/json" \
  -d '{
    "prompt_id": "support_extraction",
    "template": "You are a customer support assistant. Extract the following from the message:\n- Customer name\n- Email address\n- Issue description\n\nMessage:\n{{input}}\n\nReturn as JSON with keys: name, email, issue",
    "output_schema": {
      "name": "string",
      "email": "string",
      "issue": "string"
    },
    "parent_version": 1,
    "rationale": "Added role context and clearer instructions"
  }'
```

### 5. Test New Version
```bash
curl -X POST http://localhost:5000/api/inference/support_extraction/v/2 \
  -H "Content-Type: application/json" \
  -d '{
    "input": "Hi, I am John Doe, email john@example.com. My account is locked."
  }'
```

### 6. Compare Results & Promote
If v2 performs better, promote it:
```bash
curl -X PUT http://localhost:5000/api/prompts/support_extraction/versions/2/status \
  -H "Content-Type: application/json" \
  -d '{"status": "production"}'
```

---

## Response Examples

### Success Response
```json
{
  "success": true,
  "version": {
    "id": "uuid-here",
    "prompt_id": "support_extraction",
    "version": 1,
    "template": "...",
    "status": "production",
    "created_at": "2026-01-12T12:00:00",
    "performance_metrics": {}
  }
}
```

### Error Response
```json
{
  "error": "Prompt not found"
}
```

---

## Status Codes

- `200` - Success
- `201` - Created
- `400` - Bad Request
- `404` - Not Found
- `500` - Internal Server Error
