# Plugin Feature API Documentation

**Version:** 1.0.0  
**Base URL:** `/plugin`  
**Last Updated:** January 2026

---

## Table of Contents

1. [Overview](#overview)
2. [Authentication](#authentication)
3. [Enterprise Management](#enterprise-management)
4. [Project Management](#project-management)
5. [Data Ingestion](#data-ingestion)
6. [Token Exchange](#token-exchange)
7. [Chat API](#chat-api)
8. [Error Handling](#error-handling)
9. [Data Models](#data-models)

---

## Overview

The Plugin Feature API provides enterprise-grade RAG (Retrieval-Augmented Generation) capabilities for external applications. It enables organizations to:

- Register and manage enterprise credentials
- Create isolated projects with dedicated vector storage
- Ingest documents (PDF, CSV) and web URLs
- Exchange credentials for short-lived JWT tokens
- Query ingested data via a protected chat endpoint

### Authentication Methods

| Method | Use Case |
|--------|----------|
| Client Credentials (Header) | Project management, data ingestion |
| JWT Bearer Token | Chat API access |

---

## Authentication

All protected endpoints require authentication via client credentials passed in headers:

```
X-Client-ID: client_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
X-Client-Secret: xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

For the Chat API, use a JWT Bearer token obtained from the Token Exchange endpoint:

```
Authorization: Bearer <access_token>
```

---

## Enterprise Management

### Register Organization

Creates a new enterprise registration and returns client credentials.

**Endpoint:** `POST /plugin/org_register`

**Request Body:**

```json
{
  "organization_name": "string",
  "email": "string",
  "user_id": "string"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| organization_name | string | Yes | Organization name (1-200 characters) |
| email | string | Yes | Valid email address |
| user_id | string | Yes | Associated user ID from main application |

**Response:** `201 Created`

```json
{
  "client_id": "client_a1b2c3d4e5f6...",
  "client_secret": "AbCdEfGhIjKlMnOpQrStUvWxYz123456",
  "organization_name": "Acme Corp",
  "email": "admin@acme.com",
  "user_id": "507f1f77bcf86cd799439011",
  "message": "Store these credentials safely. The secret will not be shown again."
}
```

**Error Responses:**

| Status | Description |
|--------|-------------|
| 409 Conflict | Email already registered |
| 500 Internal Server Error | Database operation failed |

---

### Check Registration Status

Checks if a user has an existing enterprise registration.

**Endpoint:** `POST /plugin/status`

**Request Body:**

```json
{
  "user_id": "string"
}
```

**Response:** `200 OK`

```json
{
  "registered": true,
  "client_id": "client_a1b2c3d4e5f6...",
  "organization_name": "Acme Corp",
  "is_active": true
}
```

If not registered:

```json
{
  "registered": false
}
```

---

### Regenerate Secret

Regenerates the client secret using current credentials.

**Endpoint:** `POST /plugin/regenerate_secret`

**Request Body:**

```json
{
  "client_id": "string",
  "client_secret": "string"
}
```

**Response:** `200 OK`

```json
{
  "client_id": "client_a1b2c3d4e5f6...",
  "client_secret": "NewSecretValue123456789012345678",
  "message": "New secret generated. Store it safely. The old secret is now invalid."
}
```

**Error Responses:**

| Status | Description |
|--------|-------------|
| 401 Unauthorized | Invalid client credentials |
| 500 Internal Server Error | Failed to regenerate secret |

---

### Regenerate Secret by User ID

Recovery flow for regenerating secret when original secret is lost.

**Endpoint:** `POST /plugin/regenerate_secret_by_user`

**Request Body:**

```json
{
  "user_id": "string"
}
```

**Response:** `200 OK`

```json
{
  "client_id": "client_a1b2c3d4e5f6...",
  "client_secret": "NewSecretValue123456789012345678",
  "message": "New secret generated. Store it safely. The old secret is now invalid."
}
```

**Error Responses:**

| Status | Description |
|--------|-------------|
| 404 Not Found | Enterprise not found for user |
| 500 Internal Server Error | Failed to regenerate secret |

---

## Project Management

### Create Project

Creates a new project for an enterprise.

**Endpoint:** `POST /plugin/projects`

**Headers:**

```
X-Client-ID: <client_id>
X-Client-Secret: <client_secret>
```

**Request Body:**

```json
{
  "name": "string"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| name | string | Yes | Project name (1-200 characters) |

**Response:** `201 Created`

```json
{
  "project_id": "proj_a1b2c3d4e5f6...",
  "name": "Customer Support Bot",
  "client_id": "client_a1b2c3d4e5f6...",
  "is_active": true,
  "created_at": "2026-01-13T10:30:00Z",
  "source_files": [],
  "source_urls": [],
  "message": "Project created successfully. Store the project_id safely."
}
```

**Error Responses:**

| Status | Description |
|--------|-------------|
| 401 Unauthorized | Invalid client credentials |
| 500 Internal Server Error | Failed to create project |

---

### List Projects

Lists all projects for an enterprise.

**Endpoint:** `GET /plugin/projects`

**Headers:**

```
X-Client-ID: <client_id>
X-Client-Secret: <client_secret>
```

**Response:** `200 OK`

```json
{
  "projects": [
    {
      "name": "Customer Support Bot",
      "project_id_masked": "proj_a1b2...",
      "project_id_full": "proj_a1b2c3d4e5f6...",
      "is_active": true,
      "created_at": "2026-01-13T10:30:00Z",
      "status": "Active"
    }
  ],
  "total": 1
}
```

---

### List Projects by User ID

Lists all projects for a specific user ID.

**Endpoint:** `POST /plugin/projects/by-user`

**Request Body:**

```json
{
  "user_id": "string"
}
```

**Response:** `200 OK`

```json
{
  "projects": [
    {
      "name": "Customer Support Bot",
      "project_id_masked": "proj_a1b2...",
      "project_id_full": "proj_a1b2c3d4e5f6...",
      "is_active": true,
      "created_at": "2026-01-13T10:30:00Z",
      "status": "Active"
    }
  ],
  "total": 1
}
```

---

### Get Project Sources by User

Gets project sources (files/URLs) by user ID and project ID.

**Endpoint:** `POST /plugin/projects/sources`

**Request Body:**

```json
{
  "user_id": "string",
  "project_id": "string"
}
```

**Response:** `200 OK`

```json
{
  "project_id": "proj_a1b2c3d4e5f6...",
  "name": "Customer Support Bot",
  "source_files": ["document.pdf", "data.csv"],
  "source_urls": ["https://example.com/docs"]
}
```

---

### Get Project Details

Gets detailed information for a specific project.

**Endpoint:** `GET /plugin/projects/{project_id}`

**Headers:**

```
X-Client-ID: <client_id>
X-Client-Secret: <client_secret>
```

**Path Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| project_id | string | Full project identifier |

**Response:** `200 OK`

```json
{
  "project_id": "proj_a1b2c3d4e5f6...",
  "name": "Customer Support Bot",
  "client_id": "client_a1b2c3d4e5f6...",
  "is_active": true,
  "created_at": "2026-01-13T10:30:00Z",
  "source_files": ["document.pdf"],
  "source_urls": ["https://example.com"],
  "message": "Project created successfully. Store the project_id safely."
}
```

**Error Responses:**

| Status | Description |
|--------|-------------|
| 401 Unauthorized | Invalid client credentials |
| 403 Forbidden | Access denied to project |
| 404 Not Found | Project not found |

---

### Revoke Project

Deactivates a project, preventing further token exchanges.

**Endpoint:** `DELETE /plugin/projects/{project_id}`

**Headers:**

```
X-Client-ID: <client_id>
X-Client-Secret: <client_secret>
```

**Path Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| project_id | string | Full project identifier |

**Response:** `200 OK`

```json
{
  "message": "Project revoked successfully",
  "project_id": "proj_a1b2c3d4e5f6..."
}
```

**Error Responses:**

| Status | Description |
|--------|-------------|
| 401 Unauthorized | Invalid client credentials |
| 403 Forbidden | Access denied to project |
| 404 Not Found | Project not found |
| 500 Internal Server Error | Failed to revoke project |

---

## Data Ingestion

### Ingest Files

Ingests PDF or CSV files into a project's vector store.

**Endpoint:** `POST /plugin/projects/{project_id}/ingest-files`

**Headers:**

```
X-Client-ID: <client_id>
X-Client-Secret: <client_secret>
Content-Type: multipart/form-data
```

**Path Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| project_id | string | Target project identifier |

**Request Body:** `multipart/form-data`

| Field | Type | Description |
|-------|------|-------------|
| files | File[] | PDF or CSV files to ingest |

**Response:** `200 OK`

```json
{
  "message": "Processed 2 files",
  "details": {
    "processed_files": ["document.pdf", "data.csv"],
    "total_chunks": 45,
    "errors": []
  }
}
```

**Error Responses:**

| Status | Description |
|--------|-------------|
| 401 Unauthorized | Invalid client credentials |
| 403 Forbidden | Access denied to project |
| 500 Internal Server Error | Ingestion failed |

---

### Ingest URLs

Ingests web page content from URLs into a project's vector store.

**Endpoint:** `POST /plugin/projects/{project_id}/ingest-urls`

**Headers:**

```
X-Client-ID: <client_id>
X-Client-Secret: <client_secret>
```

**Path Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| project_id | string | Target project identifier |

**Request Body:**

```json
{
  "urls": [
    "https://example.com/docs/getting-started",
    "https://example.com/docs/api-reference"
  ]
}
```

**Response:** `200 OK`

```json
{
  "message": "Processed 2 URLs",
  "details": {
    "processed_urls": [
      "https://example.com/docs/getting-started",
      "https://example.com/docs/api-reference"
    ],
    "total_chunks": 28,
    "errors": []
  }
}
```

**Error Responses:**

| Status | Description |
|--------|-------------|
| 401 Unauthorized | Invalid client credentials |
| 403 Forbidden | Access denied to project |
| 500 Internal Server Error | Ingestion failed |

---

## Token Exchange

### Exchange Credentials for Token

Exchanges client credentials for a project-scoped JWT access token.

**Endpoint:** `POST /plugin/token`

**Request Body:**

```json
{
  "client_id": "string",
  "client_secret": "string",
  "project_id": "string"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| client_id | string | Yes | Enterprise client ID |
| client_secret | string | Yes | Enterprise client secret |
| project_id | string | Yes | Target project ID |

**Response:** `200 OK`

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

| Field | Type | Description |
|-------|------|-------------|
| access_token | string | JWT token for Chat API |
| token_type | string | Always "bearer" |
| expires_in | integer | Token lifetime in seconds (3600 = 60 minutes) |

**Error Responses:**

| Status | Description |
|--------|-------------|
| 401 Unauthorized | Invalid client credentials |
| 403 Forbidden | Project revoked or access denied |
| 404 Not Found | Project not found |
| 500 Internal Server Error | Token generation failed |

---

## Chat API

### Send Message

Sends a message to the RAG-powered chat endpoint.

**Endpoint:** `POST /plugin/chat`

**Headers:**

```
Authorization: Bearer <access_token>
```

**Request Body:**

```json
{
  "message": "string"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| message | string | Yes | User's query or message |

**Response:** `200 OK`

```json
{
  "response": "Based on the documentation, the API rate limit is 1000 requests per hour...",
  "sources": [
    {
      "filename": "api-docs.pdf",
      "preview": "Rate Limiting: The API enforces..."
    }
  ]
}
```

| Field | Type | Description |
|-------|------|-------------|
| response | string | LLM-generated response |
| sources | array | Source document references (optional) |

**Error Responses:**

| Status | Description |
|--------|-------------|
| 400 Bad Request | Empty message |
| 401 Unauthorized | Missing or invalid JWT token |
| 403 Forbidden | Token expired or invalid project |

---

## Error Handling

All error responses follow a consistent format:

```json
{
  "detail": "Error description"
}
```

### Standard HTTP Status Codes

| Status | Meaning |
|--------|---------|
| 200 | Success |
| 201 | Created |
| 400 | Bad Request - Invalid input |
| 401 | Unauthorized - Invalid credentials or token |
| 403 | Forbidden - Access denied |
| 404 | Not Found - Resource does not exist |
| 409 | Conflict - Resource already exists |
| 500 | Internal Server Error |

---

## Data Models

### Enterprise

| Field | Type | Description |
|-------|------|-------------|
| organization_name | string | Organization display name |
| email | string | Contact email |
| user_id | string | Associated user ID |
| client_id | string | Unique client identifier |
| hashed_client_secret | string | Bcrypt-hashed secret |
| created_at | datetime | Registration timestamp |
| is_active | boolean | Active status |

### Project

| Field | Type | Description |
|-------|------|-------------|
| name | string | Project display name |
| project_id | string | Unique project identifier |
| client_id | string | Owner enterprise ID |
| is_active | boolean | Active status |
| created_at | datetime | Creation timestamp |
| source_files | array | List of ingested file names |
| source_urls | array | List of ingested URLs |

### JWT Token Payload

| Field | Type | Description |
|-------|------|-------------|
| project_id | string | Scoped project ID |
| client_id | string | Enterprise ID |
| project_name | string | Project display name |
| exp | integer | Expiration timestamp |
| iat | integer | Issued at timestamp |

---

## Security Considerations

1. **Client secrets** are hashed using bcrypt and stored securely
2. **Secrets are shown only once** during registration/regeneration
3. **JWT tokens** are short-lived (60 minutes)
4. **Project isolation** is enforced at the database and vector store level
5. **All queries** are filtered by project_id to prevent data leakage
6. **Error messages** are generic to prevent information disclosure

---

## Rate Limits

*Rate limiting is recommended to be implemented at the infrastructure level (API Gateway, Load Balancer).*

---

## Support

For API support or questions, contact the development team.
