# Meeting Minutes Agent

AI-powered meeting summarization and action item tracking system. Transform meeting transcripts into structured minutes with automatic extraction of summaries, decisions, and action items.

## Features

- **AI-Powered Summarization**: Generate 3-7 sentence summaries with concrete details
- **Decision Extraction**: Automatically identify and list decisions made during meetings
- **Action Item Tracking**: Extract action items with owners and due date hints
- **Agenda Coverage Analysis**: Detect and analyze agenda coverage when present
- **Persistent Storage**: All meetings and action items saved with SQLite
- **Full CRUD Operations**: Create, read, update, and delete meetings and action items
- **Interactive UI**: Mark action items as done/not done with immediate persistence
- **Auto-Generated API Docs**: FastAPI provides Swagger/OpenAPI documentation
- **Performance Optimized**: Summarization completes in ≤6 seconds
- **Error Handling**: Friendly error messages for edge cases

## Architecture

- **Backend**: FastAPI (Python) with SQLAlchemy ORM
- **Database**: SQLite for simplicity and portability
- **AI Service**: Anthropic Claude for meeting summarization
- **Frontend**: Vanilla JavaScript with responsive design
- **API Documentation**: Auto-generated via FastAPI

## Prerequisites

- Python 3.11 or higher
- Anthropic API key ([Get one here](https://console.anthropic.com/))

## Installation

### 1. Clone the repository

```bash
git clone <repository-url>
cd Meeting-Minutes-Agent-Acceptance-Criteria
```

### 2. Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up environment variables

```bash
export ANTHROPIC_API_KEY="your-api-key-here"
```

Or create a `.env` file (optional):

```
ANTHROPIC_API_KEY=your-api-key-here
```

## Running the Application

### Start the server

```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

The application will be available at:
- **Web UI**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **API (Alternative)**: http://localhost:8000/redoc

## Usage

### Web Interface

1. **Create a New Meeting**:
   - Navigate to the "New Meeting" tab
   - Enter a meeting title
   - Paste your meeting transcript
   - Click "Create Meeting"

2. **Generate Summary**:
   - The system automatically generates:
     - A concise summary (3-7 sentences)
     - List of decisions made
     - Action items with owners and due dates
     - Agenda coverage analysis (if agenda detected)

3. **Manage Action Items**:
   - Check the checkbox to mark items as done
   - Status persists immediately
   - Items remain visible after page refresh

4. **View All Meetings**:
   - Click the "All Meetings" tab
   - Browse past meetings
   - Click any meeting to view full details

### API Usage

#### Create a Meeting

```bash
curl -X POST http://localhost:8000/api/meetings \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Team Standup",
    "transcript": "Meeting transcript here..."
  }'
```

#### Generate Summary

```bash
curl -X POST http://localhost:8000/api/meetings/1/summarize
```

#### List Action Items

```bash
curl http://localhost:8000/api/action-items?meeting_id=1
```

#### Toggle Action Item Status

```bash
curl -X PATCH http://localhost:8000/api/action-items/1/toggle
```

#### Update Action Item

```bash
curl -X PUT http://localhost:8000/api/action-items/1 \
  -H "Content-Type: application/json" \
  -d '{
    "is_done": true,
    "owner": "John Doe"
  }'
```

See full API documentation at http://localhost:8000/docs

## Testing

### Run All Tests

```bash
pytest tests/ -v
```

### Run Smoke Test Only

```bash
pytest tests/test_smoke.py -v -s
```

The smoke test demonstrates:
1. Create meeting with transcript
2. Generate AI summary
3. Verify multiple action items created
4. Toggle one action item to Done
5. Verify persistence

### Sample Transcripts

See `sample_transcripts.md` for three sample meeting transcripts you can use to test:
1. Product planning meeting (with agenda)
2. Marketing retrospective (no agenda)
3. Engineering standup (minimal structure)

## Project Structure

```
Meeting-Minutes-Agent-Acceptance-Criteria/
├── backend/
│   ├── __init__.py
│   ├── main.py              # FastAPI application
│   ├── models.py            # SQLAlchemy models
│   ├── schemas.py           # Pydantic schemas
│   ├── database.py          # Database configuration
│   └── ai_service.py        # Claude AI integration
├── frontend/
│   ├── index.html           # Main UI
│   ├── app.js               # Frontend logic
│   └── styles.css           # Styling
├── tests/
│   ├── __init__.py
│   └── test_smoke.py        # Smoke tests
├── requirements.txt         # Python dependencies
├── sample_transcripts.md    # Example transcripts
└── README.md                # This file
```

## Acceptance Criteria Coverage

### A. Demo Flow ✅
- [x] Upload/paste transcript
- [x] Generate summary (3-7 sentences)
- [x] Extract decisions
- [x] Extract action items with owners and due hints
- [x] Action items persist after refresh

### B. Usability ✅
- [x] Clear meeting view with minutes and action items
- [x] Mark action items Done/Not Done
- [x] Immediate feedback on status changes

### C. Data & CRUD ✅
- [x] Full CRUD for meetings (Create, Read, Update, Delete)
- [x] Full CRUD for action items
- [x] Action items link to meetings
- [x] Status changes persist

### D. AI Quality ✅
- [x] Summaries reference concrete details (names, topics)
- [x] Agenda coverage detection and analysis
- [x] Different outputs for different transcripts

### E. Reliability ✅
- [x] Summarization completes in ≤6 seconds
- [x] Empty upload error handling
- [x] Too-long input error handling
- [x] Friendly error messages

### F. Docs & Test ✅
- [x] Auto-generated API docs at `/docs`
- [x] Smoke test covering full workflow
- [x] Test action item toggling

## Error Handling

The application handles various error cases:

- **Empty transcript**: Returns 400 error with friendly message
- **Transcript too long** (>50,000 chars): Returns 400 error
- **AI service errors**: Returns 500 error with details
- **Missing meeting**: Returns 404 error
- **Missing action item**: Returns 404 error

## Performance

- Summarization typically completes in 2-4 seconds
- Maximum allowed time: 6 seconds (enforced in tests)
- Database queries are optimized with proper indexing

## Security Considerations

- Input validation on all endpoints
- SQL injection protection via SQLAlchemy ORM
- XSS protection through proper HTML escaping
- File size limits to prevent DoS
- CORS configured for development (adjust for production)

## Future Enhancements

- Audio file upload and transcription (Whisper API)
- User authentication and multi-tenancy
- Email notifications for action items
- Calendar integration for due dates
- Export to PDF/DOCX
- Real-time collaboration
- Mobile app

## Troubleshooting

### "ANTHROPIC_API_KEY environment variable not set"
Make sure you've exported the API key:
```bash
export ANTHROPIC_API_KEY="your-key-here"
```

### Database errors
Delete the database and restart:
```bash
rm meeting_minutes.db
uvicorn backend.main:app --reload
```

### Port already in use
Change the port:
```bash
uvicorn backend.main:app --reload --port 8001
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests: `pytest tests/ -v`
5. Submit a pull request

## License

MIT License - see LICENSE file for details

## Support

For issues and questions, please open a GitHub issue.