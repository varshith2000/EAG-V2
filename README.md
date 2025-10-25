# Agentic System with 4 Cognitive Layers

This project implements an advanced agentic system with four distinct cognitive layers, designed to solve complex tasks through intelligent perception, memory, decision-making, and action execution.

## Table of Contents
- [System Architecture](#system-architecture)
- [Features](#features)
- [Files Structure](#files-structure)
- [Installation](#installation)
- [Usage](#usage)
- [How It Works](#how-it-works)
- [Cognitive Layers](#cognitive-layers)
- [Task Execution](#task-execution)

## System Architecture

The agentic system follows a layered architecture pattern with four distinct cognitive layers:

1. **Perception Layer** - Interprets and understands user requests
2. **Memory Layer** - Stores and retrieves relevant information
3. **Decision Layer** - Makes intelligent choices based on context
4. **Action Layer** - Executes decisions and interacts with tools

This architecture enables the system to process complex tasks through a cognitive pipeline that mimics human problem-solving approaches.

## Features

- **User Preference Collection**: Gathers user preferences before task execution to personalize the experience
- **Pydantic Data Models**: Strongly typed data models for all system inputs and outputs
- **Paint Automation**: Automated drawing and text placement in Microsoft Paint
- **Mathematical Computation**: Calculates ASCII values and exponential sums
- **Comprehensive Logging**: Detailed terminal output for debugging and monitoring
- **Modular Design**: Clean separation of concerns with dedicated modules for each cognitive layer

## Files Structure

```
├── main.py              # Main entry point and system orchestrator
├── perception.py        # Perception layer implementation
├── memory.py            # Memory layer implementation
├── decision.py          # Decision layer implementation
├── action.py            # Action layer implementation
├── agentic_models.py    # Pydantic data models for the system
├── server.py            # MCP server with automation tools
├── README.md            # This documentation file
└── REFACTORED_SUMMARY.md # Refactoring summary and improvements
```

## Installation

1. Ensure you have Python 3.8+ installed
2. Install required dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Set up your Google Gemini API key in the `.env` file:
   ```
   GEMINI_API_KEY=your_actual_api_key_here
   ```

## Usage

Run the agentic system with:

```bash
python main.py
```

Upon execution, the system will:
1. Prompt you to enter your preferences (creative task types, visual styles, interests, etc.)
2. Analyze the mathematical task (ASCII values and exponential sum calculation)
3. Execute the computational steps
4. Visualize the results in Microsoft Paint

## How It Works

The agentic system processes tasks through its four cognitive layers in a sequential pipeline:

1. **Perception**: Analyzes the user's request and breaks it down into actionable components
2. **Memory**: Stores context and retrieves relevant information for decision-making
3. **Decision**: Determines the optimal next step based on current context and goals
4. **Action**: Executes the decided action using available tools

This cycle repeats until the task is completed, with each layer contributing specialized capabilities to the overall problem-solving process.

## Cognitive Layers

### Perception Layer (`perception.py`)
Responsible for understanding user prompts through:
- Pattern matching for mathematical operations and concepts
- LLM-based semantic analysis for deeper understanding
- Entity extraction and task decomposition
- Visualization requirement identification

### Memory Layer (`memory.py`)
Manages information storage and retrieval:
- Working memory for current task context
- Long-term memory for accumulated knowledge
- Relevant facts extraction for current tasks
- Procedural knowledge activation

### Decision Layer (`decision.py`)
Makes intelligent decisions based on:
- Current task analysis from perception
- Available information from memory
- Tool capabilities assessment
- Confidence-based action selection
- Alternative option generation

### Action Layer (`action.py`)
Executes decisions and manages tool interactions:
- Tool calling through MCP protocol
- Action result processing
- Visualization sequence coordination
- Error handling and recovery

## Task Execution

The system performs a specific mathematical and visualization task:

### Mathematical Computation
1. Converts the string "INDIA" to ASCII values: [73, 78, 68, 73, 65]
2. Calculates the exponential of each ASCII value: [e^73, e^78, e^68, e^73, e^65]
3. Computes the sum of all exponential values: e^73 + e^78 + e^68 + e^73 + e^65

### Visualization in Microsoft Paint
1. Opens Microsoft Paint application
2. Sets canvas boundaries for accurate coordinate mapping
3. Selects RED color from the palette at coordinates (1295, 130)
4. Draws a rectangle at coordinates (656, 100) to (1056, 200)
5. Selects YELLOW color from the palette at coordinates (1383, 130)
6. Places a text box at coordinates (426, 109)
7. Types the computed mathematical result in the text box

The system demonstrates both computational accuracy and precise UI automation capabilities.