# Personal Learning Agent
## Design Requirements Document (DRD)

> **Versi:** 1.0 | **Tanggal:** April 2025 | **Status:** Draft
> **Platform:** Android & iOS — React Native + Expo
> **Design System:** Material Design 3 + Custom PLA Design Language

---

## Daftar Isi

1. [Design Philosophy](#1-design-philosophy)
2. [Color System](#2-color-system)
3. [Typography](#3-typography)
4. [Spacing & Grid](#4-spacing--grid)
5. [Icon System](#5-icon-system)
6. [Component Library](#6-component-library)
7. [Navigation Architecture](#7-navigation-architecture)
8. [Light & Dark Mode](#8-light--dark-mode)
9. [Screen Designs](#9-screen-designs)
10. [Motion & Animation](#10-motion--animation)
11. [Accessibility](#11-accessibility)
12. [Design Tokens](#12-design-tokens)

---

## 1. Design Philosophy

### 1.1 Prinsip Desain

Personal Learning Agent didesain berdasarkan empat prinsip utama:

| Prinsip | Deskripsi |
|---|---|
| **Clarity First** | Informasi belajar yang kompleks disajikan secara bersih dan mudah dicerna. Tidak ada visual noise yang mengganggu fokus pengguna. |
| **Progress as Motivation** | Visual progress yang jelas dan memuaskan mendorong pengguna untuk terus belajar. Setiap pencapaian dirayakan. |
| **Calm Intelligence** | AI yang terasa cerdas namun tidak menakutkan. Interface ramah, bersih, dan terasa seperti teman belajar. |
| **Adaptive Comfort** | Light/dark mode yang terasa natural di setiap kondisi pencahayaan. Tidak ada elemen yang melelahkan mata. |

### 1.2 Look & Feel

- **Tone Visual:** Clean modern dengan sentuhan warmth — bukan korporat dingin, bukan pula terlalu playful.
- **Inspirasi:** Linear App × Google Material You × Notion
- **Kata Kunci:** Trustworthy, Focused, Energizing, Smart

---

## 2. Color System

### 2.1 Brand Colors

Warna utama adalah **Blue** yang terinspirasi dari Google Blue — familiar, trustworthy, dan energizing.

```
Primary Blue Family
───────────────────────────────────────────────────
Blue 50    #E8F0FE   Background tint, subtle fills
Blue 100   #C5D8FC   Hover states, light fills
Blue 200   #93BAFF   Active states, chips
Blue 300   #5294FF   Secondary actions
Blue 400   #2979FF   Interactive elements
Blue 500   #1A73E8   PRIMARY — buttons, links, accents  ← Brand Blue
Blue 600   #1557B0   Pressed states
Blue 700   #0D47A1   Dark accents
Blue 800   #093782   Deep emphasis
Blue 900   #041F5C   Darkest — headlines (dark mode)
```

### 2.2 Semantic Colors

```
Semantic Palette
───────────────────────────────────────────────────────────────
Success Green   #34A853   Completed tasks, correct answers
Warning Amber   #FBBC04   Behind schedule, alerts
Error Red       #EA4335   Wrong answers, critical errors
Info Blue       #4285F4   Informational messages, hints

Surface Teal    #00ACC1   RAG Tutor accent color
Quiz Purple     #7C4DFF   Quiz Generator accent color
Progress Coral  #FF6D00   Streak counter, milestones
```

### 2.3 Neutral Palette

```
Neutral Gray Family
─────────────────────────────────────────────────────────
Gray 50    #F8F9FA   Page background (light mode)
Gray 100   #F1F3F4   Card background (light mode)
Gray 200   #E8EAED   Dividers, input borders
Gray 300   #DADCE0   Disabled elements
Gray 400   #BDC1C6   Placeholder text
Gray 500   #9AA0A6   Secondary text (light mode)
Gray 600   #80868B   Captions
Gray 700   #5F6368   Body text (light mode)
Gray 800   #3C4043   Primary text (light mode)
Gray 900   #202124   Headlines (light mode)

Dark Mode Surfaces
──────────────────────────────────────────────────────────
Dark 50    #1E1E2E   Page background (dark mode)
Dark 100   #252535   Card background (dark mode)
Dark 200   #2E2E42   Elevated surface
Dark 300   #383854   Modal, bottom sheet
Dark 400   #424261   Input background
Dark 500   #4F4F70   Borders (dark mode)
```

---

## 3. Typography

### 3.1 Font Families

PLA menggunakan **Google Fonts** untuk konsistensi lintas platform:

```
Display / Headings:   "Plus Jakarta Sans"    (weight: 600, 700, 800)
Body / UI:            "DM Sans"              (weight: 400, 500, 600)
Monospace / Code:     "JetBrains Mono"       (weight: 400, 500)
```

> **Catatan implementasi:** Semua font tersedia via `@expo-google-fonts`.

### 3.2 Type Scale

| Token | Font | Size | Weight | Line Height | Usage |
|---|---|---|---|---|---|
| display-lg | Plus Jakarta Sans | 32sp | 800 | 40px | Onboarding headline |
| display-md | Plus Jakarta Sans | 28sp | 700 | 36px | Page title |
| display-sm | Plus Jakarta Sans | 24sp | 700 | 32px | Section title |
| headline-lg | Plus Jakarta Sans | 22sp | 600 | 28px | Card title, modal title |
| headline-md | Plus Jakarta Sans | 20sp | 600 | 26px | Sub-section heading |
| headline-sm | Plus Jakarta Sans | 18sp | 600 | 24px | List header |
| title-lg | DM Sans | 16sp | 600 | 22px | Tab label, button text |
| title-md | DM Sans | 14sp | 600 | 20px | Label, chip |
| body-lg | DM Sans | 16sp | 400 | 24px | Primary body text |
| body-md | DM Sans | 14sp | 400 | 20px | Secondary body, caption |
| body-sm | DM Sans | 12sp | 400 | 18px | Helper text, metadata |
| code-md | JetBrains Mono | 14sp | 400 | 22px | Code snippets, quiz code |
| code-sm | JetBrains Mono | 12sp | 400 | 18px | Inline code |

### 3.3 Aturan Tipografi

- **Minimum size:** 12sp (tidak ada teks di bawah 12sp untuk aksesibilitas)
- **Maximum line length:** 72 karakter untuk body text
- **Letter spacing:** `-0.5px` untuk display, `0` untuk body, `+0.5px` untuk caption/label
- **Paragraph spacing:** 1.5× font size

---

## 4. Spacing & Grid

### 4.1 Spacing Scale

PLA menggunakan **4px base unit** — semua spacing adalah kelipatan 4:

| Token | Value | Usage |
|---|---|---|
| space-1 | 4px | Micro gap antara icon dan label |
| space-2 | 8px | Padding dalam chip, badge |
| space-3 | 12px | Internal card padding kecil |
| space-4 | 16px | Standard padding komponen |
| space-5 | 20px | Gap antar item dalam list |
| space-6 | 24px | Section padding, card padding |
| space-8 | 32px | Jarak antar section |
| space-10 | 40px | Page-level top padding |
| space-12 | 48px | Hero sections, large gaps |
| space-16 | 64px | Full-screen sections |

### 4.2 Layout Grid

```
Screen 375px (compact):   4 kolom, 16px gutter, 16px margin
Screen 414px (standard):  4 kolom, 16px gutter, 20px margin
Tablet ≥600px:            8 kolom, 24px gutter, 32px margin
```

### 4.3 Corner Radius

| Token | Value | Usage |
|---|---|---|
| radius-xs | 4px | Tags, badges, chips |
| radius-sm | 8px | Buttons, input fields |
| radius-md | 12px | Cards, bottom sheet handles |
| radius-lg | 16px | Cards (featured), modals |
| radius-xl | 24px | Bottom sheets, large cards |
| radius-full | 9999px | Floating buttons, avatars, pills |

### 4.4 Elevation & Shadow

| Level | Shadow | Usage |
|---|---|---|
| 0 | No shadow | Flat surfaces, backgrounds |
| 1 | `0 1px 3px rgba(0,0,0,0.12)` | Default cards |
| 2 | `0 2px 8px rgba(0,0,0,0.14)` | Hovered cards, dropdowns |
| 3 | `0 4px 16px rgba(0,0,0,0.16)` | Modals, bottom sheets |
| 4 | `0 8px 24px rgba(0,0,0,0.20)` | FAB, floating elements |

---

## 5. Icon System

### 5.1 Library Utama

PLA menggunakan **Google Material Symbols** (Rounded variant) — konsisten, familiar, dan tersedia via `@expo/vector-icons`.

```bash
npx expo install @expo/vector-icons
```

### 5.2 Icon Size Tokens

| Token | Size | Usage |
|---|---|---|
| icon-xs | 16px | Inline dengan teks, badges |
| icon-sm | 20px | Chip, secondary actions |
| icon-md | 24px | Default — bottom nav, list items |
| icon-lg | 28px | Section headers, feature icons |
| icon-xl | 32px | Empty states, onboarding |
| icon-2xl | 48px | Hero illustrations, splash |

### 5.3 Icon Catalog per Fitur

**Navigasi Utama (Bottom Navigation)**

| Tab | Icon Inaktif | Icon Aktif |
|---|---|---|
| Home | `home-outline` | `home` |
| Roadmap | `map-outline` | `map` |
| Quiz | `help-circle-outline` | `help-circle` |
| AI Tutor | `message-text-outline` | `message-text` |
| Profile | `account-outline` | `account` |

**Roadmap & Progress**

| Fungsi | Icon |
|---|---|
| Topik selesai | `check-circle` (Success Green) |
| Topik aktif | `play-circle-outline` (Primary Blue) |
| Topik terkunci | `lock-outline` (Gray 400) |
| Streak aktif | `fire` (Progress Coral) |
| Streak mati | `fire-off` (Gray 300) |
| Kalender / jadwal | `calendar-month-outline` |
| Waktu / durasi | `clock-time-four-outline` |
| Resource artikel | `article-outline` |
| Resource video | `play-box-outline` |
| Resource docs | `file-document-outline` |
| Resource course | `school-outline` |

**Quiz Generator**

| Fungsi | Icon |
|---|---|
| Quiz | `help-circle-outline` (Quiz Purple) |
| Pilihan ganda | `radiobox-marked` |
| Benar / Salah | `toggle-switch-outline` |
| Isi kalimat | `form-textbox` |
| Code challenge | `code-braces` |
| Jawaban benar | `check-circle` (Success Green) |
| Jawaban salah | `close-circle` (Error Red) |
| Skor / hasil | `chart-bar` |
| Timer quiz | `timer-outline` |

**RAG Tutor**

| Fungsi | Icon |
|---|---|
| Tutor / chat | `message-text-outline` (Surface Teal) |
| User bubble | `account-circle` |
| AI bubble | `robot-outline` |
| Send pesan | `send` |
| Sumber referensi | `link-variant` |
| Bookmark | `bookmark-outline` / `bookmark` |
| Upload dokumen | `paperclip` |

**Adaptive & Sistem**

| Fungsi | Icon |
|---|---|
| Insight / warning | `alert-circle-outline` (Warning Amber) |
| Jadwal disesuaikan | `tune-vertical` |
| Notifikasi | `bell-outline` |
| Settings | `cog-outline` |
| Search | `magnify` |
| Filter | `filter-variant` |
| Back | `arrow-left` |
| More options | `dots-vertical` |

### 5.4 Aturan Penggunaan Icon

- Selalu gunakan **Rounded variant** untuk konsistensi Material Design 3.
- Icon aktif (selected): warna `Primary Blue 500`.
- Icon inaktif: warna `Gray 500` (light) / `Gray 400` (dark).
- Jangan gunakan icon tanpa label di area utama — selalu pasangkan dengan teks kecuali di konteks yang sangat jelas.
- Minimum touch target: **48×48dp** meskipun icon secara visual lebih kecil.

---

## 6. Component Library

### 6.1 Buttons

| Variant | Appearance | Usage |
|---|---|---|
| Primary | Filled blue, white text | Aksi utama (CTA) |
| Secondary | Outlined blue, blue text | Aksi sekunder |
| Tertiary | Ghost/text only, blue text | Aksi tersier, links |
| Danger | Filled red, white text | Aksi destruktif |
| Disabled | Gray fill, gray text, 40% opacity | State nonaktif |

```
Spesifikasi Dimensi:
  Large:   height 52px, padding H 24px, font title-lg (16sp 600), radius-md (12px)
  Medium:  height 44px, padding H 20px, font title-md (14sp 600), radius-sm (8px)
  Small:   height 36px, padding H 16px, font title-md (14sp 600), radius-sm (8px)

States:
  Default  → opacity 1.0, shadow level 1
  Pressed  → scale 0.98, bg Blue 600, shadow level 0
  Loading  → spinner 20px kiri, text "Loading...", disabled
  Disabled → opacity 0.4, no interaction
```

### 6.2 Cards

| Variant | Appearance | Usage |
|---|---|---|
| Default | White bg, shadow level 1, 12px radius | Content cards |
| Featured | Gradient blue bg, white text, 16px radius | Hero/highlight |
| Progress Card | White bg + colored progress bar top | Topik progress |
| Resource Card | White bg + tipe icon + thumbnail | Resource belajar |
| Quiz Card | Purple tint bg + quiz icon | Quiz prompt |
| Tutor Card | Teal tint bg + robot icon | RAG Tutor suggestion |

```
Padding:       16px semua sisi
Margin bawah:  12px antar card
Shadow:        Level 1 default, Level 2 on press
```

### 6.3 Progress Components

| Komponen | Deskripsi |
|---|---|
| LinearProgressBar | Horizontal bar, height 8px, rounded ends. Fill: Blue gradient. Bg: Blue 50 (light) / Dark 300 (dark) |
| CircularProgress | Donut chart SVG, size 80px, stroke 8px. Nilai di tengah: percentage, font headline-md |
| WeeklyProgressGrid | 7 kotak 24×24px per minggu. Warna: Blue 200 (partial), Blue 500 (done), Gray 200 (empty) |
| StreakBadge | Icon fire + angka streak. Progress Coral jika aktif, Gray jika mati. Animasi: pulse saat streak baru |
| MilestoneFlag | Flag icon + label milestone. Primary Blue dengan shadow |

### 6.4 Input Fields

```
Spesifikasi:
  Height:        56px (large), 48px (medium)
  Border:        1.5px solid Gray 200 → Blue 500 (focus)
  Border radius: radius-sm (8px)
  Padding:       16px horizontal
  Font:          body-lg (16sp)
  Label:         floating label, Blue 500 saat focus

Types:
  text       → default text input
  search     → icon magnify kiri, clear button kanan
  multiline  → min 3 baris, auto-expand, max 6 baris visible
  code       → font JetBrains Mono, bg Gray 100 (dark: Dark 400)
```

### 6.5 Chips & Tags

```
Height: 32px, padding 8px H, border-radius full (pill), font title-md (14sp 600)

Variants:
  Filter Chip   → border Blue 200; selected: bg Blue 500, white text
  Status Chip:
    Selesai: bg Green 50, text Green 700
    Aktif:   bg Blue 50, text Blue 700
    Terkunci: bg Gray 100, text Gray 500
  Resource Tag  → icon kiri + label, border Gray 200
```

### 6.6 Bottom Sheet

```
Handle:        40×4px pill, Gray 300, centered, margin-top 12px
Border radius: 24px top corners
Background:    White (light) / Dark 200 (dark)
Shadow:        Level 4
Max height:    80% screen height
Drag to close: jika drag down >30% tinggi sheet

Variants:
  Compact    → fixed height, 1-2 aksi
  Scrollable → scrollable content, sticky header & footer
  Full       → 80% screen, dengan close button
```

### 6.7 Empty States

```
Struktur (top → bottom):
  Icon 80px, centered, Gray 300 / Gray 600 (dark)
  Headline: headline-md
  Body: body-md, max 2 baris
  CTA Button (opsional)

Contoh:
  Home (no roadmap)   → map-search, "Mulai perjalanan belajarmu"
  Quiz (no quiz)      → help-circle, "Selesaikan topik untuk buka quiz"
  Tutor (no history)  → message-text, "Tanya apapun tentang materi"
  Search (no result)  → magnify-close, "Tidak ada hasil ditemukan"
```

### 6.8 Snackbar & Toast

```
Posisi:    Di atas bottom navigation (bottom: 72px + 8px)
Width:     screen width - 32px
Height:    min 52px
Radius:    radius-md (12px)
Duration:  4 detik, 8 detik jika ada action
Max lines: 2 baris

Variants:
  Default  → Dark 900 bg, white text
  Success  → Success Green bg, white text
  Error    → Error Red bg, white text
  Info     → Primary Blue bg, white text
```

---

## 7. Navigation Architecture

### 7.1 Bottom Navigation Bar

Bottom navigation adalah elemen navigasi utama di PLA. Selalu terlihat di semua halaman utama.

```
┌─────────────────────────────────────────────────────────────────┐
│                        Content Area                             │
├─────────────────────────────────────────────────────────────────┤
│  ●        ○        ○        ○        ○                          │
│  Home   Roadmap   Quiz    Tutor   Profile                       │
│          ↑ Bottom Navigation Bar (56px + safe area)            │
└─────────────────────────────────────────────────────────────────┘
```

**Spesifikasi Bottom Navigation:**

```
Height:         56px + bottom safe area
Background:     White (light) / Dark 200 (dark)
Top border:     1px solid Gray 200 (light) / Dark 400 (dark)
Shadow:         0 -2px 8px rgba(0,0,0,0.08) ke atas

Per Tab Item:
  Width:        20% of screen
  Icon size:    24px
  Label font:   body-sm (12sp), DM Sans 500
  Icon-label gap: 4px

State — Inactive:
  Icon + Label: Gray 500 (light) / Gray 400 (dark)
  Background:   Transparent

State — Active:
  Indicator pill: 64×32px, Blue 50 (light) / Blue 900 (dark), rounded
  Icon + Label: Primary Blue 500 (light) / Blue 400 (dark)
  Label weight: 600
  Transition:   200ms ease-out (indicator pill slide + fade)

Badge (notifikasi):
  Size:     18px circle, Error Red bg, white text
  Position: top-right dari icon, offset 4px
  Max:      "9+"
```

**Tab Items:**

| Urutan | Label | Icon Inaktif | Icon Aktif | Badge |
|---|---|---|---|---|
| 1 | Home | `home-outline` | `home` | — |
| 2 | Roadmap | `map-outline` | `map` | — |
| 3 | Quiz | `help-circle-outline` | `help-circle` | Jumlah quiz tersedia |
| 4 | Tutor | `message-text-outline` | `message-text` | Unread session |
| 5 | Profile | `account-outline` | `account` | — |

### 7.2 Top App Bar

```
Height:     56px + top safe area
Background: Transparent → White/Dark 100 (on scroll)
Shadow on scroll: Level 2 + backdrop blur 8px

Variants:
  Standard    → Title + leading icon + trailing actions
  Search      → Search input full width
  Contextual  → Selection count + bulk actions

Komponen:
  Leading:   icon 24px (back, menu, close)
  Title:     headline-sm, DM Sans 600
  Trailing:  max 3 icon actions, 48×48dp touch target
```

### 7.3 Navigation Hierarchy

```
Level 1 — Bottom Tab (5 tabs)
  Home → Dashboard
  Roadmap → Roadmap Overview
  Quiz → Quiz Hub
  Tutor → RAG Tutor Chat
  Profile → User Profile

Level 2 — Push Navigation
  Home → Notification Center
  Home → Daily Task Detail
  Roadmap → Topic Detail
  Roadmap → Resource Viewer
  Roadmap → Schedule Calendar
  Quiz → Quiz Session (fullscreen)
  Quiz → Quiz History & Analytics
  Tutor → Session History
  Profile → Settings
  Profile → Learning Stats

Level 3 — Modal / Bottom Sheet
  Resource Preview (bottom sheet)
  Quiz Result (modal)
  Adaptive Insight (bottom sheet)
  Filter & Sort (bottom sheet)
  Onboarding Flow (fullscreen modal)
```

---

## 8. Light & Dark Mode

### 8.1 Color Token Mapping

| Token | Light Mode | Dark Mode |
|---|---|---|
| `background.primary` | `#F8F9FA` | `#1E1E2E` |
| `background.secondary` | `#FFFFFF` | `#252535` |
| `background.tertiary` | `#F1F3F4` | `#2E2E42` |
| `surface.default` | `#FFFFFF` | `#252535` |
| `surface.raised` | `#FFFFFF` | `#2E2E42` |
| `text.primary` | `#202124` | `#E8EAED` |
| `text.secondary` | `#5F6368` | `#9AA0A6` |
| `text.disabled` | `#BDC1C6` | `#5F6368` |
| `border.default` | `#E8EAED` | `#38385A` |
| `border.focus` | `#1A73E8` | `#4285F4` |
| `interactive.primary` | `#1A73E8` | `#4285F4` |
| `interactive.primaryBg` | `#E8F0FE` | `#1A1A3E` |
| `icon.active` | `#1A73E8` | `#4285F4` |
| `icon.inactive` | `#9AA0A6` | `#9AA0A6` |

### 8.2 Dark Mode — Prinsip Khusus

1. **TIDAK sekadar inversi warna** — dark mode menggunakan hierarki abu-abu bertingkat (Dark 50 → Dark 500). Background utama: `#1E1E2E`, bukan hitam pekat.

2. **Blue accent lebih terang di dark mode** — Light: Blue 500 `#1A73E8`, Dark: Blue 400 `#4285F4` agar kontras cukup di background gelap.

3. **Shadow diganti border di dark mode** — Light: shadow level 1. Dark: border `1px solid #4F4F70`. Shadow tidak efektif di dark background.

4. **Surface elevation pakai warna bertingkat:**
   - Level 0: `#1E1E2E` (Dark 50)
   - Level 1: `#252535` (Dark 100)
   - Level 2: `#2E2E42` (Dark 200)
   - Level 3: `#383854` (Dark 300)

5. **Pastikan WCAG AA di setiap kombinasi** — contrast ratio minimum 4.5:1 untuk body text, 3:1 untuk large text.

### 8.3 Mode Switching

```
Trigger:     System default (ikuti OS) ATAU manual toggle di Settings
Toggle:      Profile → Settings → Tampilan

Options:
  ● System Default (recommended)
  ○ Light Mode
  ○ Dark Mode

Transisi:   200ms crossfade saat toggle manual
Persistence: Simpan di MMKV / AsyncStorage
```

### 8.4 Bottom Navigation per Mode

```
LIGHT MODE                          DARK MODE
──────────────────────────          ──────────────────────────
Background:  #FFFFFF                Background:  #252535
Top border:  1px #E8EAED            Top border:  1px #38385A
Shadow:      0 -2px 8px rgba(...)   Shadow:      none (border only)
Icon inaktif: #9AA0A6               Icon inaktif: #9AA0A6
Icon aktif:  #1A73E8                Icon aktif:  #4285F4
Label aktif: #1A73E8                Label aktif: #4285F4
Indicator:   #E8F0FE (Blue 50)      Indicator:   #1A1A3E (Blue 900)
```

---

## 9. Screen Designs

### 9.1 Onboarding Flow

**Screen 1 — Welcome**
```
Layout:   Fullscreen, centered vertically
Content:
  Logo PLA (80px icon + wordmark)
  Headline display-lg: "Belajar lebih cerdas dengan AI"
  Body body-lg: "Roadmap personal, quiz adaptif, dan tutor AI."
  Button Large Primary: "Mulai Sekarang"
  Text Button: "Sudah punya akun? Masuk"
Background: Gradient mesh Blue 50 → White (light) / Dark 50 (dark)
Animation:  Elements slide up + fade in, staggered 100ms
```

**Screen 2 — Goal Setup**
```
Top:    Progress indicator Step 1/3 + back arrow
Headline: "Apa yang ingin kamu kuasai?"
Content: Grid 2 kolom — card goal:
  [Backend Dev] [Frontend Dev] [Data Science]
  [Mobile Dev]  [DevOps]       [Lainnya →]
Footer: Button "Lanjut" (disabled sampai dipilih)
```

**Screen 3 — Level & Duration**
```
Top:    Progress indicator Step 2/3 + back arrow
Section 1:
  Headline: "Seberapa dalam pengalamanmu?"
  Radio cards:
    ○ Pemula — Baru mulai dari nol
    ○ Menengah — Sudah paham dasar
    ○ Mahir — Ingin perdalam spesifik
Section 2:
  Headline: "Berapa lama waktu yang kamu miliki?"
  Slider: 1–6 bulan
  Stepper: Waktu belajar per hari (1–4 jam)
Footer: Button "Buat Roadmap"
```

**Screen 4 — Generating**
```
Center:      Lottie animation (AI working)
Status text: Berganti setiap 2 detik:
             "Menganalisis goal kamu..."
             "Menyusun roadmap personal..."
             "Mengkurasi resource terbaik..."
             "Hampir selesai!"
Note:        Gunakan streaming — tampilkan roadmap bertahap
             (skeleton → content saat data masuk)
```

---

### 9.2 Home Dashboard

```
┌─ Top App Bar ─────────────────────────────────────────────┐
│  ☰  Selamat pagi, Andi 👋                            🔔   │
├───────────────────────────────────────────────────────────┤
│                                                           │
│  ┌─ Today's Focus — Featured Card (Blue gradient) ──────┐ │
│  │  "Hari ini: Belajar HTTP Basics"                      │ │
│  │  ████████████░░░░░░  40% selesai                      │ │
│  │  Chip: "2 jam tersisa"          [Lanjut Belajar →]   │ │
│  └───────────────────────────────────────────────────────┘ │
│                                                           │
│  Weekly Overview                                          │
│  ■ ■ ■ ■ ■ □ □   Minggu 3    🔥 5 hari streak           │
│                                                           │
│  ┌─ Quiz Siap (purple tint) ────────────────────────────┐ │
│  │  ❓ "Quiz siap: HTTP Basics"        [Mulai Quiz →]   │ │
│  └───────────────────────────────────────────────────────┘ │
│                                                           │
│  Tugas Hari Ini                                           │
│  ○  HTTP methods          2j    [Belum]                  │
│  ✓  Status codes                [Selesai]                │
│  ○  Practice: simple API        [Baru]                   │
│                                                           │
│  ┌─ RAG Tutor (teal tint) ──────────────────────────────┐ │
│  │  💬 "Ada yang ingin ditanyakan?"                      │ │
│  │  [Apa itu REST?]  [GET vs POST?]                     │ │
│  └───────────────────────────────────────────────────────┘ │
│                                                           │
├─ Bottom Navigation ───────────────────────────────────────┤
│  🏠Home   🗺Roadmap  ❓Quiz  💬Tutor  👤Profile           │
└───────────────────────────────────────────────────────────┘
```

---

### 9.3 Roadmap Screen

```
┌─ Top App Bar ─────────────────────────────────────────────┐
│  ←  Roadmap — Backend Dev                     📅  ⚙      │
├───────────────────────────────────────────────────────────┤
│                                                           │
│         ◉ 72%          Selesai: 15 Nov 2025 (est.)       │
│                                                           │
│  ─── Fase 1: HTTP & API ────────────── ✓ Selesai ───     │
│  │                                                        │
│  ├── ✓ HTTP Basics          2j   [Selesai]               │
│  ├── ✓ Status Codes         1j   [Selesai]               │
│  ├── ● REST API Concepts    3j   [Aktif] ◄ highlighted   │
│  └── ○ Practice API         4j   [Belum]                 │
│  │                                                        │
│  ─── Fase 2: Node.js ─────────────── 🔒 Terkunci ───     │
│  │                                                        │
│  ├── 🔒 Node.js Runtime     2j                            │
│  ├── 🔒 Express.js          4j                            │
│  └── 🔒 ...                                               │
│                                                           │
│  ─── Fase 3: Database ────────────── 🔒 Terkunci ───     │
│  ...                                                      │
│                                                           │
├─ Bottom Navigation ───────────────────────────────────────┤
│  🏠Home  🗺Roadmap  ❓Quiz  💬Tutor  👤Profile            │
└───────────────────────────────────────────────────────────┘

Bottom Sheet — Topic Detail:
  ─── handle bar ───────────────────────────────
  REST API Concepts                     [Aktif]
  Durasi: 3 jam
  "Pelajari konsep REST, endpoint design, HTTP verbs..."
  Resources:
  [📄 MDN Docs] [▶ Video Traversy] [📚 Odin Project]
  [  Tandai Selesai  ]   [  Mulai Quiz  ]
```

---

### 9.4 Quiz Screen

**Quiz Hub:**
```
┌─ Top App Bar ─────────────────────────────────────────────┐
│  ←  Quiz                                                  │
├───────────────────────────────────────────────────────────┤
│  Quiz Tersedia                                            │
│  ┌────────────────────────────────────────────────────┐   │
│  │ ❓ HTTP Basics — 5 soal          [Belum dikerjakan]│   │
│  │                                        [Mulai →]  │   │
│  └────────────────────────────────────────────────────┘   │
│  ┌────────────────────────────────────────────────────┐   │
│  │ ❓ Status Codes — 5 soal              Skor: 80% ✅ │   │
│  │                                        [Ulangi]   │   │
│  └────────────────────────────────────────────────────┘   │
│                                                           │
│  Riwayat Quiz                                             │
│  HTTP Methods   |  12 Apr  |  90%  |  ✅ Pass            │
│  Node.js Basics |  10 Apr  |  60%  |  ⚠️ Review          │
├─ Bottom Navigation ───────────────────────────────────────┤
│  🏠Home  🗺Roadmap  ❓Quiz  💬Tutor  👤Profile            │
└───────────────────────────────────────────────────────────┘
```

**Quiz Session (Fullscreen Modal):**
```
┌─ Top App Bar ─────────────────────────────────────────────┐
│  ✕  Soal 3 dari 5                               ⏱ 02:30  │
├───────────────────────────────────────────────────────────┤
│  ████████████░░░░░░░░  60%                                │
│                                                           │
│  ┌─ Question Card ───────────────────────────────────┐    │
│  │  Chip: [Multiple Choice]                          │    │
│  │                                                   │    │
│  │  "HTTP method manakah yang digunakan untuk        │    │
│  │   membuat resource baru di server?"               │    │
│  └───────────────────────────────────────────────────┘    │
│                                                           │
│  ┌─ A  GET    ─────────────────────────────────────┐      │
│  └──────────────────────────────────────────────────┘      │
│  ┌─ B  POST   ─────── selected (blue border) ─────┐       │
│  └──────────────────────────────────────────────────┘      │
│  ┌─ C  PUT    ─────────────────────────────────────┐      │
│  └──────────────────────────────────────────────────┘      │
│  ┌─ D  DELETE ─────────────────────────────────────┐      │
│  └──────────────────────────────────────────────────┘      │
│                                                           │
│  ┌─ Feedback (muncul setelah jawab) ───────────────┐      │
│  │  ✅ Benar! POST digunakan untuk membuat resource │      │
│  │  baru. GET untuk membaca, PUT untuk update...   │      │
│  └───────────────────────────────────────────────────┘    │
│                                                           │
│              [  Soal Berikutnya →  ]                      │
└───────────────────────────────────────────────────────────┘
```

---

### 9.5 RAG Tutor Screen

```
┌─ Top App Bar ─────────────────────────────────────────────┐
│  ←  AI Tutor                              🕐  ℹ          │
│     Topik: HTTP & REST API                                │
├───────────────────────────────────────────────────────────┤
│                                                           │
│  ─────────────────── Hari ini ─────────────────────────  │
│                                                           │
│  🤖  "Halo! Saya siap membantu kamu memahami            │
│       materi HTTP & REST API. Tanya apapun!"             │
│       09:40                                               │
│                                                           │
│                      "Apa bedanya PUT dan PATCH?" 🙂     │
│                                                           │
│  🤖  "Berdasarkan dokumentasi yang sedang kamu           │
│       pelajari:                                           │
│                                                           │
│       PUT mengganti seluruh resource dengan data          │
│       baru. PATCH hanya update field tertentu.           │
│                                                           │
│       ┌──────────────────────────────────────────┐       │
│       │ 📎 Sumber:                               │       │
│       │ • MDN Web Docs — HTTP Methods            │       │
│       │ • REST API Guide (chunk #12)             │       │
│       └──────────────────────────────────────────┘       │
│       09:41                                               │
│                                                           │
├─ Suggested ───────────────────────────────────────────────┤
│  [Apa itu idempotent?]  [Contoh PUT?]  [Kapan pakai PATCH]│
├─ Input Bar ───────────────────────────────────────────────┤
│  📎  Tanya sesuatu tentang materi...           [→ Send]   │
├─ Bottom Navigation ───────────────────────────────────────┤
│  🏠Home  🗺Roadmap  ❓Quiz  💬Tutor  👤Profile            │
└───────────────────────────────────────────────────────────┘
```

---

### 9.6 Profile Screen

```
┌─ Top App Bar ─────────────────────────────────────────────┐
│  Profil                                              ⚙    │
├───────────────────────────────────────────────────────────┤
│                                                           │
│           [ AP ]  ✏                                      │
│           Andi Pratama                                    │
│           [Backend Developer]    📅 Bergabung Apr 2025   │
│           Hari belajar: 42   |   🔥 Streak: 5            │
│                                                           │
│  Statistik                                               │
│  ┌──────────────┬──────────────┐                          │
│  │  84 Jam      │  15 Topik   │                          │
│  │  Total Belajar│  Selesai    │                          │
│  ├──────────────┼──────────────┤                          │
│  │  23 Quiz     │  76%        │                          │
│  │  Dikerjakan  │  Rata Skor  │                          │
│  └──────────────┴──────────────┘                          │
│                                                           │
│  Lencana                                                 │
│  [🔥 5 Day Streak] [✅ First Topic] [🧠 Quiz Master]     │
│                                                           │
│  Pengaturan                                              │
│  🔔  Notifikasi                                   >      │
│  🌙  Tampilan (Light / Dark / System)             >      │
│  🌐  Bahasa                                       >      │
│  🛡  Privasi & Data                               >      │
│  ❓  Bantuan & FAQ                                >      │
│  ↩  Keluar                                               │
│                                                           │
├─ Bottom Navigation ───────────────────────────────────────┤
│  🏠Home  🗺Roadmap  ❓Quiz  💬Tutor  👤Profile            │
└───────────────────────────────────────────────────────────┘
```

---

## 10. Motion & Animation

### 10.1 Prinsip Animasi

| Prinsip | Deskripsi |
|---|---|
| **Purposeful** | Setiap animasi punya tujuan — feedback, transisi, atau onboarding |
| **Swift** | Durasi pendek: 150–300ms untuk UI responses |
| **Natural** | Easing curve mengikuti Material Design 3 |
| **Non-blocking** | Animasi tidak menghalangi interaksi lain |

### 10.2 Easing Curves

```
Standard:     cubic-bezier(0.2, 0, 0, 1)   → Gerakan umum
Decelerate:   cubic-bezier(0, 0, 0, 1)     → Elemen masuk ke layar
Accelerate:   cubic-bezier(0.3, 0, 1, 1)   → Elemen keluar dari layar
Spring:       spring(1, 0.75, mass: 1)      → Bounce ringan untuk feedback
```

### 10.3 Animation Catalog

| Event | Duration | Curve | Properti |
|---|---|---|---|
| Screen push transition | 300ms | Decelerate | translateX + opacity |
| Screen pop (back) | 250ms | Accelerate | translateX + opacity |
| Bottom sheet open | 350ms | Decelerate | translateY |
| Bottom sheet close | 250ms | Accelerate | translateY |
| Bottom nav tab switch | 200ms | Standard | indicator pill position |
| Card press feedback | 100ms | Standard | scale 1→0.97→1 |
| Button press | 100ms | Standard | scale 1→0.96, bg darken |
| Checkbox toggle | 150ms | Spring | scale + color |
| Progress bar fill | 600ms | Decelerate | width (saat load) |
| Streak counter pulse | 400ms | Spring | scale 1→1.2→1 |
| Quiz answer reveal | 300ms | Standard | color + border |
| Snackbar in | 250ms | Decelerate | translateY + opacity |
| Snackbar out | 200ms | Accelerate | translateY + opacity |
| Skeleton → content | 300ms | Standard | opacity crossfade |
| Floating AI bubble | 400ms | Spring | scale 0→1 + opacity |

### 10.4 Loading States

```
Skeleton Loading:
  Animasi shimmer (gradient sweep kiri ke kanan)
  Warna light: Gray 200 → Gray 100 → Gray 200
  Warna dark:  Dark 300 → Dark 400 → Dark 300
  Gunakan untuk: cards, teks panjang, gambar

Spinner:
  CircularProgress 24px, Primary Blue
  Gunakan untuk: button loading, inline fetching

Page Loading:
  Logo + spinner di center, full page
  Hanya untuk initial app load
```

---

## 11. Accessibility

### 11.1 Kontras Warna (WCAG AA)

| Kombinasi | Ratio | Status |
|---|---|---|
| White text on Blue 500 (`#1A73E8`) | 4.6:1 | ✅ AA |
| Gray 800 on White | 12.6:1 | ✅ AAA |
| Gray 500 on White | 4.5:1 | ✅ AA |
| Blue 500 on White | 4.6:1 | ✅ AA |
| White on Dark 100 (`#252535`) | 14.3:1 | ✅ AAA |
| Blue 400 on Dark 50 (`#1E1E2E`) | 5.1:1 | ✅ AA |

### 11.2 Touch Target

```
Minimum touch target:  48×48dp untuk semua elemen interaktif
Icon button:           48×48dp touch area meski icon 24px
Bottom nav tab:        Lebar penuh ÷ 5, tinggi 56px
List item:             Minimum tinggi 56px
Chip:                  Min tinggi 32px, padding cukup untuk 48dp vertikal
```

### 11.3 Accessibility Labels

Setiap elemen interaktif wajib memiliki:
- `accessibilityLabel` — deskripsi singkat aksi atau konten
- `accessibilityHint` — penjelasan apa yang terjadi (opsional)
- `accessibilityRole` — "button", "tab", "checkbox", "text", dsb.

```typescript
// Contoh:
// Bottom nav Home tab:
accessibilityLabel="Home"
accessibilityHint="Tap untuk ke dashboard"
accessibilityRole="tab"

// Quiz answer option B:
accessibilityLabel="POST, pilihan B"
accessibilityHint="Tap untuk memilih jawaban ini"
accessibilityRole="radio"
```

### 11.4 Font Scaling

```
Dukung Dynamic Type (iOS) dan Font Scale (Android):
  Min scale: 0.85×
  Max scale: 1.3× (pastikan layout tidak rusak)
  Gunakan sp (scalable pixels) untuk semua ukuran teks
  Hindari fixed height container untuk area teks
```

---

## 12. Design Tokens

### 12.1 Implementasi (TypeScript / React Native)

```typescript
// tokens/colors.ts
export const colors = {
  primary: {
    50:  '#E8F0FE',
    100: '#C5D8FC',
    200: '#93BAFF',
    300: '#5294FF',
    400: '#2979FF',
    500: '#1A73E8',  // ← Brand Blue
    600: '#1557B0',
    700: '#0D47A1',
    800: '#093782',
    900: '#041F5C',
  },
  success:  '#34A853',
  warning:  '#FBBC04',
  error:    '#EA4335',
  info:     '#4285F4',
  teal:     '#00ACC1',  // RAG Tutor
  purple:   '#7C4DFF',  // Quiz
  coral:    '#FF6D00',  // Streak
  gray: {
    50: '#F8F9FA', 100: '#F1F3F4', 200: '#E8EAED',
    300: '#DADCE0', 400: '#BDC1C6', 500: '#9AA0A6',
    600: '#80868B', 700: '#5F6368', 800: '#3C4043', 900: '#202124',
  },
  dark: {
    50: '#1E1E2E', 100: '#252535', 200: '#2E2E42',
    300: '#383854', 400: '#424261', 500: '#4F4F70',
  },
};

// tokens/typography.ts
export const typography = {
  fonts: {
    display: 'PlusJakartaSans',
    body:    'DMSans',
    code:    'JetBrainsMono',
  },
  sizes: {
    displayLg: 32,  displayMd: 28,  displaySm: 24,
    headlineLg: 22, headlineMd: 20, headlineSm: 18,
    titleLg: 16,    titleMd: 14,
    bodyLg: 16,     bodyMd: 14,     bodySm: 12,
    codeMd: 14,     codeSm: 12,
  },
  weights: {
    regular: '400', medium: '500', semibold: '600', bold: '700', extraBold: '800',
  },
};

// tokens/spacing.ts
export const spacing = {
  1: 4, 2: 8, 3: 12, 4: 16, 5: 20,
  6: 24, 8: 32, 10: 40, 12: 48, 16: 64,
};

// tokens/radius.ts
export const radius = {
  xs: 4, sm: 8, md: 12, lg: 16, xl: 24, full: 9999,
};
```

### 12.2 Theme Context

```typescript
// theme/index.ts
import { colors } from '../tokens/colors';

export const lightTheme = {
  background: { primary: colors.gray[50], secondary: '#FFFFFF', tertiary: colors.gray[100] },
  surface:    { default: '#FFFFFF', raised: '#FFFFFF' },
  text:       { primary: colors.gray[900], secondary: colors.gray[700], disabled: colors.gray[400], onPrimary: '#FFFFFF' },
  border:     { default: colors.gray[200], focus: colors.primary[500], error: colors.error },
  interactive:{ primary: colors.primary[500], primaryBg: colors.primary[50] },
  icon:       { active: colors.primary[500], inactive: colors.gray[500] },
};

export const darkTheme = {
  background: { primary: colors.dark[50], secondary: colors.dark[100], tertiary: colors.dark[200] },
  surface:    { default: colors.dark[100], raised: colors.dark[200] },
  text:       { primary: colors.gray[200], secondary: colors.gray[500], disabled: colors.gray[700], onPrimary: '#FFFFFF' },
  border:     { default: colors.dark[500], focus: colors.primary[400], error: '#EF5350' },
  interactive:{ primary: colors.primary[400], primaryBg: colors.dark[200] },
  icon:       { active: colors.primary[400], inactive: colors.gray[500] },
};

export type Theme = typeof lightTheme;
```

### 12.3 Usage dengan React Context

```typescript
// Penggunaan di komponen:
import { useTheme } from '../hooks/useTheme';

const MyComponent = () => {
  const theme = useTheme();
  return (
    <View style={{ backgroundColor: theme.background.primary }}>
      <Text style={{ color: theme.text.primary, fontFamily: typography.fonts.body }}>
        Hello PLA!
      </Text>
    </View>
  );
};
```

---

## Appendix A: Checklist Design Review

Gunakan checklist ini sebelum setiap design handoff ke engineering:

```
VISUAL
  □ Semua warna menggunakan design token (bukan hardcoded hex)
  □ Light mode dan dark mode keduanya sudah didesain
  □ Semua icon menggunakan Google Material Symbols Rounded
  □ Tipografi sesuai type scale yang didefinisikan
  □ Spacing menggunakan 4px base unit

INTERAKSI
  □ Semua state: default, hover, pressed, disabled, loading, error
  □ Empty state ada untuk setiap list/section yang bisa kosong
  □ Loading state / skeleton sudah didesain
  □ Error state dan pesan error sudah jelas

NAVIGASI
  □ Bottom navigation terlihat di semua main screens
  □ Back navigation jelas dan konsisten
  □ Deep link / direct access sudah dipertimbangkan

AKSESIBILITAS
  □ Contrast ratio memenuhi WCAG AA minimum
  □ Touch target minimum 48×48dp
  □ Semua elemen interaktif punya accessibility label
  □ Font scaling tidak merusak layout di scale 1.3×

PLATFORM
  □ Safe area (notch, home indicator) ditangani
  □ Android back gesture dan iOS swipe-back bekerja
  □ Keyboard avoidance berfungsi di semua form
```

---

## Appendix B: Design File Structure

```
PLA Design System/
├── 🎨 Foundations/
│   ├── Color Tokens (Light & Dark)
│   ├── Typography Scale
│   ├── Spacing & Grid
│   ├── Elevation & Shadow
│   └── Corner Radius
├── 🔩 Components/
│   ├── Buttons (all variants & states)
│   ├── Cards (all variants)
│   ├── Input Fields
│   ├── Progress Components
│   ├── Bottom Navigation Bar
│   ├── Top App Bar
│   ├── Chips & Tags
│   ├── Bottom Sheet
│   ├── Empty States
│   └── Snackbar & Toast
├── 📱 Screens/
│   ├── Onboarding Flow (4 screens)
│   ├── Home Dashboard
│   ├── Roadmap Screen + Topic Detail Sheet
│   ├── Quiz Hub + Quiz Session (fullscreen)
│   ├── RAG Tutor Chat
│   └── Profile + Settings
├── 🌙 Themes/
│   ├── Light Mode
│   └── Dark Mode
└── 📐 Prototypes/
    ├── Main Navigation Flow
    ├── Onboarding → Dashboard Flow
    ├── Quiz Interaction Flow
    └── RAG Tutor Chat Flow
```

---

*DRD v1.0 — Personal Learning Agent | Confidential*
