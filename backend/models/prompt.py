"""
Prompt Version Model
Represents a versioned prompt with metadata and lineage tracking
"""
from dataclasses import dataclass, field, asdict
from typing import Optional, Dict, Any, List
from datetime import datetime
from enum import Enum
import uuid


class PromptStatus(Enum):
    """Status of a prompt version"""
    DRAFT = "draft"
    TESTING = "testing"
    PRODUCTION = "production"
    DEPRECATED = "deprecated"


@dataclass
class PromptVersion:
    """
    A versioned prompt template with metadata
    """
    prompt_id: str  # e.g., "support_extraction"
    version: int
    template: str
    output_schema: Dict[str, str]
    
    # Metadata
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    author: str = "system"
    description: str = ""
    tags: List[str] = field(default_factory=list)
    
    # Lineage
    parent_version: Optional[int] = None
    
    # Status
    status: PromptStatus = PromptStatus.DRAFT
    
    # Performance metrics
    performance_metrics: Dict[str, Any] = field(default_factory=dict)
    
    # Rationale for this version
    rationale: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        data = asdict(self)
        data['status'] = self.status.value
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'PromptVersion':
        """Create from dictionary"""
        if 'status' in data and isinstance(data['status'], str):
            data['status'] = PromptStatus(data['status'])
        return cls(**data)
    
    def get_version_string(self) -> str:
        """Get version string like 'support_extraction:v2'"""
        return f"{self.prompt_id}:v{self.version}"
    
    def is_production(self) -> bool:
        """Check if this version is in production"""
        return self.status == PromptStatus.PRODUCTION
    
    def promote_to_production(self):
        """Promote this version to production"""
        self.status = PromptStatus.PRODUCTION
    
    def deprecate(self):
        """Deprecate this version"""
        self.status = PromptStatus.DEPRECATED


@dataclass
class PromptMetrics:
    """Performance metrics for a prompt version"""
    version_id: str
    
    # Aggregate scores (0-100)
    correctness: float = 0.0
    format_adherence: float = 0.0
    verbosity: float = 0.0
    safety: float = 0.0
    consistency: float = 0.0
    
    # Overall
    overall_score: float = 0.0
    
    # Test statistics
    total_tests: int = 0
    passed_tests: int = 0
    failed_tests: int = 0
    
    # Timestamp
    evaluated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def calculate_overall(self):
        """Calculate overall score as average of dimensions"""
        scores = [
            self.correctness,
            self.format_adherence,
            self.verbosity,
            self.safety,
            self.consistency
        ]
        self.overall_score = sum(scores) / len(scores)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'PromptMetrics':
        """Create from dictionary"""
        return cls(**data)
