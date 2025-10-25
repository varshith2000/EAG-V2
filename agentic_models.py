from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime
from enum import Enum

class UserPreferences(BaseModel):
    """User preferences for the agentic system"""
    creative_task_type: str = Field(default="Mathematical visualizations", description="Type of creative tasks user enjoys")
    visual_style: str = Field(default="Minimalist and clean", description="Preferred visual style")
    interest_areas: List[str] = Field(default=["Science and technology"], description="User's areas of interest")
    location: Optional[str] = None
    favorite_topics: List[str] = Field(default_factory=list)
    cultural_context: Optional[str] = None

class TaskType(str, Enum):
    MATHEMATICAL = "mathematical"
    SCIENTIFIC = "scientific"
    EDUCATIONAL = "educational"
    DATA_VISUALIZATION = "data_visualization"

class TaskComplexity(str, Enum):
    SIMPLE = "simple"
    MODERATE = "moderate"
    COMPLEX = "complex"

class TaskObjective(BaseModel):
    """Structured representation of task objectives"""
    primary_goal: str = Field(description="Main goal of the task")
    sub_tasks: List[str] = Field(default_factory=list, description="Sub-tasks to achieve the goal")
    expected_output: str = Field(description="Expected output format")
    complexity: TaskComplexity = Field(default=TaskComplexity.MODERATE)
    task_type: TaskType = Field(default=TaskType.MATHEMATICAL)

class PerceptualElement(BaseModel):
    """Individual element perceived from the prompt"""
    element_type: str = Field(description="Type of element (number, operation, concept, etc.)")
    value: Any = Field(description="Value of the element")
    confidence: float = Field(ge=0.0, le=1.0, description="Confidence in perception")
    context: str = Field(description="Context of the element")
    importance_score: float = Field(ge=0.0, le=1.0, description="Importance score for the element")

class PerceptionResult(BaseModel):
    """Result of perception layer processing"""
    original_prompt: str = Field(description="Original user prompt")
    perceived_elements: List[PerceptualElement] = Field(description="Elements perceived from prompt")
    task_objective: TaskObjective = Field(description="Structured task objective")
    key_entities: List[str] = Field(default_factory=list, description="Key entities identified")
    mathematical_concepts: List[str] = Field(default_factory=list, description="Mathematical concepts involved")
    visualization_requirements: List[str] = Field(default_factory=list, description="Visualization requirements")
    perceptual_summary: str = Field(description="Summary of perception")

class MemoryEntry(BaseModel):
    """Individual memory entry"""
    id: str = Field(description="Unique identifier for memory entry")
    timestamp: datetime = Field(default_factory=datetime.now)
    content: str = Field(description="Content of the memory")
    memory_type: str = Field(description="Type of memory (fact, procedure, experience, etc.)")
    relevance_score: float = Field(ge=0.0, le=1.0, description="Relevance score")
    tags: List[str] = Field(default_factory=list, description="Tags for categorization")
    associated_concepts: List[str] = Field(default_factory=list, description="Related concepts")

class MemoryState(BaseModel):
    """Current state of memory layer"""
    working_memory: List[MemoryEntry] = Field(default_factory=list, description="Current working memory")
    long_term_memory: List[MemoryEntry] = Field(default_factory=list, description="Long term memory")
    relevant_facts: List[str] = Field(default_factory=list, description="Facts relevant to current task")
    procedural_knowledge: List[str] = Field(default_factory=list, description="Procedural knowledge")
    context_history: List[str] = Field(default_factory=list, description="Recent context history")
    memory_summary: str = Field(description="Summary of relevant memory content")

class DecisionOption(BaseModel):
    """Option for decision making"""
    action: str = Field(description="Action to take")
    tool: Optional[str] = Field(description="Tool to use")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="Parameters for the action")
    confidence: float = Field(ge=0.0, le=1.0, description="Confidence in this option")
    expected_outcome: str = Field(description="Expected outcome of this action")

class DecisionResult(BaseModel):
    """Result of decision layer"""
    selected_action: str = Field(description="Selected action")
    tool: Optional[str] = Field(description="Tool to use")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="Parameters for the action")
    rationale: str = Field(description="Rationale for the decision")
    confidence: float = Field(ge=0.0, le=1.0, description="Confidence in decision")
    alternative_options: List[DecisionOption] = Field(default_factory=list, description="Alternative options considered")
    execution_plan: List[str] = Field(default_factory=list, description="Step-by-step execution plan")

class ActionResult(BaseModel):
    """Result of executing an action"""
    action: str = Field(description="Action that was executed")
    tool: Optional[str] = Field(description="Tool that was used")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="Parameters used")
    result: Any = Field(description="Result of the action")
    success: bool = Field(description="Whether the action was successful")
    error_message: Optional[str] = Field(description="Error message if action failed")
    execution_time: float = Field(description="Time taken to execute action")

class AgentState(BaseModel):
    """Complete state of the agentic system"""
    user_preferences: UserPreferences = Field(description="User preferences")
    current_perception: Optional[PerceptionResult] = Field(default=None, description="Current perception")
    current_memory: MemoryState = Field(description="Current memory state")
    current_decision: Optional[DecisionResult] = Field(default=None, description="Current decision")
    action_history: List[ActionResult] = Field(default_factory=list, description="History of actions taken")
    conversation_context: List[str] = Field(default_factory=list, description="Conversation context")
    iteration_count: int = Field(default=0, description="Current iteration count")
    task_completed: bool = Field(default=False, description="Whether the task is completed")
    final_result: Optional[Any] = Field(default=None, description="Final result of the task")