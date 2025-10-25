import asyncio
import os
from typing import Any, Dict
from dotenv import load_dotenv
from google import genai
from mcp import ClientSession, StdioServerParameters, types
from mcp.client.stdio import stdio_client

from agentic_models import (
    UserPreferences,
    AgentState,
    ActionResult,
    DecisionResult,
    MemoryState
)
from perception import PerceptionLayer
from memory import MemoryLayer
from decision import DecisionLayer
from action import ActionLayer

class AgenticSystem:
    """Main agentic system that orchestrates all layers"""

    def __init__(self):
        self.max_iterations = 15
        self.llm_client = None
        self.user_preferences = None
        self.agent_state = None

        # Initialize layers
        self.perception_layer = None
        self.memory_layer = None
        self.decision_layer = None
        self.action_layer = None

    async def initialize(self):
        """Initialize the agentic system"""
        print("Initializing Agentic System...")

        # Load environment and initialize LLM client
        load_dotenv()
        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key or api_key == "your_gemini_api_key_here":
            raise ValueError("GEMINI_API_KEY not found in environment variables!")

        self.llm_client = genai.Client(api_key=api_key)
        print("LLM client initialized")

        # Initialize user preferences (based on user input)
        self.user_preferences = UserPreferences(
            creative_task_type="Mathematical visualizations",
            visual_style="Minimalist and clean",
            interest_areas=["Science and technology"]
        )
        print(f"User preferences loaded: {self.user_preferences.creative_task_type}")

        # Initialize agent state
        self.agent_state = AgentState(
            user_preferences=self.user_preferences,
            current_memory=MemoryState(memory_summary="Initialized"),
            conversation_context=[],
            iteration_count=0,
            task_completed=False
        )

        # Initialize layers
        self.perception_layer = PerceptionLayer(self.llm_client, self.user_preferences)
        self.memory_layer = MemoryLayer(self.llm_client, self.user_preferences)
        self.decision_layer = DecisionLayer(self.llm_client, self.user_preferences)

        print("All layers initialized")

    async def run_task(self, prompt: str, session: ClientSession):
        """Run the complete agentic task"""
        print(f"\nStarting Task: {prompt}")
        print("=" * 80)

        # Initialize action layer with session
        self.action_layer = ActionLayer(session, self.llm_client)

        # Get available tools
        tools_result = await session.list_tools()
        available_tools = [tool.name for tool in tools_result.tools]
        print(f"Available tools: {len(available_tools)} tools")

        try:
            # Main agentic loop
            while not self.agent_state.task_completed and self.agent_state.iteration_count < self.max_iterations:
                print(f"\n--- ITERATION {self.agent_state.iteration_count + 1} ---")

                # PERCEPTION LAYER
                print("\nPERCEPTION PHASE")
                current_perception = await self.perception_layer.perceive_prompt(prompt)
                self.agent_state.current_perception = current_perception

                # MEMORY LAYER
                print("\nMEMORY PHASE")
                current_memory = await self.memory_layer.update_memory(
                    current_perception,
                    [action.model_dump() for action in self.agent_state.action_history]
                )
                self.agent_state.current_memory = current_memory

                # DECISION LAYER
                print("\n🤔 DECISION PHASE")
                decision = await self.decision_layer.make_de                print("\n DECISION PHASE")
                decision = await self.decision_layer.make_decision(
                    current_perception,
                    current_memory,
                    available_tools,
                    self.agent_state.iteration_count
                )

                # Check if we should announce final answer
                if decision.selected_action == "FINAL_ANSWER":
                    print("\n FINAL ANSWER DETECTED")
                    await self._handle_final_answer(decision, session)
                    break

                # ACTION LAYER
                print("\n ACTION PHASE")
                action_result = await self.action_layer.execute_action(decision, current_memory)
                self.agent_state.action_history.append(action_result)

                # Store action result in memory
                self.memory_layer.add_action_result_to_memory(
                    action_result.action,
                    action_result.result,
                    action_result.success
                )

                # Check if visualization should be triggered
                if self.action_layer.should_trigger_visualization_phase(
                    action_result,
                    current_perception.task_objective.primary_goal
                ):
                    print("\n TRIGGERING VISUALIZATION PHASE")
                    await self._trigger_visualization_phase(action_result.result)

                # Update iteration count
                self.agent_state.iteration_count += 1

                # Check task completion
                if self._should_complete_task(current_perception, action_result):
                    print("\n TASK COMPLETION DETECTED")
                    break

            print(f"\n{'='*80}")
            if self.agent_state.task_completed:
                print(" TASK COMPLETED SUCCESSFULLY!")
            else:
                print(" TASK ENDED (MAX ITERATIONS REACHED)")
  async def _handle_final_answer(self, decision: DecisionResult, session: ClientSession):
        """Handle final answer and visualization"""
        print(f" Final Answer: {decision.rationale}")

        # Extract numerical result for visualization
        final_result = self._extract_final_result(decision.rationale)

        # Trigger visualization if we have a numerical result
        if final_result is not None:
            await self._trigger_visualization_phase(final_result)

        self.agent_state.task_completed = True
        self.agent_state.final_result = final_result

    async def _trigger_visualization_phase(self, result: Any):
        """Trigger the complete visualization sequence"""
        print(" Starting complete visualization sequence...")

        try:
            visualization_results = await self.action_layer.execute_visualization_sequence(result)
            self.agent_state.action_history.extend(visualization_results)
            print(" Visualization completed successfully")

        except Exception as e:
            print(f" Visualization failed: {e}")

    def _extract_final_result(self, rationale: str) -> Any:
        """Extract numerical result from rationale"""
        import re

        # Look for numbers in the rationale
        numbers = re.findall(r'[-+]?\d*\.?\d+|\d+', rationale)
        if numbers:
            try:
                # Try to convert to float first, then int if it's whole
                value = float(numbers[-1])
                if value.is_integer():
                    return int(value)
                return value
            except:
                pass

        return None

    def _should_complete_task(self, perception, last_action) -> bool:
        """Determine if task should be considered completed"""
        # Check if we have a successful mathematical result
        if last_action.success:
            result_str = str(last_action.result).lower()

            # Check for mathematical results
            has_result = (
                "ascii" in result_str or
                "exponential" in result_str or
                "sum" in result_str or
                any(char.isdigit() for char in result_str)
            )

            # Check if visualization is in requirements
            needs_visualization = any(
                "paint" in req.lower() or "draw" in req.lower()
                for req in perception.visualization_requirements
            )

            # If we have a result but don't need visualization, we're done
            if has_result and not needs_visualization:
                return True

            # If we have a result and the last action was visualization, we're done
            if has_result and needs_visualization and "paint" in result_str:
                return True

        return False

    def get_system_status(self) -> Dict[str, Any]:
        """Get current system status"""
        return {
            "iteration": self.agent_state.iteration_count,
            "task_completed": self.agent_state.task_completed,
            "actions_taken": len(self.agent_state.action_history),
            "current_task": (
                self.agent_state.current_perception.task_objective.primary_goal
                if self.agent_state.current_perception
                else "None"
            ),
            "success_rate": (
                sum(1 for action in self.agent_state.action_history if action.success) /
                len(self.agent_state.action_history)
                if self.agent_state.action_history
                else 0
            )
        }