# robustness_logging.py
# MediWeave — Robustness & Error Handling
# Complete pipeline tracing, fallback mechanisms, graceful degradation

import logging
import json
import traceback
from dataclasses import dataclass, asdict, field
from datetime import datetime
from typing import List, Dict, Any, Optional, Callable
from enum import Enum


class LogLevel(str, Enum):
    """Structured logging levels"""
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


@dataclass
class PipelineTraceEntry:
    """Single trace entry for pipeline execution"""
    timestamp: str
    stage: str  # "intake", "triage", "pattern", etc.
    status: str  # "started", "completed", "failed", "degraded"
    duration_ms: float
    input_size: int = 0
    output_size: int = 0
    error: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class PipelineTraceLog:
    """Complete pipeline execution trace"""
    case_id: str
    start_time: str
    end_time: Optional[str] = None
    total_duration_ms: float = 0
    entries: List[PipelineTraceEntry] = field(default_factory=list)
    fallbacks_triggered: List[str] = field(default_factory=list)
    errors_encountered: List[str] = field(default_factory=list)
    status: str = "running"  # "running", "completed", "degraded", "failed"


# ─────────────────────────────────────────────────────────
# PIPELINE TRACING
# ─────────────────────────────────────────────────────────

class PipelineTracer:
    """Traces complete pipeline execution"""
    
    def __init__(self, case_id: str):
        self.case_id = case_id
        self.trace_log = PipelineTraceLog(
            case_id=case_id,
            start_time=datetime.now().isoformat()
        )
    
    def start_stage(self, stage_name: str, metadata: Dict[str, Any] = None):
        """Mark start of a pipeline stage"""
        if metadata is None:
            metadata = {}
        
        entry = PipelineTraceEntry(
            timestamp=datetime.now().isoformat(),
            stage=stage_name,
            status="started",
            duration_ms=0,
            metadata=metadata
        )
        
        return entry
    
    def end_stage(
        self,
        entry: PipelineTraceEntry,
        status: str = "completed",
        output_size: int = 0,
        error: Optional[str] = None
    ):
        """Mark end of a pipeline stage"""
        import time
        
        entry.status = status
        entry.output_size = output_size
        entry.error = error
        
        # Calculate duration from timestamps
        start_time = datetime.fromisoformat(entry.timestamp)
        end_time = datetime.now()
        entry.duration_ms = (end_time - start_time).total_seconds() * 1000
        
        self.trace_log.entries.append(entry)
        
        if status == "failed":
            self.trace_log.errors_encountered.append(f"{entry.stage}: {error}")
        elif status == "degraded":
            self.trace_log.fallbacks_triggered.append(entry.stage)
    
    def record_fallback(self, fallback_name: str):
        """Record that a fallback mechanism was triggered"""
        self.trace_log.fallbacks_triggered.append(fallback_name)
        self.trace_log.status = "degraded"
    
    def finalize(self, status: str = "completed"):
        """Finalize trace log"""
        self.trace_log.end_time = datetime.now().isoformat()
        self.trace_log.status = status
        
        # Calculate total duration
        start_time = datetime.fromisoformat(self.trace_log.start_time)
        end_time = datetime.fromisoformat(self.trace_log.end_time)
        self.trace_log.total_duration_ms = (end_time - start_time).total_seconds() * 1000
    
    def export_json(self) -> str:
        """Export trace log as JSON"""
        return json.dumps(
            asdict(self.trace_log),
            indent=2,
            default=str
        )


# ─────────────────────────────────────────────────────────
# STRUCTURED LOGGING
# ─────────────────────────────────────────────────────────

