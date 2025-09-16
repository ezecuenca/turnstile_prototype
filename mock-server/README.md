# Face Recognition System Mock Server

This mock server simulates the Face Recognition System API for frontend testing and development.

## Setup

1. Install dependencies:
```bash
cd mock-server
npm install
```

2. Start the mock server:
```bash
npm start
```

The server will run on `http://localhost:3001`

## Available Endpoints

- `GET /get_users` - Returns list of users
- `GET /get_attendance_stats` - Returns attendance statistics
- `GET /health` - Health check
- `GET /connection_test` - Connection test
- `POST /token` - Authentication (username: admin, password: admin123)
- `POST /verify` - Face verification (requires id_no and image)
- `POST /ping_test` - Image upload test
- `GET /export/csv` - Export attendance logs

## Testing with Frontend

Update your frontend configuration to point to the mock server:

```javascript
// In your frontend config
const API_BASE_URL = 'http://localhost:3001';
```

## Mock Data

The server uses `db.json` for mock data. You can modify this file to test different scenarios.

## Benefits

- Test frontend without running the full backend
- Predictable responses for UI testing
- No database setup required
- Fast iteration during development
