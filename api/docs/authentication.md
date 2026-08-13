# API Authentication Guide

## Overview

The Multilingual Language Tutor API uses JWT (JSON Web Token) based authentication for secure access control. All endpoints except `/health` require authentication.

## Authentication Flow

### 1. Registration

```http
POST /api/v1/learners/register
Content-Type: application/json

{
  "email": "learner@example.com",
  "username": "johndoe",
  "native_language": "EN"
}
```

Response:
```json
{
  "learner_id": "uuid",
  "email": "learner@example.com",
  "username": "johndoe",
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIs...",
  "created_at": "2026-08-04T10:00:00Z"
}
```

### 2. Login

```http
POST /api/v1/auth/login
Content-Type: application/json

{
  "username": "johndoe",
  "password": "securepassword123"
}
```

Response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "Bearer",
  "expires_in": 3600
}
```

### 3. Using Access Tokens

Include the access token in the Authorization header for authenticated requests:

```http
GET /api/v1/learners/me
Authorization: Bearer eyJhbGciOiJIUzI1NiIs...
```

## Token Structure

### Access Token

- **Expiration**: 1 hour (3600 seconds)
- **Claims**:
  - `sub`: Learner ID
  - `username`: Learner username
  - `native_language`: Learner's native language
  - `iat`: Issued at timestamp
  - `exp`: Expiration timestamp
  - `type`: "access"

### Refresh Token

- **Expiration**: 30 days (2,592,000 seconds)
- **Claims**:
  - `sub`: Learner ID
  - `iat`: Issued at timestamp
  - `exp`: Expiration timestamp
  - `type`: "refresh"

## Token Refresh

When your access token expires, use the refresh token to obtain a new access token:

```http
POST /api/v1/auth/refresh
Content-Type: application/json

{
  "refresh_token": "eyJhbGciOiJIUzI1NiIs..."
}
```

Response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "Bearer",
  "expires_in": 3600
}
```

## Logout

```http
POST /api/v1/auth/logout
Authorization: Bearer eyJhbGciOiJIUzI1NiIs...
```

This invalidates the current refresh token.

## Security Best Practices

### For Client Applications

1. **Secure Storage**
   - Store refresh tokens in secure, httpOnly cookies
   - Store access tokens in memory or secure storage
   - Never expose tokens in URLs or client-side logs

2. **Token Management**
   - Implement automatic token refresh before expiration
   - Clear all stored tokens on logout
   - Handle token expiration gracefully

3. **HTTPS Only**
   - Never transmit tokens over unencrypted connections
   - Use HTTPS in all environments (development, staging, production)

### For Backend Implementation

1. **Token Validation**
   - Verify signature on every request
   - Check expiration time
   - Validate token type for specific operations

2. **Refresh Token Storage**
   - Store refresh tokens securely (e.g., httpOnly cookies with SameSite=Strict)
   - Implement token rotation on refresh
   - Invalidate old refresh tokens after issuing new ones

3. **Rate Limiting**
   - Implement rate limiting on authentication endpoints
   - Track failed login attempts
   - Implement progressive delays for repeated failures

## Error Codes

| Code | Description | Action Required |
|------|-------------|-----------------|
| `AUTH_INVALID_CREDENTIALS` | Username or password incorrect | Prompt user to re-enter credentials |
| `AUTH_TOKEN_EXPIRED` | Access token has expired | Use refresh token to obtain new access token |
| `AUTH_REFRESH_INVALID` | Refresh token invalid or expired | User must re-authenticate |
| `AUTH_TOKEN_MALFORMED` | Token format invalid | Clear stored tokens and re-authenticate |
| `AUTH_INSUFFICIENT_PERMISSIONS` | User lacks required permissions | Check user permissions |

## Example Implementations

### JavaScript (Browser)

