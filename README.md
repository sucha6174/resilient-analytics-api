

A FastAPI-based backend service demonstrating modern backend resilience patterns:

- Redis Caching
- Redis-backed Rate Limiting
- Circuit Breaker Pattern
- Docker Containerization

---

## 🚀 Project Overview

This API simulates a real-time analytics backend.

It stores metrics, computes summaries, applies caching for performance,
rate limiting for protection, and a circuit breaker for fault tolerance.

---

## 🐳 Running the Application

### ✅ Prerequisites

- Docker Desktop installed & running
- Git installed

---

### ▶️ Start Services

```bash
docker-compose up --build
````

Application runs at:

[http://127.0.0.1:8000](http://127.0.0.1:8000)

Swagger API Docs:

[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

---

## 📡 API Endpoints

---

### ✅ POST /api/metrics

Stores a metric.

#### Example Request

```json
{
  "timestamp": "2026-02-14T10:00:00",
  "value": 42,
  "type": "cpu"
}
```

#### Response

201 Created

```json
{"message":"Metric received"}
```

---

### ✅ GET /api/metrics/summary?type=cpu

Returns aggregated metrics.

#### Example Response

```json
{
  "type": "cpu",
  "average_value": 42.0,
  "count": 1
}
```

✔ Uses Redis caching (TTL: 60 seconds)

---

### 🚦 Rate Limiting

Applied on:

POST /api/metrics

Rules:

* Limit: 5 requests / minute / IP
* Exceed → 429 Too Many Requests

#### Example Response

```json
{
  "detail": "Rate limit exceeded. Try again later."
}
```

---

### 🔥 GET /api/external-data

Protected by Circuit Breaker.

#### Possible Responses

Success:

```json
{"external_data":"success"}
```

Fallback:

```json
{"fallback":"Service unavailable, using fallback"}
```

---

## 🧠 Resilience Features

---

### ✅ Redis Caching

Summary endpoint responses cached using Redis for 60 seconds.

**Benefits:**

* Faster repeated responses
* Reduced computation

---

### ✅ Rate Limiting (Redis)

Implemented using:

* Redis INCR
* Redis EXPIRE

Protects API from abuse / overload.

---

### ✅ Circuit Breaker Pattern

States:

* CLOSED → Normal operation
* OPEN → Fail fast, return fallback
* HALF-OPEN → Test recovery

Improves fault tolerance.

---

## 🐳 Docker Services

Defined in docker-compose.yml:

* FastAPI App
* Redis

---

## 👩‍💻 Tech Stack

* FastAPI
* Redis
* Docker
* Python
