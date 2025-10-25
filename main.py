import os
import asyncio
from dotenv import load_dotenv
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from google import genai

# Import agentic layers and models
from agentic_models import UserPreferences
from perception import PerceptionLayer
from memory import MemoryLayer
from decision import DecisionLayer
from action import ActionLayer

# Load environment variables
load_dotenv()

async def get_user_preferences() -> UserPreferences:
    """Get user preferences before starting the agentic flow"""
    print("=" * 60)
    print("USER PREFERENCE COLLECTION")
    print("=" * 60)
    
    print("Before we begin, please tell me about your preferences:")
    
    creative_task = input("What type of creative tasks do you enjoy? (default: Mathematical visualizations): ").strip()
    if not creative_task:
        creative_task = "Mathematical visualizations"
    
    visual_style = input("What visual style do you prefer? (default: Minimalist and clean): ").strip()
    if not visual_style:
        visual_style = "Minimalist and clean"
    
    interests = input("What are your interest areas? (comma separated, default: Science and technology): ").strip()
    if interests:
        interest_areas = [interest.strip() for interest in interests.split(",")]
    else:
        interest_areas = ["Science and technology"]
    
    location = input("Where are you located? (optional): ").strip() or None
    favorite_topics = input("What are your favorite topics? (comma separated, optional): ").strip()
    if favorite_topics:
        favorite_topics = [topic.strip() for topic in favorite_topics.split(",")]
    else:
        favorite_topics = []
    
    cultural_context = input("Any cultural context I should be aware of? (optional): ").strip() or None
    
    preferences = UserPreferences(
        creative_task_type=creative_task,
        visual_style=visual_style,
        interest_areas=interest_areas,
        location=location,
        favorite_topics=favorite_topics,
        cultural_context=cultural_context
    )
    
    print(f"\nThank you! Your preferences have been recorded:")
    print(f"- Creative Task Type: {preferences.creative_task_type}")
    print(f"- Visual Style: {preferences.visual_style}")
    print(f"- Interest Areas: {', '.join(preferences.interest_areas)}")
    if preferences.location:
        print(f"- Location: {preferences.location}")
    if preferences.favorite_topics:
        print(f"- Favorite Topics: {', '.join(preferences.favorite_topics)}")
    if preferences.cultural_context:
        print(f"- Cultural Context: {preferences.cultural_context}")
    
    print("=" * 60)
    return preferences

async def main():
    # Get user preferences first
    user_preferences = await get_user_preferences()
    
    # Initialize Gemini client
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key == "your_gemini_api_key_here":
        print("ERROR: GEMINI_API_KEY not found in environment variables!")
        print("Please:")
        print("1. Get your API key from: https://aistudio.google.com/app/apikey")
        print("2. Open the .env file")
        print("3. Replace 'your_gemini_api_key_here' with your actual API key")
        return
    
    try:
        client = genai.Client(api_key=api_key)
        print("Gemini client initialized successfully")
    except Exception as e:
        print(f"ERROR: Failed to initialize Gemini client: {e}")
        return
    
    # Initialize agentic layers
    perception_layer = PerceptionLayer(client, user_preferences)
    memory_layer = MemoryLayer(client, user_preferences)
    decision_layer = DecisionLayer(client, user_preferences)
    
    print("Agentic layers initialized successfully!")
    print("=" * 60)
    
    try:
        # Create MCP server connection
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
                
                # Define the task prompt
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
                
                # PERCEPTION PHASE
                print("\n" + "="*50)
                print("PERCEPTION PHASE: Analyzing task...")
                print("="*50)
                
                perception_result = await perception_layer.perceive_prompt(task_prompt)
                
                # MEMORY PHASE
                print("\n" + "="*50)
                print("MEMORY PHASE: Initializing memory...")
                print("="*50)
                
                memory_state = await memory_layer.update_memory(perception_result, [])
                
                # Initialize action layer
                action_layer = ActionLayer(session, client)
                
                # Main agentic loop
                max_iterations = 10
                iteration = 0
                action_history = []
                
                while iteration < max_iterations:
                    print(f"\n--- Iteration {iteration + 1} ---")
                    
                    # DECISION PHASE
                    print("DECISION PHASE: Making intelligent decision...")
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
                        break
                    
                    # ACTION PHASE
                    action_result = await action_layer.execute_action(decision, memory_state)
                    action_history.append(action_result)
                    
                    if not action_result.success:
                        print(f"Action failed: {action_result.error_message}")
                        break
                    
                    print(f"Action result: {action_result.result}")
                    
                    # Update memory with action result
                    memory_layer.add_action_result_to_memory(
                        f"{action_result.action}({action_result.parameters})",
                        action_result.result,
                        action_result.success
                    )
                    
                    # Update memory state
                    memory_state = await memory_layer.update_memory(
                        perception_result,
                        [{"action": action_result.action, "result": action_result.result, "success": action_result.success}]
                    )
                    
                    iteration += 1
                
                # Visualization phase
                if action_history and action_history[-1].success:
                    print("\n=== Starting Visualization Sequence ===")
                    
                    # Get the final result from the last successful action
                    final_result = action_history[-1].result
                    
                    # Execute visualization sequence
                    visualization_results = await action_layer.execute_visualization_sequence(final_result)
                    
                    print("\n=== Paint operations completed ===")
                
                # Final status report
                print("\n" + "="*60)
                print("AGENTIC SYSTEM EXECUTION SUMMARY")
                print("="*60)
                print(f"Total iterations: {iteration}")
                print(f"Task completed: {len(action_history) > 0 and action_history[-1].success}")
                if action_history:
                    print(f"Final result: {action_history[-1].result}")
                print(f"User preferences applied: {user_preferences.visual_style}")
                print(f"Task analysis quality: Enhanced with perception and memory layers")
                
    except Exception as e:
        print(f"Error in main execution: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())