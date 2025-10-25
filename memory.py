import json
import hashlib
from typing import List, Dict, Any, Optional
from datetime import datetime
from google import genai
from agentic_models import MemoryEntry, MemoryState, PerceptionResult, UserPreferences

class MemoryLayer:
    """Memory layer for storing and retrieving relevant information"""

    def __init__(self, llm_client: genai.Client, user_preferences: UserPreferences):
        self.llm_client = llm_client
        self.user_preferences = user_preferences
        self.max_working_memory = 10

    async def update_memory(self, perception: PerceptionResult, action_history: List[Dict] = None) -> MemoryState:
        """Update memory based on new perception and action history"""
        print("="*60)
        print("MEMORY LAYER: DETAILED PROCESSING")
        print("="*60)
        print(f"MEMORY INPUT:")
        print(f"   Perception result: {perception.task_objective.primary_goal}")
        print(f"   Action history items: {len(action_history) if action_history else 0}")
        print(f"   User preferences: {self.user_preferences.creative_task_type}")
        print("-"*60)

        # Create simple memory entries
        print("STEP 1: CREATING WORKING MEMORY ENTRIES")
        working_memory = [
            MemoryEntry(
                id="task_001",
                timestamp=datetime.now(),
                content=f"Current task: {perception.task_objective.primary_goal}",
                memory_type="task_context",
                relevance_score=1.0,
                tags=["current_task", perception.task_objective.task_type.value],
                associated_concepts=perception.mathematical_concepts
            )
        ]

        # Add entries for key entities
        for i, entity in enumerate(perception.key_entities[:5]):  # Limit to first 5
            working_memory.append(
                MemoryEntry(
                    id=f"entity_{i+1:03d}",
                    timestamp=datetime.now(),
                    content=f"Key entity: {entity}",
                    memory_type="entity",
                    relevance_score=0.8,
                    tags=["entity", "context"],
                    associated_concepts=[entity]
                )
            )

        # Add entries for mathematical concepts
        for i, concept in enumerate(perception.mathematical_concepts):
            working_memory.append(
                MemoryEntry(
                    id=f"concept_{i+1:03d}",
                    timestamp=datetime.now(),
                    content=f"Mathematical concept: {concept}",
                    memory_type="concept",
                    relevance_score=0.7,
                    tags=["mathematics", "concept"],
                    associated_concepts=[concept]
                )
            )

        print(f"   Working memory entries created: {len(working_memory)}")
        print(f"   Entry types: {[entry.memory_type for entry in working_memory[:5]]}")
        print("-"*60)

        # Initialize relevant facts
        print("STEP 2: RETRIEVING RELEVANT FACTS")
        relevant_facts = [
            "ASCII values represent character codes (A=65, B=66, etc.)",
            "Exponential functions grow rapidly (e^x)",
            "INDIA ASCII values: I=73, N=78, D=68, I=73, A=65",
            "Rectangle drawing requires x1,y1 and x2,y2 coordinates",
            "Paint color selection requires clicking on color palette",
            "Text positioning uses canvas coordinate system"
        ]

        # Filter facts based on task requirements
        task_facts = []
        if "ASCII" in perception.task_objective.primary_goal:
            task_facts.extend([fact for fact in relevant_facts if "ASCII" in fact])
        if "exponential" in perception.task_objective.primary_goal:
            task_facts.extend([fact for fact in relevant_facts if "exponential" in fact])
        if "rectangle" in " ".join(perception.visualization_requirements):
            task_facts.extend([fact for fact in relevant_facts if "rectangle" in fact])

        print(f"   Total facts available: {len(relevant_facts)}")
        print(f"   Task-relevant facts: {len(task_facts)}")
        for i, fact in enumerate(task_facts[:3], 1):
            print(f"     {i}. {fact}")
        if len(task_facts) > 3:
            print(f"     ... and {len(task_facts) - 3} more facts")
        print("-"*60)

        # Initialize procedural knowledge
        print("STEP 3: PROCEDURAL KNOWLEDGE ACTIVATION")
        base_procedures = [
            "Convert characters to ASCII values first",
            "Calculate exponentials of ASCII values second",
            "Sum all exponential results third",
            "Open Paint application",
            "Set canvas boundaries properly",
            "Select RED color from palette (1295, 130)",
            "Draw rectangle at specified position (793, 125)",
            "Select YELLOW color from palette (1383, 130)",
            "Place text box at specified position (507, 144)",
            "Type final answer with selected color"
        ]

        # Filter procedures based on sub-tasks
        procedural_knowledge = []
        for subtask in perception.task_objective.sub_tasks:
            for procedure in base_procedures:
                if any(keyword.lower() in procedure.lower() for keyword in subtask.lower().split()):
                    procedural_knowledge.append(procedure)
                    break

        # Add color-specific procedures based on visualization requirements
        if any("color" in req.lower() for req in perception.visualization_requirements):
            procedural_knowledge.extend([
                "Select RED color from palette",
                "Select YELLOW color from palette"
            ])

        # Remove duplicates while preserving order
        procedural_knowledge = list(dict.fromkeys(procedural_knowledge))

        print(f"   Total procedures available: {len(base_procedures)}")
        print(f"   Task-relevant procedures: {len(procedural_knowledge)}")
        for i, procedure in enumerate(procedural_knowledge[:5], 1):
            print(f"     {i}. {procedure}")
        if len(procedural_knowledge) > 5:
            print(f"     ... and {len(procedural_knowledge) - 5} more procedures")
        print("-"*60)

        # Create context history
        print("STEP 4: BUILDING CONTEXT HISTORY")
        context_entries = []
        context_entries.append(f"{datetime.now().strftime('%H:%M:%S')} - Task started: {perception.task_objective.primary_goal}")
        context_entries.append(f"Task complexity: {perception.task_objective.complexity.value}")
        context_entries.append(f"Key concepts identified: {', '.join(perception.mathematical_concepts)}")

        if action_history:
            for i, action in enumerate(action_history[-3:], 1):  # Last 3 actions
                action_text = f"Previous action {i}: {action.get('action', 'Unknown')} - {action.get('success', 'Unknown status')}"
                context_entries.append(action_text)

        print(f"   Context history entries: {len(context_entries)}")
        for i, entry in enumerate(context_entries, 1):
            print(f"     {i}. {entry}")
        print("-"*60)

        # Create memory summary
        print("STEP 5: CREATING MEMORY SUMMARY")
        memory_summary = f"Task: {perception.task_objective.primary_goal} | "
        memory_summary += f"Type: {perception.task_objective.task_type.value} | "
        memory_summary += f"Concepts: {', '.join(perception.mathematical_concepts)} | "
        memory_summary += f"Procedures: {len(procedural_knowledge)} steps identified"

        memory_state = MemoryState(
            working_memory=working_memory,
            long_term_memory=[],
            relevant_facts=task_facts,
            procedural_knowledge=procedural_knowledge,
            context_history=context_entries,
            memory_summary=memory_summary
        )

        print("MEMORY PROCESSING COMPLETED")
        print("="*60)
        print(f"MEMORY SUMMARY:")
        print(memory_summary)
        print(f"Memory Statistics:")
        print(f"   Working memory items: {len(working_memory)}")
        print(f"   Relevant facts: {len(task_facts)}")
        print(f"   Procedures: {len(procedural_knowledge)}")
        print(f"   Context entries: {len(context_entries)}")
        print("="*60)

        return memory_state

    def add_action_result_to_memory(self, action: str, result: Any, success: bool):
        """Add action result to memory for learning"""
        status = "Success" if success else "Failed"
        print(f"Action result stored: {action} -> {status}")

    def get_memory_for_decision(self) -> Dict[str, Any]:
        """Get relevant memory content for decision making"""
        return {
            "recent_context": "Current task involves mathematical calculations and visualization",
            "key_facts": ["ASCII values represent character codes", "Exponential functions grow rapidly"],
            "procedures": ["Convert characters to ASCII", "Calculate exponentials", "Sum results"],
            "user_preferences": {
                "style": self.user_preferences.visual_style,
                "interests": self.user_preferences.interest_areas
            }
        }