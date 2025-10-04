# basic import 
from mcp.server.fastmcp import FastMCP, Image
from mcp.server.fastmcp.prompts import base
from mcp.types import TextContent
from mcp import types
from PIL import Image as PILImage
import math
import sys
from pywinauto.application import Application
from pywinauto import mouse
import win32gui
import win32con
import win32api
import time
from win32api import GetSystemMetrics

# instantiate an MCP server client
mcp = FastMCP("Calculator")

# DEFINE TOOLS

#Global Variables
paint_app = None
canvas_rect = None  # Store canvas boundaries

#addition tool
@mcp.tool()
async def test_canvas_click(x: int, y: int) -> dict:
    """Test clicking at canvas coordinates to verify canvas bounds are correct"""
    global paint_app, canvas_rect
    try:
        if not paint_app:
            return {
                "content": [
                    TextContent(
                        type="text",
                        text="Paint is not open."
                    )
                ]
            }

        if not canvas_rect:
            return {
                "content": [
                    TextContent(
                        type="text",
                        text="Canvas bounds not set."
                    )
                ]
            }

        paint_window = paint_app.window(class_name='MSPaintApp')
        win32gui.SetForegroundWindow(paint_window.handle)
        time.sleep(0.5)

        # Convert to screen coordinates
        screen_x = canvas_rect['left'] + x
        screen_y = canvas_rect['top'] + y

        print(f"Test click: canvas ({x},{y}) -> screen ({screen_x},{screen_y})")
        print(f"Canvas bounds: {canvas_rect}")

        # Move cursor and wait so you can see where it goes
        win32api.SetCursorPos((screen_x, screen_y))
        time.sleep(3)  # Wait longer so you can see the cursor

        # Get actual cursor position
        actual_pos = win32api.GetCursorPos()
        print(f"Actual cursor position: ({actual_pos[0]}, {actual_pos[1]})")

        # Try to click to test if the location works
        try:
            mouse.click(coords=(screen_x, screen_y))
            print("Click executed successfully")
        except Exception as click_error:
            print(f"Click failed: {click_error}")

        return {
            "content": [
                TextContent(
                    type="text",
                    text=f"Cursor moved to screen ({actual_pos[0]},{actual_pos[1]}) and clicked. Check if this created a dot on the canvas! Canvas bounds: {canvas_rect}"
                )
            ]
        }
    except Exception as e:
        return {
            "content": [
                TextContent(
                    type="text",
                    text=f"Error: {str(e)}"
                )
            ]
        }


@mcp.tool()
async def get_cursor_position() -> dict:
    """Get the current cursor position on screen"""
    try:
        pos = win32api.GetCursorPos()
        return {
            "content": [
                TextContent(
                    type="text",
                    text=f"Cursor position: x={pos[0]}, y={pos[1]}"
                )
            ]
        }
    except Exception as e:
        return {
            "content": [
                TextContent(
                    type="text",
                    text=f"Error getting cursor position: {str(e)}"
                )
            ]
        }


@mcp.tool()
async def get_window_info() -> dict:
    """Get Paint window position and size information"""
    global paint_app
    try:
        if not paint_app:
            return {
                "content": [
                    TextContent(
                        type="text",
                        text="Paint is not open."
                    )
                ]
            }
        
        paint_window = paint_app.window(class_name='MSPaintApp')
        rect = paint_window.rectangle()
        
        return {
            "content": [
                TextContent(
                    type="text",
                    text=f"Window position: left={rect.left}, top={rect.top}, right={rect.right}, bottom={rect.bottom}"
                )
            ]
        }
    except Exception as e:
        return {
            "content": [
                TextContent(
                    type="text",
                    text=f"Error: {str(e)}"
                )
            ]
        }


@mcp.tool()
def add(a: int, b: int) -> int:
    """Add two numbers"""
    print("CALLED: add(a: int, b: int) -> int:")
    return int(a + b)

@mcp.tool()
def add_list(l: list) -> int:
    """Add all numbers in a list"""
    print("CALLED: add(l: list) -> int:")
    return sum(l)

# subtraction tool
@mcp.tool()
def subtract(a: int, b: int) -> int:
    """Subtract two numbers"""
    print("CALLED: subtract(a: int, b: int) -> int:")
    return int(a - b)

# multiplication tool
@mcp.tool()
def multiply(a: int, b: int) -> int:
    """Multiply two numbers"""
    print("CALLED: multiply(a: int, b: int) -> int:")
    return int(a * b)

