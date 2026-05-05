# Personal Learning Agent - API Documentation

Dokumentasi ini berisi detail seluruh *endpoint* REST API yang diekspos oleh FastAPI backend. Gunakan dokumentasi ini sebagai panduan utama untuk menghubungkan aplikasi *frontend* (React Native) dengan *backend*.

---

## 📋 Daftar Isi
1. [Base URL](#base-url)
2. [Health Check](#health-check)
3. [User Management](#user-management)
4. [Roadmap & Planning](#roadmap--planning)
5. [Study & Progress Tracking](#study--progress-tracking)
6. [Quizzes & Assessments](#quizzes--assessments)
7. [Learning Resources](#learning-resources)
8. [AI Tutor & Chat](#ai-tutor--chat)

---

## Base URL
Saat pengembangan lokal, *backend* secara *default* berjalan di:
```text
http://127.0.0.1:8000
```
*(Ganti dengan IP *local network* jika melakukan pengujian melalui *device* fisik React Native).*

---

## Health Check

### GET `/api/health`
Mengecek status kesehatan server dan arsitektur agent.

**Response:** `200 OK`
```json
{
  "status": "ok",
  "version": "2.0.0",
  "model": "meta-llama/llama-4-scout-17b-16e-instruct",
  "agents": ["supervisor", "planner", "researcher", "tutor"]
}
```

---

## User Management

### POST `/api/users`
Membuat profil pengguna baru.

**Request Body:** `application/json`
```json
{
  "name": "Andi Pratama",
  "email": "andi@example.com",
  "learning_style": "visual", 
  "knowledge_level": "beginner",
  "preferences": {}
}
```
*(Notes: `learning_style` bisa berupa: `visual`, `auditory`, `kinesthetic`, `reading_writing`. `knowledge_level` bisa berupa: `beginner`, `intermediate`, `advanced`, `expert`)*

**Response:** `201 Created`
```json
{
  "id": "uuid-string",
  "name": "Andi Pratama",
  "email": "andi@example.com",
  "learning_style": "visual",
  "knowledge_level": "beginner",
  "preferences": {},
  "created_at": "2025-05-04T10:00:00Z"
}
```

### GET `/api/users/{user_id}`
Mengambil data profil pengguna berdasarkan ID.

**Response:** `200 OK` (Format respons sama seperti POST `/api/users`)

### PUT `/api/users/{user_id}`
Memperbarui preferensi dan gaya belajar pengguna.

**Request Body:** `application/json`
```json
{
  "learning_style": "auditory",
  "knowledge_level": "intermediate",
  "preferences": {"notifications_enabled": true}
}
```

---

## Roadmap & Planning

### POST `/api/roadmap`
Menghasilkan roadmap belajar yang dipersonalisasi menggunakan Planner Agent dan menyimpannya secara otomatis ke database.

**Request Body:** `application/json`
```json
{
  "goal": "Menjadi Backend Developer Python",
  "duration": "3 bulan",
  "level": "beginner",
  "hours_per_day": 2.0
}
```

**Response:** `200 OK`
```json
{
  "roadmap": "Markdown text berisi struktur roadmap secara lengkap...",
  "goal": "Menjadi Backend Developer Python",
  "duration": "3 bulan",
  "level": "beginner"
}
```

### GET `/api/users/{user_id}/roadmaps`
Mendapatkan semua roadmap yang pernah di-generate oleh pengguna.

**Response:** `200 OK`
```json
[
  {
    "id": "uuid-string",
    "user_id": "uuid-string",
    "goal": "Menjadi Backend Developer Python",
    "duration": "3 bulan",
    "level": "beginner",
    "hours_per_day": 2.0,
    "content": "Markdown content...",
    "status": "active",
    "created_at": "2025-05-04T10:05:00Z"
  }
]
```

### POST `/api/schedule`
Membuat jadwal harian spesifik dari *roadmap* yang ada.

**Request Body:** `application/json`
```json
{
  "roadmap_id": "uuid-string", 
  "hours_per_day": 2.0,
  "preferred_time": "malam"
}
```
*(Catatan: Bisa mengirim `roadmap_id` untuk membaca DB, ATAU `roadmap` berisi teks roadmap jika belum disimpan).*

**Response:** `200 OK`
```json
{
  "schedule": "Markdown jadwal belajar harian...",
  "roadmap_id": "uuid-string"
}
```

---

## Study & Progress Tracking

### GET `/api/users/{user_id}/progress`
Mendapatkan metrik ringkasan kemajuan pengguna (*dashboard stats*).

**Response:** `200 OK`
```json
{
  "user_id": "uuid-string",
  "total_topics": 20,
  "completed_topics": 5,
  "completion_percent": 25.0,
  "total_study_hours": 14.5,
  "streak_days": 3,
  "weak_areas": ["REST API", "Database Indexing"]
}
```

### POST `/api/users/{user_id}/progress`
Memperbarui status pengerjaan dari suatu topik di dalam roadmap.

**Request Body:** `application/json`
```json
{
  "topic_id": "uuid-string",
  "status": "completed", 
  "notes": "Mudah dipahami",
  "time_spent_hours": 1.5
}
```
*(Notes: `status` bisa berupa: `in_progress`, `completed`, `skipped`)*

**Response:** `201 Created`
```json
{
  "success": true,
  "entry_id": "1"
}
```

### POST `/api/users/{user_id}/study-sessions`
Mencatat log waktu sesi belajar manual.

**Request Body:** `application/json`
```json
{
  "user_id": "uuid-string",
  "duration_hours": 2.5,
  "notes": "Belajar membuat endpoint FastAPI"
}
```

---

## Quizzes & Assessments

### POST `/api/quiz`
Generate kuis adaptif. Otomatis menghindari pertanyaan berulang jika `user_id` diisi.

**Request Body:** `application/json`
```json
{
  "topic": "HTTP Basics",
  "level": "beginner",
  "num_questions": 5,
  "quiz_type": "mcq",
  "weak_areas": ["GET vs POST"],
  "user_id": "uuid-string"
}
```
*(Notes: `quiz_type` mendukung: `mcq`, `true_false`, `fill_blank`, `code_challenge`, `mixed`)*

**Response:** `200 OK`
```json
{
  "quiz": "{\"quiz_title\": \"HTTP Basics\", \"questions\": [...]}", 
  "topic": "HTTP Basics",
  "num_questions": 5
}
```
*(Notes: Format `quiz` berupa string JSON yang harus di `JSON.parse()` di sisi frontend).*

### POST `/api/quiz/submit`
Menyerahkan hasil kuis. Secara otomatis memicu Adaptive Engine untuk `Level Up` topik (>80%) atau rekomendasi remedial (<60%).

**Request Body:** `application/json`
```json
{
  "user_id": "uuid-string",
  "topic_name": "HTTP Basics",
  "level": "beginner",
  "total_questions": 5,
  "correct_answers": 4,
  "quiz_content": "{...}",
  "user_answers": "{...}",
  "topic_id": "uuid-string-opsional"
}
```

**Response:** `201 Created`
```json
{
  "id": "uuid-string",
  "topic_name": "HTTP Basics",
  "level": "beginner",
  "total_questions": 5,
  "correct_answers": 4,
  "score_percent": 80.0,
  "created_at": "2025-05-04T12:00:00Z"
}
```

### GET `/api/users/{user_id}/quiz-history`
Mendapatkan histori skor seluruh kuis yang pernah diambil pengguna.

**Response:** `200 OK`
```json
[
  {
    "id": "uuid-string",
    "topic_name": "HTTP Basics",
    "level": "beginner",
    "total_questions": 5,
    "correct_answers": 4,
    "score_percent": 80.0,
    "created_at": "2025-05-04T12:00:00Z"
  }
]
```

---

## Learning Resources

### POST `/api/resources`
Pencarian bahan ajar (Google/DuckDuckGo + Web Scraping). Secara otomatis me-*load* teks artikel ke otak RAG/Vector DB jika `scrape_content` aktif di sisi *backend*.

**Request Body:** `application/json`
```json
{
  "topic": "FastAPI Validation",
  "level": "beginner",
  "format_preference": "video"
}
```
*(Notes: `format_preference` mendukung: `article`, `video`, `course`, `documentation`, `book`, `all`)*

**Response:** `200 OK`
```json
{
  "resources": "Markdown table output yang berisi link dan curasi materi...",
  "topic": "FastAPI Validation"
}
```

---

## AI Tutor & Chat

### POST `/api/chat`
*Endpoint* utama untuk interaksi teks bebas. *Routing* di-handle langsung oleh **Supervisor Agent**.

**Request Body:** `application/json`
```json
{
  "message": "Bantu saya belajar hari ini",
  "user_id": "uuid-string",
  "learning_context": {}
}
```

**Response:** `200 OK`
```json
{
  "response": "Halo! Mari kita mulai. Menurut roadmap-mu hari ini kita belajar...",
  "agent_used": "planner"
}
```

### POST `/api/rag/upload`
Upload dokumen pribadi (PDF/TXT) ke Vector DB untuk dibaca oleh Tutor Agent. Endpoint ini menggunakan `multipart/form-data`.

**Request Form Data:**
- `file`: (File obj) — *Hanya menerima tipe mime application/pdf atau teks.*

**Response:** `200 OK`
```json
{
  "success": true,
  "message": "Document 'materi.pdf' berhasil diupload dan diproses.",
  "document_count": 45
}
```

### POST `/api/rag/query`
Bertanya spesifik kepada dokumen/materi yang telah dikumpulkan. (Panggilan langsung ke RAG Tutor, mem-bypass Supervisor).

**Request Body:** `application/json`
```json
{
  "question": "Dari PDF materi tadi, apa fungsi dari Dependency Injection?",
  "current_topic": "FastAPI Dependencies",
  "user_id": "uuid-string"
}
```

**Response:** `200 OK`
```json
{
  "answer": "Berdasarkan dokumen yang kamu upload, Dependency Injection berfungsi untuk...\n[Sumber: materi.pdf]",
  "sources_used": true
}
```