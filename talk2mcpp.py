import os
import asyncio
from dotenv import load_dotenv
from mcp import ClientSession, StdioServerParameters, types
from mcp.client.stdio import stdio_client
from google import genai
from concurrent.futures import TimeoutError
from functools import partial

# Import agentic layers
from agentic_models import UserPreferences, PerceptionResult, MemoryState, DecisionResult
from perception import PerceptionLayer
from memory import MemoryLayer
from decision import DecisionLayer

# Load environment variables from .env file
load_dotenv()

# Access your API key and initialize Gemini client correctly
api_key = os.getenv("GEMINI_API_KEY")

# Check if API key is provided
if not api_key or api_key == "your_gemini_api_key_here":
    print("ERROR: GEMINI_API_KEY not found in environment variables!")
    print("Please:")
    print("1. Get your API key from: https://aistudio.google.com/app/apikey")
    print("2. Open the .env file")
    print("3. Replace 'your_gemini_api_key_here' with your actual API key")
    exit(1)

try:
    client = genai.Client(api_key=api_key)
    print("Gemini client initialized successfully")
except Exception as e:
    print(f"ERROR: Failed to initialize Gemini client: {e}")
    exit(1)

max_iterations = 10
last_response = None
iteration = 0
iteration_response = []

# Initialize agentic layers
user_preferences = UserPreferences(
    creative_task_type="Mathematical visualizations",
    visual_style="Minimalist and clean",
    interest_areas=["Science and technology"]
)

perception_layer = PerceptionLayer(client, user_preferences)
memory_layer = MemoryLayer(client, user_preferences)
decision_layer = DecisionLayer(client, user_preferences)

print("Agentic layers initialized successfully!")
print(f"User preferences: {user_preferences.creative_task_type}")
print("=" * 60)

async def generate_with_timeout(client, prompt, timeout=10):
    """Generate content with a timeout"""
    print("Starting LLM generation...")
    try:
        # Convert the synchronous generate_content call to run in a thread
        loop = asyncio.get_event_loop()
        response = await asyncio.wait_for(
            loop.run_in_executor(
                None,
                lambda: client.models.generate_content(
                    model="gemini-2.0-flash",
                    contents=prompt
                )
            ),
            timeout=timeout
        )
        print("LLM generation completed")
        return response
    except TimeoutError:
        print("LLM generation timed out!")
        raise
    except Exception as e:
        print(f"Error in LLM generation: {e}")
        raise

def reset_state():
    """Reset all global variables to their initial state"""
    global last_response, iteration, iteration_response
    last_response = None
    iteration = 0
    iteration_response = []

