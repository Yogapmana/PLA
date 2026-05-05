# Frontend Implementation Plan: Personal Learning Agent (React Native)

## 1. Project Initialization & Scaffolding
- [ ] Initialize Expo project using TypeScript (`npx create-expo-app pla-mobile -t expo-template-blank-typescript`)
- [ ] Set up ESLint and Prettier for code quality.
- [ ] Install essential dependencies:
  - Navigation: `@react-navigation/native`, `@react-navigation/bottom-tabs`, `@react-navigation/native-stack`
  - State Management: `zustand` or `redux-toolkit` (Zustand recommended for simplicity and performance in React Native)
  - Data Fetching/Caching: `@tanstack/react-query` (crucial for API integration and caching)
  - UI Icons: `@expo/vector-icons` (Google Material Symbols Rounded as per DRD)
  - Fonts: `@expo-google-fonts/plus-jakarta-sans`, `@expo-google-fonts/dm-sans`, `@expo-google-fonts/jetbrains-mono`
  - Local Storage (Dark Mode, Auth Token): `react-native-mmkv` or `@react-native-async-storage/async-storage`
- [ ] Configure Babel and Metro bundler (if absolute paths/aliases are needed).

## 2. Design System & Theming Implementation (Based on DRD)
- [ ] Create `theme` directory (`src/theme/`).
- [ ] Implement Color Tokens: Translate Section 12.1 of DRD into TypeScript objects (`colors.ts`).
- [ ] Implement Typography Tokens: Set up font families, sizes, weights (`typography.ts`).
- [ ] Implement Spacing & Radius Tokens: (`spacing.ts`, `radius.ts`).
- [ ] Set up Light/Dark Theme Context (`theme/index.ts` and `hooks/useTheme.ts`). Ensure seamless switching based on system preference or manual toggle, adhering to the specific dark mode principles in DRD Section 8.2.

## 3. Core Component Library Development
Build reusable UI components strictly following DRD Section 6.
- [ ] **Buttons:** Primary, Secondary, Tertiary, Danger, Disabled variants with appropriate states (pressed, loading) and animations.
- [ ] **Cards:** Default, Featured, Progress, Resource, Quiz, Tutor cards. Implement elevation/shadows correctly for light/dark modes.
- [ ] **Progress Components:** LinearProgressBar, CircularProgress, WeeklyProgressGrid, StreakBadge (with pulse animation).
- [ ] **Inputs:** Text fields, Search bar, Multiline inputs, Code inputs. Focus states and validation styles.
- [ ] **Chips & Tags:** Filter chips, Status chips (Active, Completed, Locked), Resource tags.
- [ ] **Bottom Sheet:** Reusable bottom sheet component (Compact, Scrollable, Full) for topic details and insights.
- [ ] **Empty States & Feedback:** Standardized empty state layouts and Snackbar/Toast notifications for API responses.

## 4. Navigation Architecture
Implement the navigation structure as defined in DRD Section 7.
- [ ] **Bottom Tab Navigator:** Set up Home, Roadmap, Quiz, Tutor, and Profile tabs with custom active/inactive states and animations (sliding indicator pill).
- [ ] **Stack Navigator:** Configure nested screens:
  - Onboarding Flow
  - Topic Detail, Resource Viewer (Roadmap stack)
  - Quiz Session (Fullscreen modal), Quiz Analytics
  - Tutor Session History
  - Settings
- [ ] **Top App Bar:** Create a custom header component that handles scrolling effects (elevation and backdrop blur) and context actions.

## 5. API Integration Layer
Connect the frontend to the existing FastAPI backend.
- [ ] Set up Axios instance with base URL (handling dev/prod environments).
- [ ] Implement API service modules mapping to backend endpoints:
  - `auth.ts` / `users.ts` (`POST /api/users`, `GET /api/users/{id}`)
  - `roadmap.ts` (`POST /api/roadmap`, `GET /api/users/{id}/roadmaps`)
  - `quiz.ts` (`POST /api/quiz`, `POST /api/quiz/submit`, `GET /api/users/{id}/quiz-history`)
  - `chat.ts` (`POST /api/chat`, `POST /api/rag/query`)
  - `progress.ts` (`GET /api/users/{id}/progress`, `POST /api/users/{id}/progress`)
- [ ] Configure React Query client for data fetching, caching, and background updates.

## 6. Screen Implementation & Logic
Develop the screens outlined in DRD Section 9.

### 6.1 Onboarding Flow
- [ ] Welcome Screen: Logo, value proposition, "Get Started" button with staggered entry animations.
- [ ] Goal Setup: Interactive grid selection for learning goals.
- [ ] Level & Duration: Radio cards for level, sliders/steppers for time commitment.
- [ ] Generating Screen: Loading animation (Lottie) and status text updates while calling `/api/roadmap`.

### 6.2 Home Dashboard
- [ ] User greeting and top bar.
- [ ] Today's Focus Card: Display active topic progress.
- [ ] Weekly Overview & Streak display.
- [ ] Task List: Render daily tasks with checkbox interactions.
- [ ] Quick Action Cards: "Ready Quiz" and "RAG Tutor" prompts.

### 6.3 Roadmap Screen
- [ ] Overall progress indicator and estimated completion date.
- [ ] Phase/Week sections (collapsible/expandable).
- [ ] Topic Tree: Render topics with correct status icons (completed, active, locked).
- [ ] Topic Detail Bottom Sheet: Show resources, description, and action buttons when a topic is tapped.

### 6.4 Quiz Hub & Session
- [ ] Quiz Hub: List available quizzes based on active topics and past history.
- [ ] Quiz Session (Fullscreen): Implement interactive question cards (MCQ, True/False, etc.).
- [ ] Handle state: selected answer, timer, progress bar.
- [ ] Submit logic: Call `/api/quiz/submit`, handle immediate feedback display, and process Adaptive Engine insights (auto-level up or remedial).

### 6.5 RAG Tutor Chat
- [ ] Chat Interface: User bubbles, AI bubbles, input bar.
- [ ] Integrate `/api/chat` for general queries and `/api/rag/query` for context-specific questions.
- [ ] Render source citations elegantly in the AI response bubble.
- [ ] Suggested prompts section.

### 6.6 Profile & Settings
- [ ] Display user stats (total hours, topics completed, average quiz score).
- [ ] Render earned badges/milestones.
- [ ] Settings toggles (Theme switching, notifications).

## 7. Polish, Animation & Optimization
- [ ] Refine all transitions based on DRD Section 10 (Easing curves, non-blocking animations).
- [ ] Implement Skeleton loading states for data fetching.
- [ ] Accessibility review (WCAG AA contrast checks, Touch targets >= 48dp, Accessibility labels).
- [ ] Performance profiling (React Native Reanimated for complex animations, optimizing list rendering with FlashList if necessary).

## 8. Build & Deployment Prep
- [ ] Setup `app.json` for Expo (icons, splash screen, bundle identifiers).
- [ ] Configure EAS Build for Android (APK/AAB) and iOS.
- [ ] Environment variable management for production API URLs.
