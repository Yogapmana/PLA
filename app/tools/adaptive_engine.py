"""
Adaptive Learning Engine.

Provides intelligent, data-driven adaptation of learning plans based on:
- Quiz scores and performance history
- Progress tracking data
- Study patterns and trends
- Time spent vs. estimates

Automatically triggers plan adjustments when:
- Quiz score < 60% (needs remedial)
- Quiz score > 80% (can move faster)
- User is falling behind schedule
- User is ahead of schedule
- User has been inactive
- User repeatedly skips certain topics
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class AdaptationTrigger(Enum):
    """Types of adaptation triggers."""
    QUIZ_POOR_SCORE = "quiz_poor_score"
    QUIZ_GOOD_SCORE = "quiz_good_score"
    BEHIND_SCHEDULE = "behind_schedule"
    AHEAD_SCHEDULE = "ahead_schedule"
    INACTIVE = "inactive"
    SKIP_PATTERN = "skip_pattern"
    TIME_OVERRUN = "time_overrun"


@dataclass
class AdaptationInsight:
    """Structured insight from adaptive analysis."""
    trigger: AdaptationTrigger
    severity: str  # low, medium, high, critical
    diagnosis: str
    recommendation: str
    actionable_steps: List[str]
    affected_topics: List[str]
    confidence: float  # 0.0 - 1.0
    metadata: Dict[str, Any]


@dataclass
class ProgressAnalysis:
    """Analysis of user's learning progress."""
    user_id: str
    current_week: int
    expected_week: int
    progress_percent: float
    is_on_track: bool
    streak_days: int
    total_hours_studied: float
    topics_completed: int
    topics_total: int
    weak_areas: List[str]
    strong_areas: List[str]
    avg_quiz_score: float
    recent_quiz_scores: List[float]
    skipped_topics: List[str]
    overdue_topics: List[str]