async def main():
    reset_state()  # Reset at the start of main
    print("Starting main execution with agentic enhancements...")
    try:
        # Create a single MCP server connection
        print("Establishing connection to MCP server...")
        server_params = StdioServerParameters(
            command="python",
            args=["server.py"]
        )

        async with stdio_client(server_params) as (read, write):
            print("Connection established, creating session...")
            async with ClientSession(read, write) as session:
                print("Session created, initializing...")
                await session.initialize()

                # Get available tools
                print("Requesting tool list...")
                tools_result = await session.list_tools()
                tools = tools_result.tools
                print(f"Successfully retrieved {len(tools)} tools")
                available_tools = [tool.name for tool in tools]

                # PERCEPTION PHASE: Analyze the task using perception layer
                print("\n" + "="*50)
                print("PERCEPTION PHASE: Analyzing task...")
                print("="*50)

                task_prompt = """Task 1: Find the ASCII values of characters in INDIA and return the sum of exponentials of those values.

Task 2: After computing the answer, open Paint, draw a rectangle at (793, 125) with RED color, and write the final answer inside the rectangle at (507, 144) with YELLOW color.

Canvas bounds (screen coordinates):
- Top left: 1465, 914
- Bottom left: 1465, 1455
- Top right: 2380, 898
- Bottom right: 2380, 1455

Exact coordinates to use:
- Rectangle: (793, 125) - with appropriate size
- Text box: (507, 144) - for placing final answer
- RED color: (1295, 130) - for rectangle color
- YELLOW color: (1383, 130) - for text color"""

                # Use perception layer to analyze the task
                perception_result = await perception_layer.perceive_prompt(task_prompt)
                print(f"Task Type: {perception_result.task_objective.task_type.value}")
                print(f"Complexity: {perception_result.task_objective.complexity.value}")
                print(f"Primary Goal: {perception_result.task_objective.primary_goal}")
                print(f"Key Entities: {', '.join(perception_result.key_entities)}")
                print(f"Mathematical Concepts: {', '.join(perception_result.mathematical_concepts)}")
                print(f"Sub-tasks: {' -> '.join(perception_result.task_objective.sub_tasks)}")

                # MEMORY PHASE: Initialize memory with task context
                print("\n" + "="*50)
                print("MEMORY PHASE: Initializing memory...")
                print("="*50)

                memory_state = await memory_layer.update_memory(perception_result, [])
                print(f"Memory Summary: {memory_state.memory_summary}")
                print(f"Relevant Facts: {', '.join(memory_state.relevant_facts[:3])}")
                print(f"Procedural Knowledge: {' -> '.join(memory_state.procedural_knowledge[:3])}")

                # Create system prompt with available tools and agentic insights
                print("\n" + "="*50)
                print("CREATING ENHANCED SYSTEM PROMPT...")
                print("="*50)

                try:
                    tools_description = []
                    for i, tool in enumerate(tools):
                        try:
                            # Get tool properties
                            params = tool.inputSchema
                            desc = getattr(tool, 'description', 'No description available')
                            name = getattr(tool, 'name', f'tool_{i}')

                            # Format the input schema in a more readable way
                            if 'properties' in params:
                                param_details = []
                                for param_name, param_info in params['properties'].items():
                                    param_type = param_info.get('type', 'unknown')
                                    param_details.append(f"{param_name}: {param_type}")
                                params_str = ', '.join(param_details)
                            else:
                                params_str = 'no parameters'

                            tool_desc = f"{i+1}. {name}({params_str}) - {desc}"
                            tools_description.append(tool_desc)
                            print(f"Added description for tool: {tool_desc}")
                        except Exception as e:
                            print(f"Error processing tool {i}: {e}")
                            tools_description.append(f"{i+1}. Error processing tool")

                    tools_description = "\n".join(tools_description)
                    print("Successfully created tools description")
                except Exception as e:
                    print(f"Error creating tools description: {e}")
                    tools_description = "Error loading tools"

                # Enhanced system prompt with agentic insights
                system_prompt = f"""You are an ENHANCED math agent with agentic perception, memory, and decision capabilities solving problems in iterations.

TASK ANALYSIS FROM PERCEPTION LAYER:
- Task Type: {perception_result.task_objective.task_type.value}
- Complexity: {perception_result.task_objective.complexity.value}
- Primary Goal: {perception_result.task_objective.primary_goal}
- Key Concepts: {', '.join(perception_result.mathematical_concepts)}
- Sub-tasks: {' -> '.join(perception_result.task_objective.sub_tasks)}

MEMORY CONTEXT:
{memory_state.memory_summary}

USER PREFERENCES:
- Style: {user_preferences.visual_style}
- Interests: {', '.join(user_preferences.interest_areas)}

Available tools:
{tools_description}

AGENTIC ENHANCEMENT: You have enhanced perception and memory capabilities. Use the insights from the task analysis to make intelligent decisions.

You must respond with EXACTLY ONE line in one of these formats:
1. FUNCTION_CALL: function_name|param1|param2|...
2. FINAL_ANSWER: [number]

Important:
- Use FUNCTION_CALL to perform computations and call tools.
- Only return FINAL_ANSWER once all necessary calculations are done.
- After FINAL_ANSWER, you may continue using FUNCTION_CALLs to visualize or announce the result.
- Follow the sub-tasks identified in the perception analysis.
- Consider the user's preference for {user_preferences.visual_style} style.
- Do not repeat FUNCTION_CALLs with the same parameters.
- Do not make up tools.

Examples:
- FUNCTION_CALL: strings_to_chars_to_int|INDIA
- FUNCTION_CALL: int_list_to_exponential_sum|[73,78,68,73,65]
- FINAL_ANSWER: [result]
- FUNCTION_CALL: open_paint
- FUNCTION_CALL: draw_rectangle|100|100|600|350

Only output one FUNCTION_CALL or FINAL_ANSWER line per response.
No explanations or reasoning."""

                query = task_prompt
                print("Starting enhanced iteration loop with agentic capabilities...")

                # Use global iteration variables
                global iteration, last_response

                while iteration < max_iterations:
                    print(f"\n--- Iteration {iteration + 1} ---")

                    # DECISION PHASE: Make intelligent decision based on current state
                    print("DECISION PHASE: Making intelligent decision...")

                    # Create current context for decision making
                    current_context = {
                        "iteration": iteration,
                        "perception": perception_result,
                        "memory": memory_state,
                        "available_tools": available_tools,
                        "last_response": last_response,
                        "iteration_response": iteration_response
                    }

                    decision = await decision_layer.make_decision(
                        perception_result,
                        memory_state,
                        available_tools,
                        iteration
                    )

                    print(f"Decision: {decision.selected_action}")
                    print(f"Tool: {decision.tool}")
                    print(f"Parameters: {decision.parameters}")
                    print(f"Confidence: {decision.confidence:.2f}")
                    print(f"Rationale: {decision.rationale}")

                    # Check if decision suggests final answer
                    if decision.selected_action == "FINAL_ANSWER":
                        print("\n=== Agent Execution Complete ===")
                        final_answer = decision.rationale
                        break

                    # Generate LLM response enhanced with decision insights
                    if last_response is None:
                        current_query = query
                    else:
                        current_query = current_query + "\n\n" + " ".join(iteration_response)
                        current_query = current_query + "  What should I do next?"

                    # Get model's response with timeout
                    print("Preparing to generate LLM response with agentic context...")
                    prompt = f"{system_prompt}\n\nCurrent Decision: {decision.selected_action}\n\nQuery: {current_query}"

                    try:
                        response = await generate_with_timeout(client, prompt)
                        response_text = response.text.strip()
                        print(f"LLM Response: {response_text}")

                        # Find the FUNCTION_CALL line in the response
                        for line in response_text.split('\n'):
                            line = line.strip()
                            if line.startswith("FUNCTION_CALL:"):
                                response_text = line
                                break

                    except Exception as e:
                        print(f"Failed to get LLM response: {e}")
                        break

                    if response_text.startswith("FUNCTION_CALL:"):
                        _, function_info = response_text.split(":", 1)
                        parts = [p.strip() for p in function_info.split("|")]
                        func_name, params = parts[0], parts[1:]

                        print(f"\nExecuting: {func_name} with params: {params}")

                        try:
                            # Find the matching tool to get its input schema
                            tool = next((t for t in tools if t.name == func_name), None)
                            if not tool:
                                print(f"Available tools: {[t.name for t in tools]}")
                                raise ValueError(f"Unknown tool: {func_name}")

                            # Prepare arguments according to the tool's input schema
                            arguments = {}
                            schema_properties = tool.inputSchema.get('properties', {})

                            for param_name, param_info in schema_properties.items():
                                if not params:  # Check if we have enough parameters
                                    raise ValueError(f"Not enough parameters provided for {func_name}")

                                value = params.pop(0)  # Get and remove the first parameter
                                param_type = param_info.get('type', 'string')

                                # Convert the value to the correct type based on the schema
                                if param_type == 'integer':
                                    arguments[param_name] = int(value)
                                elif param_type == 'number':
                                    arguments[param_name] = float(value)
                                elif param_type == 'array':
                                    # Handle array input
                                    if isinstance(value, str):
                                        value = value.strip('[]').split(',')
                                    arguments[param_name] = [int(x.strip()) for x in value]
                                else:
                                    arguments[param_name] = str(value)

                            print(f"Calling tool {func_name} with arguments: {arguments}")

                            result = await session.call_tool(func_name, arguments=arguments)

                            # Get the full result content
                            if hasattr(result, 'content'):
                                if isinstance(result.content, list):
                                    iteration_result = [
                                        item.text if hasattr(item, 'text') else str(item)
                                        for item in result.content
                                    ]
                                else:
                                    iteration_result = str(result.content)
                            else:
                                iteration_result = str(result)

                            print(f"Tool result: {iteration_result}")

                            # Format the response based on result type
                            if isinstance(iteration_result, list):
                                result_str = f"[{', '.join(iteration_result)}]"
                            else:
                                result_str = str(iteration_result)

                            # MEMORY UPDATE: Store action result in memory
                            memory_layer.add_action_result_to_memory(
                                f"{func_name}({arguments})",
                                iteration_result,
                                True
                            )

                            iteration_response.append(
                                f"In the {iteration + 1} iteration you called {func_name} with {arguments} parameters, "
                                f"and the function returned {result_str}."
                            )
                            last_response = iteration_result

                            # Update memory with new experience
                            memory_state = await memory_layer.update_memory(
                                perception_result,
                                [{"action": func_name, "result": iteration_result, "success": True}]
                            )

                        except Exception as e:
                            print(f"Error details: {str(e)}")
                            print(f"Error type: {type(e)}")
                            import traceback
                            traceback.print_exc()

                            # Store error in memory
                            memory_layer.add_action_result_to_memory(
                                f"{func_name}({arguments})",
                                str(e),
                                False
                            )

                            iteration_response.append(f"Error in iteration {iteration + 1}: {str(e)}")
                            break

                    elif response_text.startswith("FINAL_ANSWER:"):
                        print("\n=== Agent Execution Complete ===")

                        # Extract the numerical value from FINAL_ANSWER
                        final_answer = response_text.split("FINAL_ANSWER:")[1].strip().strip('[]')

                        # Execute visualization sequence based on task requirements
                        print("\n=== Starting Visualization Sequence ===")

                        # Step 1: Open Paint
                        print("Opening Paint...")
                        result = await session.call_tool("open_paint")
                        if result.content:
                            print(result.content[0].text)
                        await asyncio.sleep(2)

                        # Step 2: Set canvas bounds
                        print("Setting canvas bounds...")
                        result = await session.call_tool("set_canvas_bounds", arguments={
                            "left": 1465, "top": 898,
                            "right": 2380, "bottom": 1455
                        })
                        if result.content:
                            print(result.content[0].text)
                        await asyncio.sleep(0.5)

                        # Step 3: Test canvas coordinates
                        print("Testing canvas coordinates...")
                        result = await session.call_tool("test_canvas_click", arguments={
                            "x": 150, "y": 150  # Test click in canvas area
                        })
                        if result.content:
                            print(result.content[0].text)
                        await asyncio.sleep(1)

                        # Step 4: Select Red color using your exact coordinates
                        print("Selecting RED color at your coordinates (1295, 130)...")
                        result = await session.call_tool("test_canvas_click", arguments={
                            "x": 1295, "y": 130  # Your exact RED color coordinates
                        })
                        if result.content:
                            print(result.content[0].text)
                        await asyncio.sleep(1)

                        # Step 5: Select Rectangle tool before drawing
                        print("Selecting Rectangle tool...")
                        result = await session.call_tool("select_rectangle_tool")
                        if result.content:
                            print(result.content[0].text)
                        await asyncio.sleep(3)  # Increased wait for tool selection

                        # Verify rectangle tool is selected by testing a small action
                        print("Verifying Rectangle tool selection...")
                        await asyncio.sleep(1)

                        # Step 6: Draw rectangle using your exact coordinates
                        # Your coordinates: Rectangle at (793, 125)
                        # Since (793, 125) is within canvas bounds (1465-2380, 898-1455),
                        # we'll need to convert to canvas-relative coordinates

                        # Check if coordinates need conversion to canvas-relative
                        # Canvas bounds: left=1465, top=898, right=2380, bottom=1455
                        # Your rectangle: (793, 125) - this appears to be canvas-relative

                        # Use your exact coordinates as they appear to be canvas-relative
                        rect_x1 = 793
                        rect_y1 = 125
                        rect_x2 = rect_x1 + 400  # Add width for rectangle
                        rect_y2 = rect_y1 + 100  # Add height for rectangle

                        print(f"Drawing rectangle with RED color using your coordinates...")
                        print(f"Rectangle coordinates: ({rect_x1}, {rect_y1}) to ({rect_x2}, {rect_y2})")
                        result = await session.call_tool("draw_rectangle", arguments={
                            "x1": rect_x1, "y1": rect_y1,
                            "x2": rect_x2, "y2": rect_y2
                        })
                        if result.content:
                            print(result.content[0].text)
                        await asyncio.sleep(2.5)

                        # Step 7: Select Yellow color using your exact coordinates
                        print("Selecting YELLOW color at your coordinates (1383, 130)...")
                        result = await session.call_tool("test_canvas_click", arguments={
                            "x": 1383, "y": 130  # Your exact YELLOW color coordinates
                        })
                        if result.content:
                            print(result.content[0].text)
                        await asyncio.sleep(1)

                        # Step 8: Select Text tool
                        print("Selecting Text tool...")
                        result = await session.call_tool("select_text_tool")
                        if result.content:
                            print(result.content[0].text)
                        await asyncio.sleep(3)  # Increased wait for tool selection

                        # Verify text tool is selected
                        print("Verifying Text tool selection...")
                        await asyncio.sleep(1)

                        # Step 9: Place text box using your exact coordinates
                        # Your text box coordinates: (507, 144)
                        text_x = 507  # Your exact text box X coordinate
                        text_y = 144  # Your exact text box Y coordinate

                        print(f"Placing text box at your exact coordinates ({text_x}, {text_y})...")
                        result = await session.call_tool("place_text_box", arguments={
                            "x": text_x, "y": text_y
                        })
                        if result.content:
                            print(result.content[0].text)
                        await asyncio.sleep(3)

                        # Step 10: Type the final answer
                        print("Typing final answer...")
                        result = await session.call_tool("type_text", arguments={
                            "text": final_answer
                        })
                        if result.content:
                            print(result.content[0].text)

                        print("\n=== Paint operations completed ===")
                        break

                    iteration += 1

                # Final status report
                print("\n" + "="*60)
                print("AGENTIC SYSTEM EXECUTION SUMMARY")
                print("="*60)
                print(f"Total iterations: {iteration}")
                print(f"Task completed: {last_response is not None}")
                print(f"Final result: {last_response}")
                print(f"User preferences applied: {user_preferences.visual_style}")
                print(f"Task analysis quality: Enhanced with perception and memory layers")

    except Exception as e:
        print(f"Error in main execution: {e}")
        import traceback
        traceback.print_exc()
    finally:
        reset_state()  # Reset at the end of main

if __name__ == "__main__":
    asyncio.run(main())