```javascript
class APIClient {
  constructor(baseURL) {
    this.baseURL = baseURL;
    this.accessToken = localStorage.getItem('access_token');
    this.refreshToken = localStorage.getItem('refresh_token');
  }

  async request(endpoint, options = {}) {
    const url = `${this.baseURL}${endpoint}`;
    
    if (this.accessToken) {
      options.headers = {
        ...options.headers,
        'Authorization': `Bearer ${this.accessToken}`
      };
    }

    let response = await fetch(url, options);

    // Token expired, try refresh
    if (response.status === 401 && this.refreshToken) {
      await this.refreshAccessToken();
      // Retry original request
      options.headers['Authorization'] = `Bearer ${this.accessToken}`;
      response = await fetch(url, options);
    }

    return response.json();
  }

  async refreshAccessToken() {
    const response = await fetch(`${this.baseURL}/api/v1/auth/refresh`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ refresh_token: this.refreshToken })
    });

    if (response.ok) {
      const data = await response.json();
      this.accessToken = data.access_token;
      localStorage.setItem('access_token', data.access_token);
    } else {
      // Refresh failed, clear tokens and redirect to login
      this.accessToken = null;
      this.refreshToken = null;
      localStorage.removeItem('access_token');
      localStorage.removeItem('refresh_token');
      window.location.href = '/login';
    }
  }

  async login(username, password) {
    const response = await this.request('/api/v1/auth/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username, password })
    });

    if (response.access_token) {
      this.accessToken = response.access_token;
      this.refreshToken = response.refresh_token;
      localStorage.setItem('access_token', response.access_token);
      localStorage.setItem('refresh_token', response.refresh_token);
    }

    return response;
  }
}

// Usage
const api = new APIClient('https://api.example.com');
await api.login('johndoe', 'password123');
const profile = await api.request('/api/v1/learners/me');
```

### Python (requests)

```python
import requests
from datetime import datetime, timedelta

class APIClient:
    def __init__(self, base_url):
        self.base_url = base_url
        self.access_token = None
        self.refresh_token = None
        self.token_expires_at = None

    def login(self, username, password):
        response = requests.post(
            f"{self.base_url}/api/v1/auth/login",
            json={"username": username, "password": password}
        )
        response.raise_for_status()
        
        data = response.json()
        self.access_token = data["access_token"]
        self.refresh_token = data["refresh_token"]
        self.token_expires_at = datetime.now() + timedelta(seconds=data["expires_in"])
        
        return data

    def request(self, method, endpoint, **kwargs):
        # Refresh token if expired
        if self.token_expires_at and datetime.now() >= self.token_expires_at:
            self._refresh_access_token()

        headers = kwargs.pop('headers', {})
        if self.access_token:
            headers['Authorization'] = f'Bearer {self.access_token}'
        
        response = requests.request(
            method,
            f"{self.base_url}{endpoint}",
            headers=headers,
            **kwargs
        )
        
        # Try refresh on 401
        if response.status_code == 401 and self.refresh_token:
            self._refresh_access_token()
            headers['Authorization'] = f'Bearer {self.access_token}'
            response = requests.request(
                method,
                f"{self.base_url}{endpoint}",
                headers=headers,
                **kwargs
            )
        
        response.raise_for_status()
        return response.json()

    def _refresh_access_token(self):
        response = requests.post(
            f"{self.base_url}/api/v1/auth/refresh",
            json={"refresh_token": self.refresh_token}
        )
        
        if response.ok:
            data = response.json()
            self.access_token = data["access_token"]
            self.token_expires_at = datetime.now() + timedelta(seconds=data["expires_in"])
        else:
            self.access_token = None
            self.refresh_token = None
            self.token_expires_at = None
            raise Exception("Authentication failed. Please login again.")

# Usage
api = APIClient("https://api.example.com")
api.login("johndoe", "password123")
profile = api.request("GET", "/api/v1/learners/me")
```

## Troubleshooting

### Common Issues

**Q: Why do I keep getting 401 errors even after refreshing?**

A: Your refresh token may have expired (30 day lifetime). You need to re-authenticate with username/password.

**Q: Can I use the same refresh token multiple times?**

A: Refresh tokens are single-use in production implementations. After using a refresh token, a new one is issued. Always store the latest refresh token.

**Q: How do I handle concurrent requests with token expiration?**

A: Implement a token refresh queue or use a mutex to ensure only one refresh operation occurs when multiple requests detect token expiration simultaneously.

## Support

For authentication issues not covered in this guide, please refer to the main API documentation or contact support with your error code and request ID.