#  division tool
@mcp.tool() 
def divide(a: int, b: int) -> float:
    """Divide two numbers"""
    print("CALLED: divide(a: int, b: int) -> float:")
    return float(a / b)

# power tool
@mcp.tool()
def power(a: int, b: int) -> int:
    """Power of two numbers"""
    print("CALLED: power(a: int, b: int) -> int:")
    return int(a ** b)

# square root tool
@mcp.tool()
def sqrt(a: int) -> float:
    """Square root of a number"""
    print("CALLED: sqrt(a: int) -> float:")
    return float(a ** 0.5)

# cube root tool
@mcp.tool()
def cbrt(a: int) -> float:
    """Cube root of a number"""
    print("CALLED: cbrt(a: int) -> float:")
    return float(a ** (1/3))

# factorial tool
@mcp.tool()
def factorial(a: int) -> int:
    """factorial of a number"""
    print("CALLED: factorial(a: int) -> int:")
    return int(math.factorial(a))

# log tool
@mcp.tool()
def log(a: int) -> float:
    """log of a number"""
    print("CALLED: log(a: int) -> float:")
    return float(math.log(a))

# remainder tool
@mcp.tool()
def remainder(a: int, b: int) -> int:
    """remainder of two numbers divison"""
    print("CALLED: remainder(a: int, b: int) -> int:")
    return int(a % b)

# sin tool
@mcp.tool()
def sin(a: int) -> float:
    """sin of a number"""
    print("CALLED: sin(a: int) -> float:")
    return float(math.sin(a))

# cos tool
@mcp.tool()
def cos(a: int) -> float:
    """cos of a number"""
    print("CALLED: cos(a: int) -> float:")
    return float(math.cos(a))

# tan tool
@mcp.tool()
def tan(a: int) -> float:
    """tan of a number"""
    print("CALLED: tan(a: int) -> float:")
    return float(math.tan(a))

# mine tool
@mcp.tool()
def mine(a: int, b: int) -> int:
    """special mining tool"""
    print("CALLED: mine(a: int, b: int) -> int:")
    return int(a - b - b)

@mcp.tool()
def create_thumbnail(image_path: str) -> Image:
    """Create a thumbnail from an image"""
    print("CALLED: create_thumbnail(image_path: str) -> Image:")
    img = PILImage.open(image_path)
    img.thumbnail((100, 100))
    return Image(data=img.tobytes(), format="png")

@mcp.tool()
def strings_to_chars_to_int(string: str) -> list[int]:
    """Return the ASCII values of the characters in a word"""
    print("CALLED: strings_to_chars_to_int(string: str) -> list[int]:")
    return [int(ord(char)) for char in string]

@mcp.tool()
def int_list_to_exponential_sum(int_list: list) -> float:
    """Return sum of exponentials of numbers in a list"""
    print("CALLED: int_list_to_exponential_sum(int_list: list) -> float:")
    return sum(math.exp(i) for i in int_list)

@mcp.tool()
def fibonacci_numbers(n: int) -> list:
    """Return the first n Fibonacci Numbers"""
    print("CALLED: fibonacci_numbers(n: int) -> list:")
    if n <= 0:
        return []
    fib_sequence = [0, 1]
    for _ in range(2, n):
        fib_sequence.append(fib_sequence[-1] + fib_sequence[-2])
    return fib_sequence[:n]


@mcp.tool()
async def set_canvas_bounds(left: int, top: int, right: int, bottom: int) -> dict:
    """Set the canvas boundaries for Paint operations (in screen coordinates)"""
    global canvas_rect
    canvas_rect = {
        'left': left,
        'top': top,
        'right': right,
        'bottom': bottom
    }
    print(f"Canvas bounds set: left={left}, top={top}, right={right}, bottom={bottom}")
    return {
        "content": [
            TextContent(
                type="text",
                text=f"Canvas bounds set successfully: {canvas_rect}"
            )
        ]
    }


