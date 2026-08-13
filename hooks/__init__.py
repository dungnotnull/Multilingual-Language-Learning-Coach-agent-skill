"""
Hook System for Multilingual Language Tutor
Provides lifecycle hooks for session management, state synchronization, and event handling.
"""

from typing import Callable, Dict, Any, List, Optional
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
import json


class HookPriority(Enum):
    """Priority levels for hook execution"""
    CRITICAL = 0
    HIGH = 1
    NORMAL = 2
    LOW = 3


class HookType(Enum):
    """Types of hooks available in the system"""
    BEFORE_ASSESSMENT = "before_assessment"
    AFTER_ASSESSMENT = "after_assessment"
    BEFORE_LESSON = "before_lesson"
    AFTER_LESSON = "after_lesson"
    ON_ERROR_TRIGGERED = "on_error_triggered"
    BEFORE_SRS_UPDATE = "before_srs_update"
    AFTER_SRS_UPDATE = "after_srs_update"
    ON_SESSION_START = "on_session_start"
    ON_SESSION_END = "on_session_end"
    ON_AFFECTIVE_FILTER_HIGH = "on_affective_filter_high"
    ON_PLATEAU_DETECTED = "on_plateau_detected"
    ON_BREAKTHROUGH_DETECTED = "on_breakthrough_detected"


@dataclass
class HookContext:
    """Context passed to hook functions"""
    hook_type: HookType
    timestamp: datetime
    session_id: str
    learner_id: str
    language: str
    current_level: str
    data: Dict[str, Any]

    def to_dict(self) -> Dict:
        """Convert context to dictionary for logging"""
        return {
            "hook_type": self.hook_type.value,
            "timestamp": self.timestamp.isoformat(),
            "session_id": self.session_id,
            "learner_id": self.learner_id,
            "language": self.language,
            "current_level": self.current_level,
            "data": self.data
        }


@dataclass
class HookResult:
    """Result returned from hook execution"""
    success: bool
    data: Dict[str, Any]
    message: Optional[str] = None
    error: Optional[str] = None
    modified_context: Optional[Dict[str, Any]] = None


class HookFunction:
    """Represents a registered hook function"""

    def __init__(
        self,
        name: str,
        hook_type: HookType,
        func: Callable[[HookContext], HookResult],
        priority: HookPriority = HookPriority.NORMAL,
        enabled: bool = True,
        metadata: Optional[Dict[str, Any]] = None
    ):
        self.name = name
        self.hook_type = hook_type
        self.func = func
        self.priority = priority
        self.enabled = enabled
        self.metadata = metadata or {}
        self.execution_count = 0
        self.last_executed = None
        self.execution_time_ms = []

    def execute(self, context: HookContext) -> HookResult:
        """Execute the hook function"""
        import time
        start = time.time()

        try:
            result = self.func(context)
            self.execution_count += 1
            self.last_executed = datetime.now()
            execution_time = (time.time() - start) * 1000
            self.execution_time_ms.append(execution_time)
            return result
        except Exception as e:
            self.execution_count += 1
            self.last_executed = datetime.now()
            execution_time = (time.time() - start) * 1000
            self.execution_time_ms.append(execution_time)
            return HookResult(
                success=False,
                data={},
                error=str(e)
            )


class HookRegistry:
    """Registry for managing all hooks in the system"""

    def __init__(self):
        self.hooks: Dict[HookType, List[HookFunction]] = {}
        for hook_type in HookType:
            self.hooks[hook_type] = []

        self.execution_log: List[Dict] = []

    def register(
        self,
        name: str,
        hook_type: HookType,
        func: Callable[[HookContext], HookResult],
        priority: HookPriority = HookPriority.NORMAL,
        enabled: bool = True,
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """Register a new hook function"""
        hook_func = HookFunction(name, hook_type, func, priority, enabled, metadata)
        self.hooks[hook_type].append(hook_func)
        # Sort by priority (lower number = higher priority)
        self.hooks[hook_type].sort(key=lambda x: x.priority.value)

    def unregister(self, name: str, hook_type: HookType) -> bool:
        """Unregister a hook function"""
        hooks = self.hooks[hook_type]
        for i, hook in enumerate(hooks):
            if hook.name == name:
                hooks.pop(i)
                return True
        return False

    def enable(self, name: str, hook_type: HookType) -> bool:
        """Enable a hook function"""
        hooks = self.hooks[hook_type]
        for hook in hooks:
            if hook.name == name:
                hook.enabled = True
                return True
        return False

    def disable(self, name: str, hook_type: HookType) -> bool:
        """Disable a hook function"""
        hooks = self.hooks[hook_type]
        for hook in hooks:
            if hook.name == name:
                hook.enabled = False
                return True
        return False

    def execute_hooks(
        self,
        hook_type: HookType,
        context: HookContext,
        stop_on_failure: bool = False
    ) -> List[HookResult]:
        """Execute all enabled hooks of a given type"""
        results = []

        for hook_func in self.hooks[hook_type]:
            if not hook_func.enabled:
                continue

            try:
                result = hook_func.execute(context)
                results.append(result)

                # Log execution
                self.execution_log.append({
                    "hook_name": hook_func.name,
                    "hook_type": hook_type.value,
                    "timestamp": datetime.now().isoformat(),
                    "success": result.success,
                    "execution_time_ms": hook_func.execution_time_ms[-1] if hook_func.execution_time_ms else None
                })

                # If hook modified context, update context for next hooks
                if result.modified_context:
                    for key, value in result.modified_context.items():
                        context.data[key] = value

                # Stop on failure if configured
                if stop_on_failure and not result.success:
                    break

            except Exception as e:
                results.append(HookResult(
                    success=False,
                    data={},
                    error=str(e)
                ))

                if stop_on_failure:
                    break

        return results

    def get_hook_statistics(self) -> Dict[str, Any]:
        """Get statistics about hook executions"""
        stats = {
            "total_hooks": sum(len(hooks) for hooks in self.hooks.values()),
            "enabled_hooks": sum(len([h for h in hooks if h.enabled]) for hooks in self.hooks.values()),
            "total_executions": sum(h.execution_count for hooks in self.hooks.values() for h in hooks),
            "by_type": {}
        }

        for hook_type, hooks in self.hooks.items():
            executions = sum(h.execution_count for h in hooks)
            avg_time = None
            if hooks:
                all_times = [t for h in hooks for t in h.execution_time_ms]
                if all_times:
                    avg_time = sum(all_times) / len(all_times)

            stats["by_type"][hook_type.value] = {
                "registered": len(hooks),
                "enabled": len([h for h in hooks if h.enabled]),
                "executions": executions,
                "avg_execution_time_ms": avg_time
            }

        return stats


# Global hook registry
hook_registry = HookRegistry()


def register_hook(
    hook_type: HookType,
    name: Optional[str] = None,
    priority: HookPriority = HookPriority.NORMAL,
    enabled: bool = True,
    metadata: Optional[Dict[str, Any]] = None
):
    """Decorator for registering hook functions"""
    def decorator(func):
        hook_name = name or func.__name__
        hook_registry.register(
            name=hook_name,
            hook_type=hook_type,
            func=func,
            priority=priority,
            enabled=enabled,
            metadata=metadata
        )
        return func
    return decorator


def execute_hooks(hook_type: HookType, context: HookContext, stop_on_failure: bool = False) -> List[HookResult]:
    """Execute hooks of a given type"""
    return hook_registry.execute_hooks(hook_type, context, stop_on_failure)