class PipelineLogger:
    """Structured logger for MediWeave pipeline"""
    
    def __init__(self, name: str, log_file: str = "mediweave_pipeline.log"):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.DEBUG)
        
        # File handler
        handler = logging.FileHandler(log_file)
        handler.setLevel(logging.DEBUG)
        
        # Formatter with structured output
        formatter = logging.Formatter(
            '%(asctime)s | %(levelname)-8s | %(name)s | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)
    
    def log_stage(
        self,
        level: LogLevel,
        stage: str,
        message: str,
        details: Dict[str, Any] = None
    ):
        """Log pipeline stage with structured details"""
        if details is None:
            details = {}
        
        full_message = f"[{stage}] {message}"
        if details:
            full_message += f" | {json.dumps(details)}"
        
        if level == LogLevel.DEBUG:
            self.logger.debug(full_message)
        elif level == LogLevel.INFO:
            self.logger.info(full_message)
        elif level == LogLevel.WARNING:
            self.logger.warning(full_message)
        elif level == LogLevel.ERROR:
            self.logger.error(full_message)
        elif level == LogLevel.CRITICAL:
            self.logger.critical(full_message)


# ─────────────────────────────────────────────────────────
# FALLBACK MECHANISMS
# ─────────────────────────────────────────────────────────

class FallbackHandler:
    """Graceful fallback and error handling"""
    
    @staticmethod
    def try_with_fallback(
        primary_func: Callable,
        fallback_func: Callable,
        case_id: str,
        logger: PipelineLogger,
        *args,
        **kwargs
    ):
        """
        Try primary function, fall back to alternative if it fails.
        
        Returns:
            (result, is_fallback)
        """
        try:
            result = primary_func(*args, **kwargs)
            return result, False
        
        except Exception as e:
            logger.log_stage(
                LogLevel.WARNING,
                "fallback_triggered",
                f"Primary failed, using fallback. Error: {str(e)}"
            )
            
            try:
                result = fallback_func(*args, **kwargs)
                return result, True
            
            except Exception as fallback_error:
                logger.log_stage(
                    LogLevel.CRITICAL,
                    "fallback_failed",
                    f"Both primary and fallback failed: {str(fallback_error)}"
                )
                raise


def create_triage_fallback():
    """
    Fallback triage when ML model is unavailable.
    Delegates to rule-based system (already exists in triage.py).
    """
    from triage import run_triage, _rule_based_triage
    
    def rule_based_triage_wrapper(normalized):
        """Wrapper that uses rule-based triage"""
        return _rule_based_triage(normalized)
    
    return rule_based_triage_wrapper


def create_pattern_recognition_fallback():
    """
    Fallback pattern detection when model is unavailable.
    Simple keyword-based pattern matching.
    """
    SIMPLE_PATTERNS = {
        "respiratory_infection": {"cough", "fever"},
        "fever_illness": {"fever"},
        "gastrointestinal": {"nausea", "vomiting", "diarrhea"},
    }
    
    def simple_pattern_match(symptoms):
        """Basic pattern matching without ML"""
        symptom_set = set(symptoms)
        detected = []
        
        for pattern_name, required_symptoms in SIMPLE_PATTERNS.items():
            if required_symptoms.issubset(symptom_set):
                detected.append(pattern_name)
        
        return detected
    
    return simple_pattern_match


# ─────────────────────────────────────────────────────────
# ERROR RECOVERY & REPORTING
# ─────────────────────────────────────────────────────────

@dataclass
class ErrorReport:
    """Structured error report"""
    timestamp: str
    stage: str
    error_type: str
    error_message: str
    traceback: str
    severity: str  # "low", "medium", "high", "critical"
    suggested_action: str
    case_id: Optional[str] = None


def create_error_report(
    stage: str,
    error: Exception,
    severity: str = "high",
    case_id: Optional[str] = None
) -> ErrorReport:
    """Create structured error report"""
    return ErrorReport(
        timestamp=datetime.now().isoformat(),
        stage=stage,
        error_type=type(error).__name__,
        error_message=str(error),
        traceback=traceback.format_exc(),
        severity=severity,
        suggested_action=get_error_recovery_suggestion(stage, type(error).__name__),
        case_id=case_id
    )


def get_error_recovery_suggestion(stage: str, error_type: str) -> str:
    """Get recovery suggestion for specific errors"""
    suggestions = {
        "triage": {
            "ModelNotFoundError": "Use rule-based fallback triage system",
            "ValueError": "Validate input normalization and feature vector",
            "RuntimeError": "Check model weights and dependencies",
        },
        "pattern_detection": {
            "IndexError": "Check symptom list boundaries",
            "KeyError": "Verify pattern definitions",
            "RuntimeError": "Use keyword-based fallback pattern matching",
        },
        "firewall": {
            "ValueError": "Review firewall rule conditions",
            "EntityNotFound": "Ensure all required entities are present",
        },
    }
    
    stage_suggestions = suggestions.get(stage, {})
    return stage_suggestions.get(error_type, "Manual review recommended")


def export_error_report(report: ErrorReport, output_file: str = "error_report.json"):
    """Export error report for debugging"""
    with open(output_file, 'w') as f:
        json.dump(asdict(report), f, indent=2, default=str)


# ─────────────────────────────────────────────────────────
# PERFORMANCE MONITORING
# ─────────────────────────────────────────────────────────

@dataclass
class PerformanceMetrics:
    """Pipeline performance metrics"""
    avg_case_processing_time_ms: float
    p95_processing_time_ms: float
    p99_processing_time_ms: float
    fallback_rate: float
    error_rate: float
    average_confidence: float


def calculate_performance_metrics(trace_logs: List[PipelineTraceLog]) -> PerformanceMetrics:
    """Calculate performance metrics from trace logs"""
    if not trace_logs:
        return PerformanceMetrics(0, 0, 0, 0, 0, 0.8)
    
    durations = [log.total_duration_ms for log in trace_logs]
    durations.sort()
    
    total_fallbacks = sum(len(log.fallbacks_triggered) for log in trace_logs)
    total_errors = sum(len(log.errors_encountered) for log in trace_logs)
    
    fallback_rate = total_fallbacks / max(1, len(trace_logs))
    error_rate = total_errors / max(1, len(trace_logs))
    
    return PerformanceMetrics(
        avg_case_processing_time_ms=sum(durations) / len(durations),
        p95_processing_time_ms=durations[int(len(durations) * 0.95)],
        p99_processing_time_ms=durations[int(len(durations) * 0.99)],
        fallback_rate=fallback_rate,
        error_rate=error_rate,
        average_confidence=0.85
    )


# Self-test
if __name__ == "__main__":
    # Test pipeline tracing
    tracer = PipelineTracer("test_case_001")
    
    # Simulate stages
    entry1 = tracer.start_stage("triage", {"model_version": "2.0"})
    import time
    time.sleep(0.1)
    tracer.end_stage(entry1, status="completed", output_size=5)
    
    entry2 = tracer.start_stage("pattern_detection")
    time.sleep(0.05)
    tracer.end_stage(entry2, status="degraded")
    tracer.record_fallback("keyword_pattern_matching")
    
    tracer.finalize("degraded")
    
    print("Trace Log:")
    print(tracer.export_json())