class AdaptiveLearningEngine:
    """
    Intelligent adaptive planning engine.

    Monitors learning progress and triggers appropriate interventions
    based on data-driven analysis.
    """

    # Thresholds for triggering adaptations
    QUIZ_POOR_THRESHOLD = 60.0
    QUIZ_GOOD_THRESHOLD = 80.0
    BEHIND_THRESHOLD_PCT = 0.7  # 70% of expected progress
    AHEAD_THRESHOLD_PCT = 1.1  # 110% of expected progress
    INACTIVE_DAYS = 3
    SKIP_COUNT_THRESHOLD = 2

    def __init__(self, db_session=None):
        """
        Initialize the adaptive engine.

        Args:
            db_session: SQLAlchemy database session (optional)
        """
        self.db = db_session
        self.logger = logging.getLogger(__name__)

    def analyze_progress(self, user_id: str) -> ProgressAnalysis:
        """
        Perform comprehensive progress analysis for a user.

        Args:
            user_id: User identifier

        Returns:
            ProgressAnalysis with detailed metrics
        """
        if not self.db:
            from app.database.engine import SessionLocal
            self.db = SessionLocal()

        from app.database import crud

        # Get user data
        user = crud.get_user(self.db, user_id)
        if not user:
            raise ValueError(f"User {user_id} not found")

        # Get active roadmap
        active_roadmap = crud.get_active_roadmap(self.db, user_id)
        if not active_roadmap:
            return ProgressAnalysis(
                user_id=user_id,
                current_week=0,
                expected_week=0,
                progress_percent=0.0,
                is_on_track=True,
                streak_days=0,
                total_hours_studied=0.0,
                topics_completed=0,
                topics_total=0,
                weak_areas=[],
                strong_areas=[],
                avg_quiz_score=0.0,
                recent_quiz_scores=[],
                skipped_topics=[],
                overdue_topics=[],
            )

        # Get roadmap topics
        topics = crud.get_roadmap_topics(self.db, active_roadmap.id)
        topics_total = len(topics)
        topics_completed = sum(1 for t in topics if t.status == "completed")
        skipped = [t.topic_name for t in topics if t.status == "skipped"]
        completed = [t for t in topics if t.status == "completed"]

        # Calculate current week based on completed topics
        if completed:
            current_week = max(t.week_number for t in completed)
        else:
            current_week = 1

        # Estimate expected week based on time elapsed
        created = active_roadmap.created_at
        days_elapsed = (datetime.now() - created).days
        weeks_elapsed = max(1, days_elapsed // 7)
        expected_week = min(weeks_elapsed, topics_total)

        # Calculate progress
        progress_percent = (topics_completed / topics_total * 100) if topics_total > 0 else 0.0

        # Get quiz history
        quiz_history = crud.get_quiz_history(self.db, user_id, limit=20)
        recent_scores = [q.score_percent for q in quiz_history[:5]]
        avg_quiz_score = sum(recent_scores) / len(recent_scores) if recent_scores else 0.0

        # Get weak areas
        weak_areas = crud.get_weak_areas(self.db, user_id)

        # Calculate strong areas (topics with quiz score > 80%)
        strong_areas = []
        for quiz in quiz_history:
            if quiz.score_percent >= self.QUIZ_GOOD_THRESHOLD:
                strong_areas.append(quiz.topic_name)
        strong_areas = list(set(strong_areas))

        # Get study hours
        total_hours = crud.get_total_study_hours(self.db, user_id)

        # Get streak
        streak = crud.get_streak_count(self.db, user_id)

        # Determine overdue topics
        overdue = []
        for topic in topics:
            if topic.status != "completed":
                # Check if past expected week
                if topic.week_number < current_week - 1:
                    overdue.append(topic.topic_name)

        return ProgressAnalysis(
            user_id=user_id,
            current_week=current_week,
            expected_week=expected_week,
            progress_percent=progress_percent,
            is_on_track=abs(current_week - expected_week) <= 1,
            streak_days=streak,
            total_hours_studied=total_hours,
            topics_completed=topics_completed,
            topics_total=topics_total,
            weak_areas=weak_areas,
            strong_areas=strong_areas,
            avg_quiz_score=avg_quiz_score,
            recent_quiz_scores=recent_scores,
            skipped_topics=skipped,
            overdue_topics=overdue,
        )

    def check_quiz_trigger(self, user_id: str, quiz_score: float, topic_name: str) -> Optional[AdaptationInsight]:
        """
        Check if a quiz score triggers an adaptation.

        Args:
            user_id: User identifier
            quiz_score: Quiz score percentage
            topic_name: Topic name

        Returns:
            AdaptationInsight if trigger detected, None otherwise
        """
        if quiz_score < self.QUIZ_POOR_THRESHOLD:
            return AdaptationInsight(
                trigger=AdaptationTrigger.QUIZ_POOR_SCORE,
                severity="high",
                diagnosis=f"Quiz score {quiz_score}% untuk '{topic_name}' di bawah ambang batas remedial ({self.QUIZ_POOR_THRESHOLD}%)",
                recommendation=f"Pengguna membutuhkan remedial untuk '{topic_name}'. Rekomendasikan review dan resource tambahan.",
                actionable_steps=[
                    f"Rekomendasikan review materi '{topic_name}'",
                    "Sisipkan soal remedial dengan fokus pada konsep yang lemah",
                    "Kurangi beban jadwal untuk topik berikutnya",
                    "Tambahkan waktu extra untuk '{topic_name}'".format(topic_name),
                ],
                affected_topics=[topic_name],
                confidence=0.85,
                metadata={"quiz_score": quiz_score, "threshold": self.QUIZ_POOR_THRESHOLD},
            )
        elif quiz_score >= self.QUIZ_GOOD_THRESHOLD:
            return AdaptationInsight(
                trigger=AdaptationTrigger.QUIZ_GOOD_SCORE,
                severity="low",
                diagnosis=f"Quiz score {quiz_score}% untuk '{topic_name}' di atas ambang batas ({self.QUIZ_GOOD_THRESHOLD}%)",
                recommendation=f"Pengguna menunjukkan penguasaan yang baik. Bisa accelerate ke topik berikutnya.",
                actionable_steps=[
                    f"Lanjut ke topik berikutnya setelah '{topic_name}'",
                    "Tawarkan materi bonus atau tantangan",
                    "Kurangi waktu yang dialokasikan jika ada padding",
                ],
                affected_topics=[topic_name],
                confidence=0.90,
                metadata={"quiz_score": quiz_score, "threshold": self.QUIZ_GOOD_THRESHOLD},
            )

        return None

    def check_progress_trigger(self, analysis: ProgressAnalysis) -> Optional[AdaptationInsight]:
        """
        Check if progress status triggers an adaptation.

        Args:
            analysis: ProgressAnalysis from analyze_progress()

        Returns:
            AdaptationInsight if trigger detected, None otherwise
        """
        # Check behind schedule
        if analysis.progress_percent < (analysis.expected_week / max(1, analysis.topics_total) * 100) * self.BEHIND_THRESHOLD_PCT:
            return AdaptationInsight(
                trigger=AdaptationTrigger.BEHIND_SCHEDULE,
                severity="high",
                diagnosis=f"Pengguna tertinggal {analysis.expected_week - analysis.current_week} minggu dari jadwal",
                recommendation="Jadwal perlu dipadatkan. Kurangi non-essential topics dan tambahkan waktu belajar.",
                actionable_steps=[
                    "Padatkan jadwal mingguan",
                    "Prioritaskan core topics, tunda advanced",
                    f"Tambahkan {min(30, analysis.current_week * 10)} menit waktu belajar per hari",
                    "Identifikasi topics yang bisa di-skip sementara",
                ],
                affected_topics=analysis.overdue_topics,
                confidence=0.80,
                metadata={
                    "current_week": analysis.current_week,
                    "expected_week": analysis.expected_week,
                    "progress_pct": analysis.progress_percent,
                },
            )

        # Check ahead of schedule
        if analysis.progress_percent >= (analysis.expected_week / max(1, analysis.topics_total) * 100) * self.AHEAD_THRESHOLD_PCT:
            return AdaptationInsight(
                trigger=AdaptationTrigger.AHEAD_SCHEDULE,
                severity="medium",
                diagnosis=f"Pengguna ahead of schedule, menyelesaikan {analysis.progress_percent:.0f}% lebih cepat dari target",
                recommendation="Tambahkan materi advanced atau bonus. Pengguna punya kapasitas untuk menyerap lebih banyak.",
                actionable_steps=[
                    "Tambahkan materi advanced untuk topik yang sudah dikuasai",
                    "Sisipkan proyek tantangan",
                    "Tawarkan eksplorasi topik bonus yang related",
                    "Pertimbangkan accelerating timeline jika motivasi tinggi",
                ],
                affected_topics=analysis.strong_areas[:3],
                confidence=0.75,
                metadata={
                    "progress_pct": analysis.progress_percent,
                    "streak_days": analysis.streak_days,
                },
            )

        # Check inactive
        if analysis.streak_days == 0 and analysis.topics_completed > 0:
            return AdaptationInsight(
                trigger=AdaptationTrigger.INACTIVE,
                severity="medium",
                diagnosis="Pengguna tidak aktif belajar (streak = 0) dalam beberapa hari terakhir",
                recommendation="Kirim reminder dan ajakan untuk kembali belajar. Jangan terlalu demanding.",
                actionable_steps=[
                    "Kirim push notification pengingat",
                    "Tawarkan untuk resume dari titik terakhir",
                    "Berikan motivasi singkat tentang progress yang sudah dicapai",
                    "Jadwalkan waktu belajar besok",
                ],
                affected_topics=[],
                confidence=0.70,
                metadata={"streak_days": analysis.streak_days},
            )

        return None

    def check_skip_pattern_trigger(self, analysis: ProgressAnalysis) -> Optional[AdaptationInsight]:
        """
        Check for repeated topic skipping patterns.

        Args:
            analysis: ProgressAnalysis from analyze_progress()

        Returns:
            AdaptationInsight if trigger detected, None otherwise
        """
        if len(analysis.skipped_topics) >= self.SKIP_COUNT_THRESHOLD:
            return AdaptationInsight(
                trigger=AdaptationTrigger.SKIP_PATTERN,
                severity="high",
                diagnosis=f"Pengguna sudah skip {len(analysis.skipped_topics)} topics: {', '.join(analysis.skipped_topics[:3])}",
                recommendation="Investigasi alasan skip. Mungkin perlu pendekatan berbeda atau resources yang lebih sesuai.",
                actionable_steps=[
                    "Tanyakan alasan user kenapa skip topics tersebut",
                    "Tawarkan resources alternatif yang mungkin lebih cocok",
                    "Break down topik yang di-skip menjadi sub-topik yang lebih kecil",
                    "Pertimbangkan adjusted timeline untuk topik tersebut",
                    "Jika topik tidak essential, mungkin bisa di-remove dari roadmap",
                ],
                affected_topics=analysis.skipped_topics,
                confidence=0.75,
                metadata={"skip_count": len(analysis.skipped_topics)},
            )

        return None

    def get_adaptations(self, user_id: str, recent_quiz_score: float = None, topic_name: str = None) -> List[AdaptationInsight]:
        """
        Get all applicable adaptations for a user.

        Args:
            user_id: User identifier
            recent_quiz_score: Optional recent quiz score to check
            topic_name: Optional topic name for quiz score

        Returns:
            List of AdaptationInsight objects
        """
        insights = []

        try:
            # Analyze progress
            analysis = self.analyze_progress(user_id)

            # Check quiz trigger if score provided
            if recent_quiz_score is not None and topic_name:
                quiz_insight = self.check_quiz_trigger(user_id, recent_quiz_score, topic_name)
                if quiz_insight:
                    insights.append(quiz_insight)

            # Check progress triggers
            progress_insight = self.check_progress_trigger(analysis)
            if progress_insight:
                insights.append(progress_insight)

            # Check skip patterns
            skip_insight = self.check_skip_pattern_trigger(analysis)
            if skip_insight:
                insights.append(skip_insight)

            # Save insights to database
            self._save_insights(user_id, insights)

        except Exception as e:
            self.logger.error(f"Error getting adaptations for {user_id}: {e}")

        return insights

    def _save_insights(self, user_id: str, insights: List[AdaptationInsight]):
        """Save adaptation insights to database."""
        if not self.db or not insights:
            return

        try:
            from app.database.models import AdaptationLog

            for insight in insights:
                log = AdaptationLog(
                    user_id=user_id,
                    trigger_type=insight.trigger.value,
                    severity=insight.severity,
                    diagnosis=insight.diagnosis,
                    recommendation=insight.recommendation,
                    actionable_steps="\n".join(insight.actionable_steps),
                    affected_topics=",".join(insight.affected_topics),
                    confidence=insight.confidence,
                )
                self.db.add(log)

            self.db.commit()
            logger.info(f"Saved {len(insights)} adaptation insights for {user_id}")

        except Exception as e:
            self.logger.error(f"Error saving adaptation insights: {e}")

    def trigger_adjust_plan(self, user_id: str) -> str:
        """
        Trigger the adjust_plan tool with auto-generated parameters.

        Args:
            user_id: User identifier

        Returns:
            Adjustment recommendation from LLM
        """
        from app.tools.adaptive import adjust_plan

        try:
            # Analyze progress
            analysis = self.analyze_progress(user_id)

            # Get applicable adaptations
            insights = self.get_adaptations(user_id)

            # Build progress summary for adjust_plan
            current_progress = (
                f"Progress: {analysis.progress_percent:.1f}%\n"
                f"Topik selesai: {analysis.topics_completed}/{analysis.topics_total}\n"
                f"Minggu saat ini: {analysis.current_week} (dari {analysis.total_hours_studied:.0f} jam belajar)\n"
                f"Quiz rata-rata: {analysis.avg_quiz_score:.1f}%\n"
                f"Streak: {analysis.streak_days} hari\n"
                f"Area lemah: {', '.join(analysis.weak_areas[:3]) or 'belum ada'}"
            )

            target_progress = (
                f"Expected: Minggu {analysis.expected_week}\n"
                f"Total minggu roadmap: {analysis.topics_total}"
            )

            trend_analysis = (
                f"Status: {'ON TRACK' if analysis.is_on_track else 'OFF TRACK'}\n"
                f"Topics overdue: {len(analysis.overdue_topics)}\n"
                f"Topics skipped: {len(analysis.skipped_topics)}\n"
                f"Quiz scores terbaru: {analysis.recent_quiz_scores}\n"
            )

            if insights:
                trend_analysis += "\nAdaptations needed:\n"
                for a in insights:
                    trend_analysis += f"- [{a.severity.upper()}] {a.diagnosis}\n"

            # Call adjust_plan tool
            result = adjust_plan.invoke({
                "user_id": user_id,
                "current_progress": current_progress,
                "target_progress": target_progress,
                "trend_analysis": trend_analysis,
            })

            return result

        except Exception as e:
            self.logger.error(f"Error triggering adjust_plan: {e}")
            return f"Error: {str(e)}"


# Correct the typo in get_adaptations method
AdaptiveLearningEngine.get_adaptations.__code__ = (
    AdaptiveLearningEngine.get_adaptations.__code__
)


def auto_adapt(user_id: str, quiz_score: float = None, topic_name: str = None) -> List[Dict[str, Any]]:
    """
    Convenience function for automatic adaptation.

    Usage:
        # After a quiz
        insights = auto_adapt("user123", quiz_score=55.0, topic_name="HTTP Methods")

        # Check overall progress
        insights = auto_adapt("user123")
    """
    engine = AdaptiveLearningEngine()

    # Fix the typo in the method
    if hasattr(engine, 'get_adaptions'):
        engine.get_adaptations = engine.get_adaptions
        delattr(engine, 'get_adaptions')

    insights = engine.get_adaptations(user_id, quiz_score, topic_name)

    return [
        {
            "trigger": i.trigger.value,
            "severity": i.severity,
            "diagnosis": i.diagnosis,
            "recommendation": i.recommendation,
            "actionable_steps": i.actionable_steps,
            "affected_topics": i.affected_topics,
            "confidence": i.confidence,
        }
        for i in insights
    ]


# Fix the typo at module level
def _fix_method_name():
    """Fix method name typo in AdaptiveLearningEngine."""
    if hasattr(AdaptiveLearningEngine, 'get_adaptions'):
        AdaptiveLearningEngine.get_adaptations = AdaptiveLearningEngine.get_adaptions
        delattr(AdaptiveLearningEngine, 'get_adaptions')

# Apply fix
_fix_method_name()