# Personal Learning Agent
## Product Requirements Document (PRD)

> **Versi:** 2.0 | **Tanggal:** April 2025 | **Status:** Draft — Internal Review
> **Platform:** Android & iOS — React Native Application
> **Confidential — For Internal Use Only**

---

## Daftar Isi

- [Personal Learning Agent](#personal-learning-agent)
  - [Product Requirements Document (PRD)](#product-requirements-document-prd)
  - [Daftar Isi](#daftar-isi)
  - [1. Ringkasan Eksekutif](#1-ringkasan-eksekutif)
  - [2. Latar Belakang \& Problem Statement](#2-latar-belakang--problem-statement)
    - [2.1 Masalah yang Diselesaikan](#21-masalah-yang-diselesaikan)
    - [2.2 Solusi yang Ditawarkan](#22-solusi-yang-ditawarkan)
  - [3. Tujuan Produk](#3-tujuan-produk)
    - [3.1 Business Goals](#31-business-goals)
    - [3.2 User Goals](#32-user-goals)
  - [4. Target Pengguna](#4-target-pengguna)
    - [Persona 1: The Ambitious Switcher](#persona-1-the-ambitious-switcher)
    - [Persona 2: The Upskiller](#persona-2-the-upskiller)
  - [5. Fitur Utama \& Agent Workflow](#5-fitur-utama--agent-workflow)
    - [5.1 Dynamic Roadmap Generation](#51-dynamic-roadmap-generation)
    - [5.2 Resource Aggregation \& Curation](#52-resource-aggregation--curation)
    - [5.3 Smart Schedule Generation](#53-smart-schedule-generation)
    - [5.4 Progress Tracking](#54-progress-tracking)
    - [5.5 Adaptive Planning *(Fitur Kunci)*](#55-adaptive-planning-fitur-kunci)
    - [5.6 Interactive Quiz Generator](#56-interactive-quiz-generator)
    - [5.7 RAG Tutor](#57-rag-tutor)
  - [6. Arsitektur Sistem](#6-arsitektur-sistem)
    - [6.1 Overview Arsitektur](#61-overview-arsitektur)
    - [6.2 Backend — Multi-Agent Orchestration](#62-backend--multi-agent-orchestration)
    - [6.3 React Native Frontend](#63-react-native-frontend)
    - [6.4 Agent Tools — Spesifikasi Lengkap](#64-agent-tools--spesifikasi-lengkap)
  - [7. User Stories \& Acceptance Criteria](#7-user-stories--acceptance-criteria)
  - [8. Non-Functional Requirements](#8-non-functional-requirements)
    - [8.1 Performance](#81-performance)
    - [8.2 Keamanan](#82-keamanan)
    - [8.3 Offline Support](#83-offline-support)
    - [8.4 Skalabilitas](#84-skalabilitas)
  - [9. Roadmap Pengembangan](#9-roadmap-pengembangan)
  - [10. Metrik Keberhasilan](#10-metrik-keberhasilan)
  - [11. Risiko \& Mitigasi](#11-risiko--mitigasi)
  - [12. Open Questions](#12-open-questions)
  - [Appendix: Glosarium](#appendix-glosarium)
- [Appendix: Glosarium](#appendix-glosarium)

---

## 1. Ringkasan Eksekutif

**Personal Learning Agent (PLA)** adalah aplikasi Android & iOS berbasis AI yang berfungsi sebagai mentor belajar adaptif dan personal. Berbeda dari aplikasi e-learning konvensional yang menyediakan kurikulum statis, PLA menggunakan pendekatan **agentic** — sistem yang secara mandiri merencanakan, mengeksekusi, memantau, dan menyesuaikan rencana belajar berdasarkan kondisi nyata pengguna.

Produk ini menyasar individu yang ingin belajar skill baru secara mandiri (*self-directed learning*) namun kesulitan dalam hal perencanaan yang terstruktur, konsistensi belajar, dan adaptasi ketika menghadapi hambatan.

| Atribut | Detail |
|---|---|
| **Platform** | Android & iOS — React Native (min. Android SDK 24 / iOS 13) |
| **Core AI Stack** | LangChain + **Groq API** (Llama 3 / Mixtral) + Tool Calling |
| **Frontend Stack** | React Native (TypeScript) + Expo |
| **Fitur Baru v2.0** | Interactive Quiz Generator + RAG Tutor (Retrieval-Augmented Generation) |

---

## 2. Latar Belakang & Problem Statement

### 2.1 Masalah yang Diselesaikan

Sebagian besar orang yang ingin belajar skill baru secara mandiri menghadapi lima hambatan utama:

1. **Rencana belajar yang tidak realistis** — dibuat sekali di awal, tidak pernah di-update ketika kondisi berubah.
2. **Kebingungan mencari resource terbaik** — terlalu banyak pilihan di internet, tidak tahu mana yang tepat untuk level dan tujuan spesifik.
3. **Tidak ada feedback loop** — tidak ada yang memberitahu apakah mereka on track, terlalu cepat, atau tertinggal.
4. **Belajar pasif tanpa verifikasi pemahaman** — membaca atau menonton tanpa mekanisme untuk mengetes apakah materi benar-benar dipahami.
5. **Pertanyaan teknis tidak terjawab** — tidak ada tutor yang bisa ditanya langsung tentang isi materi yang sedang dipelajari.

### 2.2 Solusi yang Ditawarkan

PLA hadir sebagai *learning partner* yang bersifat adaptif dan aktif. Alih-alih sekadar menyediakan konten, PLA:

- Membangun roadmap yang dipersonalisasi berdasarkan goal, durasi, dan level pengguna.
- Secara proaktif mencari dan mengkurasi resource belajar yang relevan.
- Memantau progress secara berkala dan memberikan insight actionable.
- Menyesuaikan jadwal dan materi secara otomatis ketika pengguna tertinggal atau justru melaju lebih cepat dari rencana.
- Menghasilkan **quiz interaktif otomatis** untuk setiap topik yang dipelajari, memastikan pemahaman terukur.
- Menyediakan **RAG Tutor** — AI yang dapat menjawab pertanyaan berdasarkan konteks materi yang sedang dipelajari pengguna.

---

## 3. Tujuan Produk

### 3.1 Business Goals

1. Menjadi aplikasi belajar adaptif cross-platform (Android & iOS) terdepan di pasar Indonesia.
2. Mencapai DAU (Daily Active User) sebesar **10.000** dalam 6 bulan pertama pasca-launch.
3. Menghasilkan retensi 30 hari minimal **40%** (benchmark industri e-learning: 25–30%).

### 3.2 User Goals

1. Pengguna dapat menyelesaikan roadmap belajar sesuai target waktu yang ditetapkan.
2. Pengguna tidak perlu repot mencari resource sendiri — semuanya sudah dikurasi.
3. Pengguna memiliki visibilitas penuh atas progress mereka dan tahu langkah berikutnya.
4. Pengguna dapat mengukur pemahaman mereka secara berkala lewat quiz interaktif yang relevan.
5. Pengguna dapat bertanya langsung kepada AI tutor tentang isi materi yang spesifik, mendapatkan jawaban yang kontekstual dan akurat.

---

## 4. Target Pengguna

### Persona 1: The Ambitious Switcher

| Atribut | Detail |
|---|---|
| **Usia** | 22–35 tahun |
| **Latar Belakang** | Fresh graduate atau profesional yang ingin ganti karir ke tech |
| **Goal Belajar** | Menjadi Backend Developer dalam 3 bulan |
| **Pain Point** | Tidak tahu harus mulai dari mana, mudah hilang motivasi |
| **Device** | Android mid-range atau iPhone entry-level, koneksi internet tidak selalu stabil |

### Persona 2: The Upskiller

| Atribut | Detail |
|---|---|
| **Usia** | 25–40 tahun |
| **Latar Belakang** | Profesional yang ingin menambah skill spesifik |
| **Goal Belajar** | Belajar topik tertentu (misal: Docker, System Design) |
| **Pain Point** | Waktu terbatas, perlu belajar efisien |
| **Device** | Android flagship atau iPhone, terbiasa dengan app produktivitas |

---

## 5. Fitur Utama & Agent Workflow

PLA dibangun dengan arsitektur **Multi-Agent System**, di mana alur kerja dibagi menjadi 4 agen spesifik yang memiliki tanggung jawab dan tools masing-masing:
- **Supervisor Agent:** Mengatur lalu lintas instruksi dan memutuskan agen mana yang selanjutnya bekerja.
- **Planner Agent:** Bertanggung jawab atas `generate_roadmap`, `create_schedule`, dan `adjust_plan`.
- **Researcher Agent:** Bertanggung jawab mencari materi pembelajaran (`search_learning_resources`).
- **Tutor Agent:** Bertanggung jawab menghasilkan kuis (`generate_quiz`) dan menjadi RAG tutor (`rag_tutor_query`).

---

### 5.1 Dynamic Roadmap Generation

**Deskripsi**
Agent membuat roadmap belajar yang sepenuhnya dipersonalisasi berdasarkan input pengguna. Roadmap bersifat dinamis — dapat diperbarui kapan saja berdasarkan perubahan kondisi.

**Agent Tool**
```
generate_roadmap(goal, duration, level)
```

**Input yang Dibutuhkan**
- `goal` — Apa yang ingin dicapai (contoh: "Menjadi Backend Developer")
- `duration` — Berapa lama waktu yang tersedia (contoh: 3 bulan)
- `level` — Tingkat keahlian saat ini (Beginner / Intermediate / Advanced)
- `hours_per_day` — Waktu belajar per hari (opsional, default 2 jam)

**Output**
- Roadmap terstruktur per minggu dengan topik dan sub-topik
- Estimasi waktu per topik
- Milestone checkpoint di setiap akhir fase

**Contoh Roadmap Output**

| Minggu | Topik | Sub-Topik & Durasi |
|---|---|---|
| Minggu 1–2 | HTTP & API Basics | HTTP methods (3 jam), Status codes (2 jam), REST API concepts (3 jam), Practice: build simple API (4 jam) |
| Minggu 3–4 | Node.js Fundamentals | Node.js runtime (2 jam), Express.js (4 jam), Middleware (3 jam), Error handling (3 jam) |
| Minggu 5–6 | Database Integration | SQL basics (4 jam), PostgreSQL setup (2 jam), ORM dengan Prisma (4 jam) |
| Minggu 7–8 | Authentication & Security | JWT (3 jam), OAuth basics (2 jam), API security best practices (3 jam) |
| Minggu 9–10 | Deployment & DevOps | Docker basics (4 jam), CI/CD pipeline (3 jam), Deploy ke cloud (3 jam) |
| Minggu 11–12 | Final Project | Capstone: Full REST API dengan semua konsep (16 jam) |

---

### 5.2 Resource Aggregation & Curation

**Deskripsi**
Agent secara aktif mencari, mengevaluasi, dan merangkum resource belajar terbaik untuk setiap topik. Resource tidak bersifat hardcoded — agent selalu mencari yang paling relevan dan terkini.

**Agent Tool**
```
search_learning_resources(topic, level, format_preference)
```

**Kriteria Seleksi Resource**
- Relevansi dengan topik dan level pengguna
- Rating dan review dari komunitas developer
- Kesegaran konten (prioritas resource terbaru)
- Format yang sesuai preferensi (artikel, video, dokumentasi resmi, course)
- Aksesibilitas (gratis diprioritaskan, berbayar diberi label)

**Contoh Output**

| Tipe | Contoh | Keterangan |
|---|---|---|
| Artikel | MDN Web Docs — HTTP Overview | Gratis, komprehensif, selalu updated |
| Video | Traversy Media — Node.js Crash Course | YouTube, gratis, cocok untuk pemula |
| Dokumentasi | Express.js Official Docs | Sumber primer, akurat, up-to-date |
| Course | The Odin Project — Backend Path | Gratis, project-based, komunitas aktif |

---

### 5.3 Smart Schedule Generation

**Deskripsi**
Agent mengubah roadmap menjadi jadwal harian dan mingguan yang konkret, disesuaikan dengan waktu belajar yang dideklarasikan pengguna.

**Agent Tool**
```
create_schedule(roadmap, available_hours_per_day, preferred_time)
```

**Fitur Jadwal**
- **Daily task** — Task spesifik untuk setiap hari
- **Weekly milestone** — Target yang harus dicapai di akhir minggu
- **Reminder system** — Notifikasi push sesuai jadwal belajar
- **Flexible scheduling** — Pengguna dapat meminta reschedule untuk hari tertentu

---

### 5.4 Progress Tracking

**Deskripsi**
Sistem tracking progress komprehensif dengan input manual dari pengguna dan analitik otomatis dari agent.

**Agent Tool**
```
update_progress(user_id, task_id, status, notes)
```

**Komponen Tracking**
- **Checklist harian** — Pengguna menandai task sebagai selesai / skip / in-progress
- **Progress percentage** — Kalkulasi otomatis berdasarkan task selesai vs total
- **Streak counter** — Berapa hari berturut-turut pengguna belajar
- **Time logging** — Estimasi waktu yang dihabiskan vs yang direncanakan
- **Completion history** — Log lengkap semua aktivitas belajar

---

### 5.5 Adaptive Planning *(Fitur Kunci)*

**Deskripsi**
Agent secara otomatis mendeteksi deviasi dari rencana dan mengambil tindakan penyesuaian tanpa perlu input manual dari pengguna.

**Agent Tool**
```
adjust_plan(user_id, current_progress, target_progress, trend_analysis)
```

**Skenario Adaptasi**

| Skenario | Deteksi | Aksi Agent |
|---|---|---|
| User tertinggal (slow) | Progress < 70% dari target setelah 3+ hari | Jadwal dipadatkan, materi non-esensial dipindahkan |
| User melaju cepat | Progress > 110% dari target secara konsisten | Materi advanced ditambahkan, topik bonus direkomendasikan |
| User skip berulang | Topik yang sama di-skip 2+ kali | Agent tanya alasan, tawarkan resource alternatif |
| User tidak aktif | Tidak ada aktivitas > 3 hari | Push notification reminder, jadwal di-extend otomatis |
| Deadline terancam | Proyeksi tidak selesai tepat waktu | Alert dini, opsi perpanjangan durasi atau penyempitan scope |

**Contoh Output Adaptive Insight**

```
📅 Week 1 Summary:
   - Belajar HTTP basics: ✅ Selesai (2.5 jam)
   - Practice: build simple API: ⏳ 60% selesai

📚 Resource yang Dikurasi:
   - MDN Web Docs: HTTP Methods (Artikel)
   - Traversy Media: REST API Crash Course (Video)

📊 Progress: 20% (Target minggu ini: 25%)

⚠️  Insight Agent:
   Kamu tertinggal ~2 hari dari target. Jadwal minggu
   depan telah disesuaikan: sesi belajar ditambah 30
   menit/hari. Topik bonus dipindahkan ke minggu 4.
```

---

### 5.6 Interactive Quiz Generator

**Deskripsi**
Setelah menyelesaikan setiap topik atau sub-topik, agent secara otomatis menghasilkan quiz interaktif yang dipersonalisasi. Quiz bukan template statis — setiap sesi menghasilkan soal yang berbeda, disesuaikan dengan level dan konten yang baru saja dipelajari. Powered by **Groq API** untuk response generation yang sangat cepat (sub-second latency).

**Agent Tool**
```
generate_quiz(topic, level, num_questions, quiz_type, user_weak_areas)
```

**Tipe Quiz yang Didukung**

| Tipe | Deskripsi | Cocok Untuk |
|---|---|---|
| **Multiple Choice (MCQ)** | 4 pilihan jawaban, 1 benar | Konsep dan definisi |
| **True/False** | Pernyataan dinilai benar atau salah | Validasi pemahaman dasar, cepat |
| **Fill in the Blank** | Kode atau kalimat dengan bagian yang dihilangkan | Syntax dan konsep spesifik |
| **Code Challenge** | Snippet kode dengan bug atau bagian yang harus dilengkapi | Topik programming |

**Mekanisme Kerja**

1. User menyelesaikan topik dan menandainya selesai di checklist.
2. Agent otomatis men-trigger `generate_quiz` untuk topik tersebut (atau user request manual).
3. Groq API menghasilkan soal + jawaban + penjelasan dalam **< 2 detik**.
4. User mengerjakan quiz dalam UI interaktif di app.
5. Hasil quiz disimpan ke profil user dan digunakan agent untuk adaptive planning.

**Adaptive Quiz Logic**

| Skor | Status | Aksi Agent |
|---|---|---|
| < 60% | ❌ Perlu remedial | Rekomendasikan review ulang + resource remedial |
| 60–80% | ⚠️ Sebagian paham | Tandai sub-topik yang perlu diulang berdasarkan soal yang salah |
| > 80% | ✅ Tuntas | Progress di-update, user lanjut ke topik berikutnya |

**Contoh Output Quiz**

```
Quiz: HTTP Basics — Level Beginner
────────────────────────────────────

Q1 [MCQ]: HTTP method manakah yang digunakan untuk
     membuat resource baru di server?
     A) GET   B) POST ✓   C) PUT   D) DELETE

Q2 [Fill Blank]: Status code _____ berarti resource
     tidak ditemukan.
     Jawaban: 404

Q3 [Code]: Temukan bug pada kode berikut:
     fetch('/api/users', { method: 'GETS' })   ← ❌
     Fix: 'GETS' → 'GET'                        ← ✓

📊 Hasil: 2/3 benar (67%) — Review sub-topik: HTTP Methods
```

---

### 5.7 RAG Tutor

**Deskripsi**
RAG Tutor adalah fitur AI tutor personal yang dapat menjawab pertanyaan pengguna berdasarkan konteks materi yang sedang dipelajari. Berbeda dari chatbot umum, RAG Tutor hanya menjawab berdasarkan dokumen dan resource yang relevan dengan roadmap user — sehingga jawaban selalu **akurat, kontekstual, dan tidak halusinasi**.

RAG (*Retrieval-Augmented Generation*) bekerja dengan dua tahap: pertama **retrieve** potongan dokumen yang relevan dari vector database, kemudian **generate** jawaban menggunakan Groq API berdasarkan konteks tersebut.

**Agent Tool**
```
rag_tutor_query(user_id, question, current_topic, session_history)
```

**Pipeline RAG**

```
User Question
     │
     ▼
[Embedding Model]  ──►  Question Vector
     │
     ▼
[ChromaDB Similarity Search]  ──►  Top-K Relevant Chunks
     │
     ▼
[Groq API — Llama 3 70B]
  Context: {retrieved chunks}
  Prompt:  {user question}
     │
     ▼
[Structured Answer + Source Citations]
     │
     ▼
UI Chat Interface
```

**Langkah Detail:**

1. User mengetik pertanyaan di chat interface RAG Tutor.
2. Pertanyaan di-embed menjadi vector menggunakan embedding model (`text-embedding-3-small`).
3. ChromaDB melakukan similarity search untuk menemukan potongan dokumen paling relevan.
4. Top-K dokumen (default: 5) diambil sebagai context.
5. Groq API (Llama 3 70B) menerima context + pertanyaan, menghasilkan jawaban yang akurat dan terstruktur.
6. Jawaban ditampilkan di UI beserta **sumber referensi** yang digunakan.

**Sumber Dokumen untuk RAG**

- Resource yang dikurasi oleh `search_learning_resources` (artikel, dokumentasi resmi).
- Konten dari roadmap aktif user yang sudah di-scrape dan di-chunk.
- Dokumen yang di-upload manual oleh user — PDF, teks *(fitur premium)*.
- Snippet dari video pembelajaran yang sudah di-transcribe otomatis.

**Batasan & Guardrails**

- RAG Tutor **hanya menjawab** pertanyaan yang berkaitan dengan topik dalam roadmap aktif user.
- Setiap jawaban menyertakan **source citation** agar user bisa melakukan verifikasi mandiri.
- Conversation history disimpan per sesi untuk mendukung follow-up question.
- Jika similarity score rendah (tidak ada dokumen relevan), tutor memberitahu user secara transparan daripada mengarang jawaban.

**Contoh Interaksi RAG Tutor**

```
RAG Tutor — Sesi: HTTP & REST API Basics
─────────────────────────────────────────

👤 User: Apa bedanya PUT dan PATCH dalam REST API?

🤖 Tutor: Berdasarkan dokumentasi yang sedang kamu pelajari:

   PUT menggantikan seluruh resource dengan data baru.
   PATCH hanya memperbarui field tertentu (partial update).

   Contoh: PUT /users/1 butuh semua field user dikirim,
   sedangkan PATCH /users/1 cukup kirim { email: '...' }.

   📎 Sumber: MDN Web Docs — HTTP Methods (chunk #4)

👤 User: Kapan sebaiknya pakai PATCH bukan PUT?

🤖 Tutor: PATCH lebih efisien ketika resource punya banyak
   field dan kamu hanya ingin update sebagian kecil...

   📎 Sumber: REST API Best Practices Guide (chunk #12)
```

---

## 6. Arsitektur Sistem

### 6.1 Overview Arsitektur

PLA menggunakan arsitektur tiga lapis:

```
┌─────────────────────────────────────────────┐
│         React Native (TypeScript + Expo)     │  ← Frontend
│         Android & iOS                        │
└────────────────────┬────────────────────────┘
                     │ HTTPS / WebSocket
┌────────────────────▼────────────────────────┐
│         FastAPI Backend                      │  ← Backend Agent
│         LangChain + Groq API                 │
│         7 Agent Tools                        │
└───────┬─────────────────────┬───────────────┘
        │                     │
┌───────▼──────┐    ┌─────────▼──────────────┐
│  PostgreSQL  │    │  ChromaDB (Vector DB)  │  ← Data Layer
│  Redis Cache │    │  Groq API / Embedding  │
└──────────────┘    └────────────────────────┘
```

Penggunaan **Groq API** dipilih sebagai LLM provider utama karena menawarkan inferensi yang sangat cepat (sub-second) dengan biaya yang jauh lebih efisien dibandingkan OpenAI.

---

### 6.2 Backend — Multi-Agent Orchestration

| Komponen | Teknologi | Fungsi |
|---|---|---|
| Agent Orchestration | **LangGraph + LangChain** (Python) | Mengelola alur kerja multi-agent, state routing (Supervisor, Planner, Researcher, Tutor), dan memory |
| LLM Engine | **Groq API** — Llama 3 70B / Mixtral 8x7B | Ultra-fast inference untuk roadmap, quiz, RAG, dan adaptive planning |
| Embedding Model | text-embedding-3-small / nomic-embed | Mengubah teks dokumen menjadi vector untuk RAG pipeline |
| Tool Layer | Custom Python Functions | Tools dikelompokkan ke masing-masing spesialisasi agent |
| Vector DB | ChromaDB (self-hosted) / Pinecone | Menyimpan embedding dokumen untuk RAG retrieval dan resource curation |
| Relational DB | PostgreSQL | User data, progress history, roadmap, quiz scores, chat history |
| Cache Layer | Redis | Caching Groq responses dan embedding yang sering diakses |
| Document Processor | LangChain TextSplitter + PyMuPDF | Chunking dan preprocessing dokumen untuk RAG pipeline |
| API Gateway | FastAPI | REST + WebSocket endpoint untuk komunikasi dengan React Native client |

---

### 6.3 React Native Frontend

| Komponen | Teknologi | Keterangan |
|---|---|---|
| Language | TypeScript | Type-safe JS, standar industri React Native |
| Framework | React Native + Expo | Cross-platform Android & iOS, iterasi cepat dengan Expo Go |
| Architecture | Feature-based + Clean Architecture | Separation of concerns, scalable folder structure |
| UI Library | React Native Paper / NativeWind | Material Design 3 components + Tailwind-style styling |
| State Management | Zustand + React Query | Lightweight global state + server state & caching |
| Navigation | React Navigation v6 | Stack, Tab, dan Drawer navigator |
| Networking | Axios + React Query | HTTP client dengan automatic retry dan caching |
| Local Storage | MMKV + SQLite (expo-sqlite) | Performa tinggi untuk offline access jadwal & progress |
| Push Notification | Expo Notifications + FCM/APNs | Reminder dan adaptive alerts untuk Android & iOS |
| DI / Config | React Context + env vars | Dependency management dan environment configuration |

---

### 6.4 Agent Tools — Spesifikasi Lengkap

Spesifikasi 7 core tools yang dikelompokkan berdasarkan agent pemiliknya:

**1. Planner Agent Tools**
| Tool | Input | Output |
|---|---|---|
| `generate_roadmap` | `goal: str, duration: int, level: str` | JSON roadmap dengan weeks, topics, milestones |
| `create_schedule` | `roadmap: JSON, hours_per_day: float, preferred_time: str` | Daily/weekly schedule dalam format calendar JSON |
| `adjust_plan` | `user_id: str, progress_data: JSON` | Adjusted roadmap + insight message untuk user |

**2. Researcher Agent Tools**
| Tool | Input | Output |
|---|---|---|
| `search_learning_resources` | `topic: str, level: str, format: list[str]` | List resource dengan title, URL, type, summary, rating |

**3. Tutor Agent Tools**
| Tool | Input | Output |
|---|---|---|
| `generate_quiz` | `topic: str, level: str, num_questions: int, quiz_type: str, weak_areas: list` | List soal dengan jawaban, penjelasan, dan metadata difficulty |
| `rag_tutor_query` | `user_id: str, question: str, current_topic: str, session_history: list` | Jawaban kontekstual + source citations dari vector DB |

*(Note: `update_progress` biasanya dipanggil dari API gateway, bisa menjadi bagian dari global state updater atau Planner Agent).*

---

## 7. User Stories & Acceptance Criteria

| User Story | Acceptance Criteria |
|---|---|
| Sebagai **pengguna baru**, saya ingin membuat roadmap belajar berdasarkan goal saya, sehingga saya tahu harus belajar apa dan dalam urutan apa. | Roadmap terbentuk dalam < 30 detik. Memiliki minimal 4 fase dengan topik yang logis dan terurut. |
| Sebagai **pengguna**, saya ingin mendapatkan resource belajar yang sudah dikurasi untuk setiap topik, sehingga saya tidak perlu googling sendiri. | Setiap topik memiliki minimal 3 resource dari sumber berbeda. Resource dapat diakses langsung dari app. |
| Sebagai **pengguna**, saya ingin melihat progress harian saya secara visual, sehingga saya bisa mengetahui apakah saya on track. | Dashboard menampilkan progress % yang akurat. Streak counter ter-update setiap hari. Grafik tersedia per minggu. |
| Sebagai **pengguna yang tertinggal**, saya ingin jadwal saya disesuaikan secara otomatis, sehingga saya masih bisa mencapai target meski agak terlambat. | Agent mendeteksi keterlambatan > 2 hari dan otomatis adjust jadwal. User mendapat notifikasi dan penjelasan perubahan. |
| Sebagai **pengguna yang belajar lebih cepat**, saya ingin mendapat materi tambahan yang lebih advanced, sehingga waktu belajar saya tidak terbuang. | Agent mendeteksi user ahead of schedule dan menawarkan materi bonus dalam 24 jam. User dapat menerima atau menolak. |
| Sebagai **pengguna yang baru menyelesaikan topik**, saya ingin mengerjakan quiz interaktif untuk mengukur pemahaman saya sebelum lanjut. | Quiz muncul otomatis setelah topik selesai (< 2 detik). Minimal 5 soal dengan tipe bervariasi. Skor dan feedback ditampilkan langsung. Hasil quiz mempengaruhi adaptive planning. |
| Sebagai **pengguna yang kebingungan tentang konsep tertentu**, saya ingin bertanya kepada AI tutor yang memahami konteks materi saya. | RAG Tutor menjawab dalam < 3 detik. Setiap jawaban menyertakan sumber referensi. Mempertahankan konteks dalam satu sesi. Memberikan pesan jelas jika pertanyaan di luar scope materi. |

---

## 8. Non-Functional Requirements

### 8.1 Performance

| Metrik | Target |
|---|---|
| Generate roadmap | < 30 detik |
| Load dashboard | < 2 detik |
| Fetch resource dari cache | < 500ms |
| Generate quiz (Groq API) | < 2 detik per set soal |
| RAG Tutor menjawab | < 3 detik (termasuk retrieval + generation) |
| Koneksi minimum | Harus berfungsi di koneksi 3G |

### 8.2 Keamanan

- Semua komunikasi menggunakan **HTTPS / TLS 1.3**
- Data user dienkripsi di database (**AES-256**)
- Token autentikasi menggunakan JWT dengan expiry 24 jam
- LLM prompt tidak boleh menyertakan data sensitif user

### 8.3 Offline Support

- Jadwal dan progress dapat diakses tanpa koneksi internet
- Checklist dapat diupdate secara offline dan di-sync ketika koneksi tersedia
- Resource yang sudah dikurasi dapat di-bookmark untuk akses offline

### 8.4 Skalabilitas

- Backend harus mampu menangani **10.000 concurrent users**
- Groq API calls di-cache untuk mengurangi biaya dan latency
- Database menggunakan connection pooling

---

## 9. Roadmap Pengembangan

| Fase | Durasi | Deliverable |
|---|---|---|
| **Fase 1: Foundation** | Minggu 1–4 | Setup backend (FastAPI + LangChain + Groq API), Database schema (PostgreSQL + ChromaDB), React Native + Expo project setup, Basic auth |
| **Fase 2: Core Agent** | Minggu 5–8 | Implementasi 5 agent tools utama, Roadmap generation UI, Resource fetching & display, Basic progress tracking, Integrasi Groq API untuk semua LLM calls |
| **Fase 3: Quiz & RAG** | Minggu 9–10 | Implementasi `generate_quiz` tool, Quiz UI interaktif (MCQ, Fill Blank, Code), RAG pipeline setup (embedding + ChromaDB), RAG Tutor chat UI, Ingest dokumen otomatis ke vector DB |
| **Fase 4: Adaptive Engine** | Minggu 11–12 | Implementasi `adjust_plan` dengan data quiz scores, Push notification system, Offline support (expo-sqlite), Adaptive insight UI dengan quiz analytics |
| **Fase 5: Polish & Launch** | Minggu 13–14 | UI/UX polish, Performance optimization, Beta testing (50 users), Bug fixing, Soft launch Google Play & App Store |

**Total estimasi pengembangan: 14 minggu (~3.5 bulan)**

---

## 10. Metrik Keberhasilan

Target diukur pada **6 bulan pasca-launch**:

| Metrik | Target |
|---|---|
| Daily Active Users (DAU) | 10.000 pengguna |
| Day-30 Retention | ≥ 40% |
| Roadmap Completion Rate | ≥ 35% user menyelesaikan roadmap |
| Avg. Session Duration | ≥ 20 menit/sesi |
| NPS Score | ≥ 50 |
| Agent Response Accuracy | ≥ 85% (berdasarkan user feedback) |
| **Quiz Attempt Rate** | ≥ 70% user mengerjakan quiz setelah topik selesai |
| **Quiz Average Score** | ≥ 65% (indikator materi dipahami dengan baik) |
| **RAG Tutor Satisfaction** | ≥ 80% rating "helpful" dari user feedback per jawaban |
| Crash-free Rate | ≥ 99.5% |
| Avg. Quiz Generation Time | < 2 detik (p95, via Groq API) |
| Avg. RAG Response Time | < 3 detik (p95, termasuk retrieval) |

---

## 11. Risiko & Mitigasi

| Risiko | Probabilitas | Mitigasi |
|---|---|---|
| Biaya LLM API tinggi saat scale | **Rendah** (dengan Groq) | Groq jauh lebih murah dari OpenAI. Tetap implement aggressive caching dan batching. |
| Kualitas roadmap tidak konsisten | Sedang | Prompt engineering yang ketat, validasi output dengan Pydantic schema, human review untuk edge cases. |
| Latency tinggi pada response agent | **Rendah** (dengan Groq) | Groq ~10x lebih cepat dari OpenAI. Tetap gunakan streaming response dan skeleton UI. |
| User tidak update progress secara manual | Tinggi | Gamifikasi (streak, badge), reminder smart, checklist 1-tap, quiz completion otomatis trigger progress update. |
| Resource yang dikurasi sudah outdated | Sedang | Re-fetch resource periodik (weekly), indicator tanggal resource, allow user report broken links. |
| Kualitas soal quiz tidak relevan atau salah difficulty | Sedang | Few-shot prompting dengan contoh soal berkualitas, validasi schema output Pydantic, user dapat report soal buruk (thumbs down), analitik skor untuk kalibrasi difficulty. |
| RAG menjawab dengan informasi yang salah (hallucination) | Sedang | Hanya generate dari retrieved context (bukan memori model), source citation wajib ditampilkan, set confidence threshold — jika similarity score rendah, tolak menjawab dan beri tahu user. |
| ChromaDB tidak scalable di production | Sedang | Mulai dengan ChromaDB untuk development, siapkan migration path ke Pinecone atau Weaviate untuk production scale. |

---

## 12. Open Questions

- [ ] Apakah PLA akan mendukung multiple roadmap aktif secara bersamaan per user, atau hanya satu roadmap pada satu waktu?
- [ ] Bagaimana strategi monetisasi? Freemium (roadmap + quiz gratis, RAG Tutor unlimited untuk premium), subscription, atau sekali bayar?
- [ ] Apakah akan ada fitur komunitas (forum, study group, leaderboard quiz) dalam v1, atau ini masuk scope v2?
- [ ] Model Groq mana yang paling optimal per use-case? Perlu evaluasi: **Llama 3 70B** vs **Mixtral 8x7B** untuk quiz generation vs RAG tutor vs roadmap planning.
- [ ] Apakah user dapat mengupload dokumen sendiri (PDF, catatan) ke RAG Tutor? Ini berimplikasi pada storage cost dan content moderation.
- [ ] Apakah progress tracking perlu integrasi dengan external tools (GitHub commit, Notion, dll) untuk verifikasi otomatis?
- [ ] Bagaimana menangani rate limit Groq API saat traffic spike? Perlu evaluasi fallback ke model lain atau antrian request.

---

## Appendix: Glosarium

| Istilah | Definisi |
|---|---|
| **Agent** | Sistem AI yang dapat merencanakan dan mengeksekusi serangkaian tindakan secara otonom untuk mencapai tujuan tertentu. |
| **Tool Calling** | Kemampuan LLM untuk memanggil fungsi eksternal (tools) sebagai bagian dari proses reasoning-nya. |
| **LangChain** | Framework Python untuk membangun aplikasi berbasis LLM dengan dukungan agent, tools, dan memory. |
| **Groq API** | Layanan inferensi LLM dengan hardware khusus (LPU) yang menawarkan kecepatan hingga 10x lebih cepat dari GPU standar, dengan latensi sub-second. |
| **RAG** *(Retrieval-Augmented Generation)* | Teknik yang menggabungkan pencarian dokumen relevan dari vector database dengan kemampuan generasi teks LLM, menghasilkan jawaban yang akurat dan berbasis sumber nyata. |
| **Vector Database** | Database yang menyimpan representasi matematis (embedding) dari teks, memungkinkan pencarian berdasarkan kemiripan semantik bukan keyword matching. |
| **Embedding** | Representasi numerik (vektor) dari teks yang menangkap makna semantiknya. Teks yang bermakna serupa akan menghasilkan vektor yang berdekatan. |
| **Similarity Search** | Proses mencari dokumen yang paling relevan dengan query berdasarkan kedekatan vektor embedding. |
| **Dynamic Roadmap** | Rencana belajar yang dapat berubah dan beradaptasi berdasarkan kondisi nyata pengguna, berbeda dari template statis. |
| **Adaptive Planning** | Kemampuan sistem untuk secara otomatis menyesuaikan rencana ketika mendeteksi deviasi dari target, termasuk data quiz dan performa belajar. |
| **DAU** | *Daily Active Users* — jumlah pengguna unik yang membuka dan menggunakan aplikasi dalam satu hari. |
| **p95 Latency** | Waktu respons yang dialami oleh 95% request. Digunakan untuk mengukur performa sistem di kondisi normal. |

---

*PRD v2.0 — Personal Learning Agent | Confidential*