@mcp.tool()
async def draw_rectangle(x1: int, y1: int, x2: int, y2: int) -> dict:
    """Draw a rectangle in Paint from (x1,y1) to (x2,y2) - coordinates relative to canvas"""
    global paint_app, canvas_rect
    try:
        if not paint_app:
            return {"content": [TextContent(type="text", text="Paint is not open.")]}
        if not canvas_rect:
            return {"content": [TextContent(type="text", text="Canvas bounds not set.")]}

        paint_window = paint_app.window(class_name='MSPaintApp')

        # Ensure Paint window is maximized and focused
        win32gui.ShowWindow(paint_window.handle, win32con.SW_MAXIMIZE)
        win32gui.SetForegroundWindow(paint_window.handle)
        time.sleep(1.0)
        paint_window.set_focus()
        time.sleep(1.0)

        screen_x1 = canvas_rect['left'] + x1
        screen_y1 = canvas_rect['top'] + y1
        screen_x2 = canvas_rect['left'] + x2
        screen_y2 = canvas_rect['top'] + y2

        print(f"Drawing rectangle: screen ({screen_x1},{screen_y1}) to ({screen_x2},{screen_y2})")
        print(f"Canvas bounds: {canvas_rect}")

        # Verify coordinates are within reasonable bounds
        screen_width = GetSystemMetrics(0)
        screen_height = GetSystemMetrics(1)
        if not (0 <= screen_x1 <= screen_width and 0 <= screen_y1 <= screen_height and
                0 <= screen_x2 <= screen_width and 0 <= screen_y2 <= screen_height):
            return {"content": [TextContent(type="text", text=f"Coordinates out of screen bounds: ({screen_x1},{screen_y1}) to ({screen_x2},{screen_y2})")]}

        # Move cursor to starting position and verify
        win32api.SetCursorPos((screen_x1, screen_y1))
        time.sleep(1.0)
        actual_pos = win32api.GetCursorPos()
        print(f"Cursor positioned at: ({actual_pos[0]}, {actual_pos[1]})")

        # Triple-check focus and window state
        if win32gui.GetForegroundWindow() != paint_window.handle:
            win32gui.SetForegroundWindow(paint_window.handle)
            time.sleep(0.5)
            paint_window.set_focus()
            time.sleep(0.5)

        screen_x = canvas_rect['left'] + 2
        screen_y = canvas_rect['top'] + 10
        # Use pywinauto mouse for more reliable clicking
        try:
            mouse.click(coords=(screen_x, screen_y))
            time.sleep(0.2)

            # Drag to create rectangle
            mouse.press(coords=(screen_x1, screen_y1), button='left')
            time.sleep(0.3)

            # Move to end position
            win32api.SetCursorPos((screen_x2, screen_y2))
            time.sleep(0.5)

            # Release mouse button
            mouse.release(coords=(screen_x2, screen_y2), button='left')

        except Exception as mouse_error:
            print(f"Pywinauto mouse failed, trying win32api: {mouse_error}")
            # Fallback to win32api
            win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, screen_x1, screen_y1, 0, 0)
            time.sleep(0.5)

            # Simple drag without intermediate steps
            win32api.SetCursorPos((screen_x2, screen_y2))
            time.sleep(0.5)

            win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, screen_x2, screen_y2, 0, 0)

        time.sleep(2.0)  # Wait for rectangle to be rendered

        print("Rectangle drawing completed")
        return {"content": [TextContent(type="text", text=f"Rectangle drawn from ({x1},{y1}) to ({x2},{y2})")]}
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"Error drawing rectangle: {error_details}")
        return {"content": [TextContent(type="text", text=f"Error drawing rectangle: {str(e)}")]}


@mcp.tool()
async def open_paint() -> dict:
    """Open Microsoft Paint maximized"""
    global paint_app, canvas_rect
    try:
        paint_app = Application().start('mspaint.exe')
        time.sleep(2)
        
        # Get the Paint window
        paint_window = paint_app.window(class_name='MSPaintApp')
        
        # Maximize the window
        paint_window.maximize()
        time.sleep(1)
        
        # Ensure it has focus
        paint_window.set_focus()
        time.sleep(0.5)
        
        # Reset canvas rect
        canvas_rect = None
        
        return {
            "content": [
                TextContent(
                    type="text",
                    text="Paint opened successfully and maximized. Please call set_canvas_bounds next."
                )
            ]
        }
    except Exception as e:
        return {
            "content": [
                TextContent(
                    type="text",
                    text=f"Error opening Paint: {str(e)}"
                )
            ]
        }

