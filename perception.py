import re
import math
from typing import List, Dict, Any, Optional
from google import genai
from agentic_models import (
    PerceptualElement,
    PerceptionResult,
    TaskObjective,
    TaskType,
    TaskComplexity,
    UserPreferences
)

class PerceptionLayer:
    """Perception layer for understanding and parsing user prompts"""

    def __init__(self, llm_client: genai.Client, user_preferences: UserPreferences):
        self.llm_client = llm_client
        self.user_preferences = user_preferences

        # Patterns for mathematical and scientific concepts
        self.math_patterns = {
            'numbers': r'\b\d+(\.\d+)?\b',
            'operations': r'\b(add|subtract|multiply|divide|power|square|root|factorial|sum|exponential|log|sin|cos|tan)\b',
            'concepts': r'\b(ASCII|exponential|factorial|fibonacci|prime|coordinate|rectangle|circle|triangle)\b',
            'functions': r'\b(strings_to_chars_to_int|int_list_to_exponential_sum|fibonacci_numbers)\b'
        }

        self.visualization_patterns = {
            'paint_operations': r'\b(open_paint|draw_rectangle|add_text_in_paint|place_text_box|type_text)\b',
            'coordinates': r'\b\(\s*\d+\s*,\s*\d+\s*\)',
            'colors': r'\b(red|blue|green|yellow|black|white|gray|orange|purple)\b',
            'shapes': r'\b(rectangle|circle|triangle|line|dot|square)\b'
        }

    async def perceive_prompt(self, prompt: str) -> PerceptionResult:
        """Main perception method to analyze and understand the prompt"""
        print("="*60)
        print("PERCEPTION LAYER: DETAILED ANALYSIS")
        print("="*60)
        print(f"INPUT PROMPT:")
        print(f"'{prompt}'")
        print(f"Prompt length: {len(prompt)} characters")
        print(f"User preferences: {self.user_preferences.creative_task_type} | {self.user_preferences.visual_style}")
        print("-"*60)

        # Extract raw elements using pattern matching
        print("STEP 1: PATTERN MATCHING ANALYSIS")
        raw_elements = self._extract_pattern_elements(prompt)
        print(f"   Pattern-based elements found: {len(raw_elements)}")
        for i, elem in enumerate(raw_elements[:5]):  # Show first 5 elements
            print(f"   [{i+1}] {elem.element_type}: {elem.value} (confidence: {elem.confidence:.2f})")
        if len(raw_elements) > 5:
            print(f"   ... and {len(raw_elements) - 5} more elements")
        print("-"*60)

        # Use LLM for deeper understanding
        print("STEP 2: LLM DEEP ANALYSIS")
        print("   Sending prompt to Gemini for semantic analysis...")
        llm_analysis = await self._llm_perception_analysis(prompt)
        print(f"   LLM analysis keys: {list(llm_analysis.keys()) if llm_analysis else 'No analysis returned'}")
        if llm_analysis:
            for key, value in llm_analysis.items():
                if isinstance(value, list):
                    print(f"   {key}: {', '.join(str(v) for v in value[:3])}{'...' if len(value) > 3 else ''}")
                else:
                    print(f"   {key}: {value}")
        print("-"*60)

        # Combine pattern-based and LLM-based perception
        print("STEP 3: SYNTHESIZING PERCEPTIONS")
        perceptual_elements = self._synthesize_perceptions(raw_elements, llm_analysis)
        print(f"   Total perceptual elements after synthesis: {len(perceptual_elements)}")
        element_types = {}
        for elem in perceptual_elements:
            element_types[elem.element_type] = element_types.get(elem.element_type, 0) + 1
        print(f"   Element type distribution: {element_types}")
        print("-"*60)

        # Determine task objective
        print("STEP 4: TASK OBJECTIVE DETERMINATION")
        task_objective = self._determine_task_objective(prompt, perceptual_elements)
        print(f"   Task Type: {task_objective.task_type.value}")
        print(f"   Complexity: {task_objective.complexity.value}")
        print(f"   Primary Goal: {task_objective.primary_goal}")
        print(f"   Expected Output: {task_objective.expected_output}")
        print(f"   Sub-tasks ({len(task_objective.sub_tasks)}):")
        for i, subtask in enumerate(task_objective.sub_tasks, 1):
            print(f"     {i}. {subtask}")
        print("-"*60)

        # Extract key information
        print("STEP 5: KEY INFORMATION EXTRACTION")
        key_entities = self._extract_key_entities(prompt, perceptual_elements)
        mathematical_concepts = self._extract_mathematical_concepts(perceptual_elements)
        visualization_requirements = self._extract_visualization_requirements(prompt)

        print(f"   Key Entities ({len(key_entities)}): {key_entities}")
        print(f"   Mathematical Concepts ({len(mathematical_concepts)}): {mathematical_concepts}")
        print(f"   Visualization Requirements ({len(visualization_requirements)}):")
        for i, req in enumerate(visualization_requirements, 1):
            print(f"     {i}. {req}")
        print("-"*60)

        # Create perceptual summary
        print("STEP 6: CREATING PERCEPTUAL SUMMARY")
        perceptual_summary = self._create_perceptual_summary(
            prompt, task_objective, key_entities, mathematical_concepts
        )

        perception_result = PerceptionResult(
            original_prompt=prompt,
            perceived_elements=perceptual_elements,
            task_objective=task_objective,
            key_entities=key_entities,
            mathematical_concepts=mathematical_concepts,
            visualization_requirements=visualization_requirements,
            perceptual_summary=perceptual_summary
        )

        print("PERCEPTION ANALYSIS COMPLETED")
        print("="*60)
        print(f"PERCEPTUAL SUMMARY:")
        print(perceptual_summary)
        print("="*60)

        return perception_result

    def _extract_pattern_elements(self, prompt: str) -> List[PerceptualElement]:
        """Extract elements using regex patterns"""
        elements = []

        # Extract numbers
        for match in re.finditer(self.math_patterns['numbers'], prompt):
            value = float(match.group()) if '.' in match.group() else int(match.group())
            elements.append(PerceptualElement(
                element_type="number",
                value=value,
                confidence=0.95,
                context=match.group(),
                importance_score=0.8
            ))

        # Extract operations
        for match in re.finditer(self.math_patterns['operations'], prompt.lower()):
            elements.append(PerceptualElement(
                element_type="operation",
                value=match.group(),
                confidence=0.9,
                context=match.group(),
                importance_score=0.7
            ))

        # Extract coordinates
        for match in re.finditer(self.visualization_patterns['coordinates'], prompt):
            coords = match.group().strip('()')
            x, y = map(int, coords.split(','))
            elements.append(PerceptualElement(
                element_type="coordinates",
                value={"x": x, "y": y},
                confidence=0.95,
                context=match.group(),
                importance_score=0.9
            ))

        # Extract mathematical concepts
        for match in re.finditer(self.math_patterns['concepts'], prompt.lower()):
            elements.append(PerceptualElement(
                element_type="concept",
                value=match.group(),
                confidence=0.85,
                context=match.group(),
                importance_score=0.8
            ))

        return elements

    async def _llm_perception_analysis(self, prompt: str) -> Dict[str, Any]:
        """Use LLM for deeper perception analysis"""
        system_prompt = f"""You are a mathematical and scientific perception expert. Analyze the given prompt and identify:

1. Mathematical operations required
2. Scientific concepts involved
3. Visualization needs
4. Task complexity and structure
5. Key numerical values and their relationships

User Preferences:
- Creative task type: {self.user_preferences.creative_task_type}
- Visual style: {self.user_preferences.visual_style}
- Interest areas: {', '.join(self.user_preferences.interest_areas)}

Respond in JSON format with:
{{
    "task_type": "mathematical|scientific|educational|data_visualization",
    "primary_goal": "brief description of main goal",
    "sub_tasks": ["task1", "task2", ...],
    "complexity": "simple|moderate|complex",
    "key_operations": ["operation1", "operation2", ...],
    "visualization_needs": ["need1", "need2", ...],
    "numerical_relationships": "description of relationships between numbers"
}}"""

        try:
            response = self.llm_client.models.generate_content(
                model="gemini-2.0-flash",
                contents=f"{system_prompt}\n\nPrompt: {prompt}"
            )

            # Parse JSON response
            import json
            response_text = response.text if response.text is not None else ""
            if response_text:
                analysis = json.loads(response_text.strip())
                return analysis
            else:
                return {}

        except Exception as e:
            print(f"LLM perception analysis failed: {e}")
            return {}

    def _synthesize_perceptions(self, pattern_elements: List[PerceptualElement], llm_analysis: Dict[str, Any]) -> List[PerceptualElement]:
        """Combine pattern-based and LLM-based perceptions"""
        elements = pattern_elements.copy()

        # Add LLM-identified operations
        if 'key_operations' in llm_analysis:
            for op in llm_analysis['key_operations']:
                if not any(e.element_type == "operation" and e.value == op for e in elements):
                    elements.append(PerceptualElement(
                        element_type="operation",
                        value=op,
                        confidence=0.8,
                        context=f"LLM identified: {op}",
                        importance_score=0.7
                    ))

        # Add visualization needs
        if 'visualization_needs' in llm_analysis:
            for need in llm_analysis['visualization_needs']:
                elements.append(PerceptualElement(
                    element_type="visualization_need",
                    value=need,
                    confidence=0.75,
                    context=f"LLM identified: {need}",
                    importance_score=0.6
                ))

        return elements

    def _determine_task_objective(self, prompt: str, elements: List[PerceptualElement]) -> TaskObjective:
        """Determine the structured task objective"""

        # Determine task type
        task_type = TaskType.MATHEMATICAL  # default based on user preference

        if any("scientific" in elem.context.lower() for elem in elements):
            task_type = TaskType.SCIENTIFIC
        elif any("educational" in elem.context.lower() for elem in elements):
            task_type = TaskType.EDUCATIONAL
        elif any("data" in elem.context.lower() for elem in elements):
            task_type = TaskType.DATA_VISUALIZATION

        # Extract primary goal
        if "ASCII" in prompt and "exponential" in prompt:
            primary_goal = "Calculate ASCII values of characters in INDIA and compute sum of exponentials"
        elif "rectangle" in prompt:
            primary_goal = "Create visual representation in Paint with rectangle and text"
        else:
            primary_goal = "Process mathematical operations and create visualization"

        # Determine sub-tasks
        sub_tasks = []
        if "ASCII" in prompt:
            sub_tasks.append("Convert characters to ASCII values")
        if "exponential" in prompt:
            sub_tasks.append("Calculate exponentials of values")
        if "sum" in prompt:
            sub_tasks.append("Calculate sum of results")
        if "Paint" in prompt or "rectangle" in prompt:
            sub_tasks.append("Open Paint application")
            sub_tasks.append("Draw rectangle at specified coordinates")
            sub_tasks.append("Add text with final answer")

        # Determine complexity
        complexity = TaskComplexity.MODERATE
        if len(sub_tasks) > 4:
            complexity = TaskComplexity.COMPLEX
        elif len(sub_tasks) <= 2:
            complexity = TaskComplexity.SIMPLE

        return TaskObjective(
            primary_goal=primary_goal,
            sub_tasks=sub_tasks,
            expected_output="Mathematical result with visual representation in Paint",
            complexity=complexity,
            task_type=task_type
        )

    def _extract_key_entities(self, prompt: str, elements: List[PerceptualElement]) -> List[str]:
        """Extract key entities from perception"""
        entities = []

        # Add string entities
        string_match = re.search(r'\b[A-Z]{2,}\b', prompt)
        if string_match:
            entities.append(string_match.group())

        # Add numerical values
        for elem in elements:
            if elem.element_type == "number" and elem.importance_score > 0.7:
                entities.append(str(elem.value))

        # Add operations
        for elem in elements:
            if elem.element_type == "operation":
                entities.append(elem.value)

        return entities

    def _extract_mathematical_concepts(self, elements: List[PerceptualElement]) -> List[str]:
        """Extract mathematical concepts from perception"""
        concepts = []

        for elem in elements:
            if elem.element_type in ["operation", "concept"]:
                concepts.append(elem.value)

        return list(set(concepts))  # Remove duplicates

    def _extract_visualization_requirements(self, prompt: str) -> List[str]:
        """Extract visualization requirements from prompt"""
        requirements = []

        if "Paint" in prompt:
            requirements.append("Open Paint application")

        if "rectangle" in prompt:
            requirements.append("Draw rectangle")

        if "text" in prompt:
            requirements.append("Add text")

        coord_matches = re.findall(r'\(\s*\d+\s*,\s*\d+\s*\)', prompt)
        if coord_matches:
            requirements.append(f"Use coordinates: {', '.join(coord_matches)}")

        return requirements

    def _create_perceptual_summary(self, prompt: str, objective: TaskObjective,
                                 entities: List[str], concepts: List[str]) -> str:
        """Create a summary of perception results"""
        summary = f"Task: {objective.primary_goal}\n"
        summary += f"Type: {objective.task_type.value} ({objective.complexity.value})\n"

        if entities:
            summary += f"Key entities: {', '.join(entities)}\n"

        if concepts:
            summary += f"Mathematical concepts: {', '.join(concepts)}\n"

        if objective.sub_tasks:
            summary += f"Sub-tasks: {' -> '.join(objective.sub_tasks)}\n"

        return summary.strip()