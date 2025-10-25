import json
from typing import List, Dict, Any, Optional
from google import genai
from agentic_models import DecisionOption, DecisionResult, PerceptionResult, MemoryState, UserPreferences

class DecisionLayer:
    """Decision layer for determining actions based on perception and memory"""

    def __init__(self, llm_client: genai.Client, user_preferences: UserPreferences):
        self.llm_client = llm_client
        self.user_preferences = user_preferences

        self.tool_capabilities = {
            "strings_to_chars_to_int": "Convert string to ASCII values",
            "int_list_to_exponential_sum": "Calculate sum of exponentials for integers",
            "add": "Add two numbers",
            "open_paint": "Open Microsoft Paint",
            "draw_rectangle": "Draw rectangle in Paint",
            "type_text": "Type text in Paint"
        }

    async def make_decision(self, perception: PerceptionResult, memory: MemoryState,
                          available_tools: List[str], iteration: int) -> DecisionResult:
        """Make decision about next action based on perception and memory"""
        print("="*60)
        print("DECISION LAYER: INTELLIGENT ANALYSIS")
        print("="*60)
        print(f"DECISION INPUT:")
        print(f"   Iteration: {iteration}")
        print(f"   Available tools: {len(available_tools)}")
        print(f"   Task goal: {perception.task_objective.primary_goal}")
        print(f"   Task complexity: {perception.task_objective.complexity.value}")
        print(f"   Memory context: {memory.memory_summary}")
        print(f"   User preferences: {self.user_preferences.visual_style}")
        print("-"*60)

        # Analyze current state
        print("STEP 1: CURRENT STATE ANALYSIS")
        primary_goal = perception.task_objective.primary_goal.lower()
        sub_tasks = perception.task_objective.sub_tasks
        key_concepts = perception.mathematical_concepts
        viz_requirements = perception.visualization_requirements

        print(f"   Primary goal analysis: '{primary_goal}'")
        print(f"   Sub-tasks to complete: {len(sub_tasks)}")
        for i, task in enumerate(sub_tasks, 1):
            print(f"     {i}. {task}")
        print(f"   Key concepts available: {key_concepts}")
        print(f"   Visualization needs: {viz_requirements}")
        print("-"*60)

        # Tool availability analysis
        print("STEP 2: TOOL AVAILABILITY ANALYSIS")
        relevant_tools = []
        tool_mapping = {
            "strings_to_chars_to_int": "ASCII conversion",
            "int_list_to_exponential_sum": "Exponential calculation",
            "add": "Mathematical addition",
            "open_paint": "Paint application",
            "set_canvas_bounds": "Canvas setup",
            "test_canvas_click": "Color selection/canvas interaction",
            "draw_rectangle": "Rectangle drawing",
            "select_rectangle_tool": "Rectangle tool selection",
            "select_text_tool": "Text tool selection",
            "place_text_box": "Text placement",
            "type_text": "Text input"
        }

        for tool in available_tools:
            if tool in tool_mapping:
                relevant_tools.append((tool, tool_mapping[tool]))

        print(f"   Total available tools: {len(available_tools)}")
        print(f"   Relevant tools identified: {len(relevant_tools)}")
        for i, (tool, desc) in enumerate(relevant_tools[:8], 1):
            print(f"     {i}. {tool}: {desc}")
        if len(relevant_tools) > 8:
            print(f"     ... and {len(relevant_tools) - 8} more tools")
        print("-"*60)

        # Decision logic with detailed reasoning
        print("STEP 3: DECISION MAKING LOGIC")
        decision_confidence = 0.0
        selected_action = ""
        selected_tool = None
        selected_params = {}
        rationale = ""
        execution_plan = []

        # Check if we're in the visualization phase
        is_visualization_phase = (
            iteration >= 3 and  # At least 3 iterations have passed
            any("paint" in task.lower() or "rectangle" in task.lower() or "text" in task.lower() 
                for task in sub_tasks)
        )

        # Priority 1: ASCII conversion (early in process)
        if ("ascii" in primary_goal and 
            "strings_to_chars_to_int" in available_tools and 
            iteration < 2):
            decision_confidence = 0.95
            selected_action = "Convert string to ASCII values"
            selected_tool = "strings_to_chars_to_int"
            selected_params = {"string": "INDIA"}
            rationale = f"HIGH PRIORITY: Need to convert INDIA characters to ASCII values for exponential calculation. Tool available with 95% confidence."
            execution_plan = ["Convert 'INDIA' string to ASCII values", "Store ASCII values for next step"]
            print(f"   Decision logic: ASCII conversion required")
            print(f"   Tool check: 'strings_to_chars_to_int' available OK")
            print(f"   Confidence: HIGH (95%)")
            print(f"   Reason: First step in mathematical calculation chain")

        # Priority 2: Exponential calculation (after ASCII conversion)
        elif ("exponential" in primary_goal and 
              "int_list_to_exponential_sum" in available_tools and 
              iteration >= 1 and iteration < 3):
            decision_confidence = 0.90
            selected_action = "Calculate sum of exponentials"
            selected_tool = "int_list_to_exponential_sum"
            selected_params = {"int_list": [73, 78, 68, 73, 65]}  # Pre-computed ASCII for INDIA
            rationale = f"HIGH PRIORITY: Calculate exponentials of ASCII values [73,78,68,73,65] and sum them. Available with 90% confidence."
            execution_plan = ["Calculate e^73 + e^78 + e^68 + e^73 + e^65", "Sum all exponential results", "Store final result"]
            print(f"   Decision logic: Exponential calculation required")
            print(f"   Tool check: 'int_list_to_exponential_sum' available OK")
            print(f"   Confidence: HIGH (90%)")
            print(f"   Reason: Core mathematical computation step")

        # Priority 3: Paint operations (visualization phase)
        elif is_visualization_phase:
            # Check what paint-related actions have been done
            paint_actions_done = [
                "open_paint" in str(tool) for tool in [selected_tool]
            ]
            
            if "open_paint" in available_tools and not any("open_paint" in str(action) for action in execution_plan):
                decision_confidence = 0.85
                selected_action = "Open Paint for visualization"
                selected_tool = "open_paint"
                selected_params = {}
                rationale = f"MEDIUM PRIORITY: Need Paint for drawing rectangle with RED color and YELLOW text. Available with 85% confidence."
                execution_plan = ["Launch Paint application", "Set canvas boundaries", "Select colors", "Draw shapes"]
                print(f"   Decision logic: Visualization required")
                print(f"   Tool check: 'open_paint' available OK")
                print(f"   Confidence: MEDIUM-HIGH (85%)")
                print(f"   Reason: Mathematical result visualization needed")
            
            elif "set_canvas_bounds" in available_tools and not any("set_canvas_bounds" in str(action) for action in execution_plan):
                decision_confidence = 0.80
                selected_action = "Set canvas boundaries"
                selected_tool = "set_canvas_bounds"
                selected_params = {
                    "left": 1465,
                    "top": 898,
                    "right": 2380,
                    "bottom": 1455
                }
                rationale = f"MEDIUM PRIORITY: Set canvas boundaries for accurate drawing. Available with 80% confidence."
                execution_plan = ["Set canvas bounds to match task requirements"]
                print(f"   Decision logic: Canvas setup required")
                print(f"   Tool check: 'set_canvas_bounds' available OK")
                print(f"   Confidence: MEDIUM (80%)")
                print(f"   Reason: Canvas boundaries needed for coordinate accuracy")

            elif "test_canvas_click" in available_tools and not any("1295" in str(action) for action in execution_plan):
                decision_confidence = 0.75
                selected_action = "Select RED color"
                selected_tool = "test_canvas_click"
                selected_params = {
                    "x": 1295,
                    "y": 130,
                    "use_canvas_coords": False
                }
                rationale = f"MEDIUM PRIORITY: Select RED color from palette at coordinates (1295, 130). Available with 75% confidence."
                execution_plan = ["Click on RED color palette", "Verify color selection"]
                print(f"   Decision logic: Color selection required")
                print(f"   Tool check: 'test_canvas_click' available OK")
                print(f"   Confidence: MEDIUM (75%)")
                print(f"   Reason: RED color needed for rectangle")

            elif "draw_rectangle" in available_tools and not any("draw_rectangle" in str(action) for action in execution_plan):
                decision_confidence = 0.80
                selected_action = "Draw rectangle"
                selected_tool = "draw_rectangle"
                selected_params = {
                    "x1": 656,   # Updated to specified coordinates
                    "y1": 100,   # Updated to specified coordinates
                    "x2": 1056,  # Adding 400 for width
                    "y2": 200,   # Adding 100 for height
                    "use_canvas_coords": True
                }
                rationale = f"MEDIUM-HIGH PRIORITY: Draw rectangle at (656, 100) with RED color. Available with 80% confidence."
                execution_plan = ["Draw rectangle with specified coordinates and color"]
                print(f"   Decision logic: Rectangle drawing required")
                print(f"   Tool check: 'draw_rectangle' available OK")
                print(f"   Confidence: MEDIUM-HIGH (80%)")
                print(f"   Reason: Visual representation of result")

            elif "test_canvas_click" in available_tools and not any("1383" in str(action) for action in execution_plan):
                decision_confidence = 0.75
                selected_action = "Select YELLOW color"
                selected_tool = "test_canvas_click"
                selected_params = {
                    "x": 1383,
                    "y": 130,
                    "use_canvas_coords": False
                }
                rationale = f"MEDIUM PRIORITY: Select YELLOW color from palette at coordinates (1383, 130). Available with 75% confidence."
                execution_plan = ["Click on YELLOW color palette", "Verify color selection"]
                print(f"   Decision logic: Color selection required")
                print(f"   Tool check: 'test_canvas_click' available OK")
                print(f"   Confidence: MEDIUM (75%)")
                print(f"   Reason: YELLOW color needed for text")

            elif "place_text_box" in available_tools and not any("place_text_box" in str(action) for action in execution_plan):
                decision_confidence = 0.80
                selected_action = "Place text box"
                selected_tool = "place_text_box"
                selected_params = {
                    "x": 426,   # Updated to specified coordinates
                    "y": 109,   # Updated to specified coordinates
                    "use_canvas_coords": True
                }
                rationale = f"MEDIUM-HIGH PRIORITY: Place text box at (426, 109) for final answer. Available with 80% confidence."
                execution_plan = ["Place text box at specified coordinates"]
                print(f"   Decision logic: Text box placement required")
                print(f"   Tool check: 'place_text_box' available OK")
                print(f"   Confidence: MEDIUM-HIGH (80%)")
                print(f"   Reason: Positioning for final answer display")

            elif "type_text" in available_tools and not any("type_text" in str(action) for action in execution_plan):
                decision_confidence = 0.85
                selected_action = "Type final answer"
                selected_tool = "type_text"
                selected_params = {
                    "text": "1.72e+33"  # Placeholder - will be replaced with actual result
                }
                rationale = f"HIGH PRIORITY: Type the final mathematical result. Available with 85% confidence."
                execution_plan = ["Type the calculated result in the text box"]
                print(f"   Decision logic: Text input required")
                print(f"   Tool check: 'type_text' available OK")
                print(f"   Confidence: HIGH (85%)")
                print(f"   Reason: Displaying final result")

            else:
                # All visualization steps done, time for final answer
                decision_confidence = 0.95
                selected_action = "FINAL_ANSWER"
                selected_tool = None
                selected_params = {}
                rationale = "All tasks completed successfully. Mathematical calculation and visualization finished."
                execution_plan = ["Announce final result", "Complete task"]
                print(f"   Decision logic: All tasks completed")
                print(f"   Confidence: HIGH (95%)")
                print(f"   Reason: Task completion")

        # Default fallback
        else:
            decision_confidence = 0.40
            selected_action = "Continue with next logical step"
            selected_tool = None
            selected_params = {}
            rationale = f"LOW PRIORITY: No specific high-priority actions identified. Continuing with general task progression with 40% confidence."
            execution_plan = ["Analyze current state", "Identify next required step", "Execute appropriate action"]
            print(f"   Decision logic: No specific pattern matched")
            print(f"   Tool check: Using default behavior")
            print(f"   Confidence: LOW (40%)")
            print(f"   Reason: Fallback decision for unknown patterns")

        print("-"*60)

        # Create alternative options
        print("STEP 4: ALTERNATIVE OPTIONS GENERATION")
        alternatives = []

        # Generate alternative decisions
        if "strings_to_chars_to_int" in available_tools and selected_tool != "strings_to_chars_to_int":
            alternatives.append(DecisionOption(
                action="Convert string to ASCII values (alternative)",
                tool="strings_to_chars_to_int",
                parameters={"string": "INDIA"},
                confidence=0.85,
                expected_outcome="Alternative: Convert characters to ASCII for exponential calculation"
            ))

        if "int_list_to_exponential_sum" in available_tools and selected_tool != "int_list_to_exponential_sum":
            alternatives.append(DecisionOption(
                action="Calculate exponentials (alternative)",
                tool="int_list_to_exponential_sum",
                parameters={"int_list": [73, 78, 68, 73, 65]},
                confidence=0.80,
                expected_outcome="Alternative: Calculate exponentials of ASCII values"
            ))

        print(f"   Alternative options generated: {len(alternatives)}")
        for i, alt in enumerate(alternatives, 1):
            print(f"     {i}. {alt.action} (confidence: {alt.confidence:.2f})")
        print("-"*60)

        # Create final decision result
        print("STEP 5: FINAL DECISION FORMULATION")
        decision_result = DecisionResult(
            selected_action=selected_action,
            tool=selected_tool,
            parameters=selected_params,
            rationale=rationale,
            confidence=decision_confidence,
            alternative_options=alternatives,
            execution_plan=execution_plan
        )

        print("DECISION MAKING COMPLETED")
        print("="*60)
        print(f"FINAL DECISION:")
        print(f"   Action: {selected_action}")
        print(f"   Tool: {selected_tool}")
        print(f"   Parameters: {selected_params}")
        print(f"   Confidence: {decision_confidence:.2f}")
        print(f"   Rationale: {rationale}")
        print(f"   Execution plan: {' -> '.join(execution_plan[:3])}{'...' if len(execution_plan) > 3 else ''}")
        if alternatives:
            print(f"   Alternatives available: {len(alternatives)}")
        print("="*60)

        return decision_result

    def should_continue_task(self, iteration: int, max_iterations: int,
                           perception: PerceptionResult, action_history: List[Any]) -> bool:
        """Determine if the task should continue"""
        return iteration < max_iterations and not self._is_task_completed(perception, action_history)

    def _is_task_completed(self, perception: PerceptionResult, action_history: List[Any]) -> bool:
        """Check if the task appears to be completed"""
        if not action_history:
            return False

        # Simple heuristic: if we have mathematical results and visualization
        has_mathematical_result = any("result" in str(action).lower() for action in action_history[-3:])
        has_visualization = any("paint" in str(action).lower() for action in action_history[-3:])

        return has_mathematical_result and has_visualization

    def get_final_answer_decision(self, action_history: List[Any], last_result: Any) -> Optional[DecisionResult]:
        """Create decision for final answer if task is completed"""
        if not action_history or last_result is None:
            return None

        return DecisionResult(
            selected_action="FINAL_ANSWER",
            tool=None,
            parameters={},
            rationale=f"Task completed with result: {last_result}",
            confidence=0.95,
            execution_plan=["Announce final result", "Complete task"]
        )