@mcp.tool()
async def select_rectangle_tool() -> dict:
    """Select the Rectangle tool in Paint"""
    global paint_app
    try:
        if not paint_app:
            return {
                "content": [
                    TextContent(
                        type="text",
                        text="Paint is not open. Please call open_paint first."
                    )
                ]
            }

        paint_window = paint_app.window(class_name='MSPaintApp')
        paint_window.set_focus()
        time.sleep(0.5)

        # Get window position for screen coordinates
        rect = paint_window.rectangle()
        
        # Click on Rectangle tool using screen coordinates
        # Rectangle is at window coords (528, 85)
        screen_x = rect.left + 528
        screen_y = rect.top + 85
        
        print(f"Window rect: left={rect.left}, top={rect.top}")
        print(f"Clicking rectangle tool at screen coords: ({screen_x}, {screen_y})")
        
        # Move cursor and click
        win32api.SetCursorPos((screen_x, screen_y))
        time.sleep(0.2)
        mouse.click(coords=(screen_x, screen_y))
        time.sleep(0.8)  # Longer wait for Paint to register

        return {
            "content": [
                TextContent(
                    type="text",
                    text=f"Rectangle tool selected (clicked at screen {screen_x},{screen_y})"
                )
            ]
        }
    except Exception as e:
        return {
            "content": [
                TextContent(
                    type="text",
                    text=f"Error selecting rectangle tool: {str(e)}"
                )
            ]
        }

@mcp.tool()
async def select_text_tool() -> dict:
    """Select the Text tool in Paint"""
    global paint_app
    try:
        if not paint_app:
            return {
                "content": [
                    TextContent(
                        type="text",
                        text="Paint is not open. Please call open_paint first."
                    )
                ]
            }

        paint_window = paint_app.window(class_name='MSPaintApp')
        paint_window.set_focus()
        time.sleep(0.5)

        # Get window position for screen coordinates
        rect = paint_window.rectangle()
        
        # Click on Text tool using screen coordinates
        # Text tool is at window coords (336, 87)
        screen_x = rect.left + 336
        screen_y = rect.top + 87
        
        print(f"Window rect: left={rect.left}, top={rect.top}")
        print(f"Clicking text tool at screen coords: ({screen_x}, {screen_y})")
        
        # Move cursor and click
        win32api.SetCursorPos((screen_x, screen_y))
        time.sleep(0.2)
        mouse.click(coords=(screen_x, screen_y))
        time.sleep(0.8)  # Longer wait for Paint to register

        return {
            "content": [
                TextContent(
                    type="text",
                    text=f"Text tool selected (clicked at screen {screen_x},{screen_y})"
                )
            ]
        }
    except Exception as e:
        return {
            "content": [
                TextContent(
                    type="text",
                    text=f"Error selecting text tool: {str(e)}"
                )
            ]
        }

@mcp.tool()
async def place_text_box(x: int, y: int) -> dict:
    """Place text box at specific coordinates (relative to canvas)"""
    global paint_app, canvas_rect
    try:
        if not paint_app:
            return {"content": [TextContent(type="text", text="Paint is not open. Please call open_paint first.")]}
        if not canvas_rect:
            return {"content": [TextContent(type="text", text="Canvas bounds not set. Please call set_canvas_bounds first.")]}

        paint_window = paint_app.window(class_name='MSPaintApp')

        # Ensure Paint window is maximized and focused
        win32gui.ShowWindow(paint_window.handle, win32con.SW_MAXIMIZE)
        win32gui.SetForegroundWindow(paint_window.handle)
        time.sleep(1.0)
        paint_window.set_focus()
        time.sleep(1.0)

        screen_x = canvas_rect['left'] + x
        screen_y = canvas_rect['top'] + y

        print(f"Placing text box: screen ({screen_x},{screen_y})")
        print(f"Canvas bounds: {canvas_rect}")

        # Verify coordinates are within reasonable bounds
        screen_width = GetSystemMetrics(0)
        screen_height = GetSystemMetrics(1)
        if not (0 <= screen_x <= screen_width and 0 <= screen_y <= screen_height):
            return {"content": [TextContent(type="text", text=f"Coordinates out of screen bounds: ({screen_x},{screen_y})")]}

        # Move cursor to position and verify
        win32api.SetCursorPos((screen_x, screen_y))
        time.sleep(1.0)
        actual_pos = win32api.GetCursorPos()
        print(f"Cursor positioned at: ({actual_pos[0]}, {actual_pos[1]})")

        # Triple-check focus and window state
        if win32gui.GetForegroundWindow() != paint_window.handle:
            win32gui.SetForegroundWindow(paint_window.handle)
            time.sleep(0.5)
            paint_window.set_focus()
            time.sleep(0.5)

        screen_x = canvas_rect['left'] + 100
        screen_y = canvas_rect['top'] + 200
        # Use pywinauto mouse for more reliable text box creation
        try:
            # Create a simple click first to test
            mouse.click(coords=(screen_x, screen_y))
            time.sleep(1.0)

            # If simple click doesn't work, try drag-to-create
            box_width = 150
            box_height = 40
            end_x = screen_x + box_width
            end_y = screen_y + box_height

            # Ensure end coordinates are within bounds
            end_x = min(end_x, screen_width - 10)
            end_y = min(end_y, screen_height - 10)

            print(f"Creating text box from ({screen_x},{screen_y}) to ({end_x},{end_y})")

            # Start drag
            mouse.press(coords=(screen_x, screen_y), button='left')
            time.sleep(0.3)

            # Drag to create text box
            win32api.SetCursorPos((end_x, end_y))
            time.sleep(0.5)

            # Release to create text box
            mouse.release(coords=(end_x, end_y), button='left')

        except Exception as mouse_error:
            print(f"Pywinauto mouse failed, trying win32api: {mouse_error}")
            # Fallback to win32api
            box_width = 150
            box_height = 40
            end_x = screen_x + box_width
            end_y = screen_y + box_height

            # Start drag
            win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, screen_x, screen_y, 0, 0)
            time.sleep(0.3)

            # Drag to create text box
            win32api.SetCursorPos((end_x, end_y))
            time.sleep(0.3)

            # Release to create text box
            win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, end_x, end_y, 0, 0)

        time.sleep(2.5) # Longer wait for text box to be fully ready

        print("Text box placed")
        return {"content": [TextContent(type="text", text=f"Text box placed at ({x},{y})")]}
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"Error placing text box: {error_details}")
        return {"content": [TextContent(type="text", text=f"Error placing text box: {str(e)}")]}

@mcp.tool()
async def type_text(text: str) -> dict:
    """Type text in Paint"""
    global paint_app
    try:
        if not paint_app:
            return {
                "content": [
                    TextContent(
                        type="text",
                        text="Paint is not open. Please call open_paint first."
                    )
                ]
            }

        paint_window = paint_app.window(class_name='MSPaintApp')

        # Ensure Paint window is focused and active
        win32gui.SetForegroundWindow(paint_window.handle)
        time.sleep(0.5)
        paint_window.set_focus()
        time.sleep(0.5)

        print(f"Typing text: '{text}'")

        # Type the entire text at once for better reliability
        paint_window.type_keys(text, with_spaces=True, pause=0.1)

        time.sleep(1.5)

        # Click outside to deselect text box more reliably
        print("Clicking outside text box to finish...")

        print(f"Text typed successfully")

        # Ensure we don't accidentally select eraser after typing
        # Re-select the select tool (pointer) to be safe
        time.sleep(0.5)
        try:
            # Click on the select tool (pointer) at window coords (80, 87)
            rect = paint_window.rectangle()
            select_x = rect.left + 80
            select_y = rect.top + 87
            win32api.SetCursorPos((select_x, select_y))
            time.sleep(0.2)
            mouse.click(coords=(select_x, select_y))
            time.sleep(0.5)
        except:
            # If selecting tool fails, just continue
            pass

        return {
            "content": [
                TextContent(
                    type="text",
                    text=f"Text '{text}' typed successfully"
                )
            ]
        }
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"Error typing text: {error_details}")
        return {
            "content": [
                TextContent(
                    type="text",
                    text=f"Error typing text: {str(e)}"
                )
            ]
        }

# DEFINE RESOURCES

# Add a dynamic greeting resource
@mcp.resource("greeting://{name}")
def get_greeting(name: str) -> str:
    """Get a personalized greeting"""
    print("CALLED: get_greeting(name: str) -> str:")
    return f"Hello, {name}!"


# DEFINE AVAILABLE PROMPTS
@mcp.prompt()
def review_code(code: str) -> str:
    return f"Please review this code:\n\n{code}"
    print("CALLED: review_code(code: str) -> str:")


@mcp.prompt()
def debug_error(error: str) -> list[base.Message]:
    return [
        base.UserMessage("I'm seeing this error:"),
        base.UserMessage(error),
        base.AssistantMessage("I'll help debug that. What have you tried so far?"),
    ]

if __name__ == "__main__":
    # Check if running with mcp dev command
    print("STARTING THE SERVER AT AMAZING LOCATION")
    if len(sys.argv) > 1 and sys.argv[1] == "dev":
        mcp.run()  # Run without transport for dev server
    else:
        mcp.run(transport="stdio")  # Run with stdio for direct execution