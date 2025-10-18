# Browser Simulator with Gemini 2.5 Computer Use AI
# Should have function to navigate website and interact in real time
# And save the screenshots or videos of the process

import asyncio
import os
import json
import base64
from datetime import datetime
from typing import Dict, List, Optional, Any, Union
from pathlib import Path

from playwright.async_api import async_playwright, Browser, BrowserContext, Page
import google.generativeai as genai
from PIL import Image
import io


class BrowserSession:
    """Manages individual browser sessions with Playwright integration."""
    
    def __init__(self, 
                 headless: bool = True,
                 record_video: bool = False,
                 screenshot_mode: str = "auto",
                 video_dir: str = "gemini_snapshots",
                 user_data_dir: Optional[str] = None,
                 session_id: Optional[str] = None):
        """
        Initialize a browser session.

        Args:
            headless: Run browser in headless mode
            record_video: Enable video recording
            screenshot_mode: "auto" for key moments, "manual" for on-demand
            video_dir: Directory for recordings
            user_data_dir: Persistent session storage
            session_id: Unique identifier for this session
        """
        self.headless = headless
        self.record_video = record_video
        self.screenshot_mode = screenshot_mode
        self.video_dir = video_dir
        self.user_data_dir = user_data_dir
        self.session_id = session_id or f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Playwright objects
        self.playwright = None
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None
        
        # Recording state
        self.recording_path = None
        self.screenshot_count = 0
        
        # Create directories
        os.makedirs(video_dir, exist_ok=True)
        if user_data_dir:
            os.makedirs(user_data_dir, exist_ok=True)
    
    async def start(self):
        """Start the browser session."""
        self.playwright = await async_playwright().start()
        
        # Configure browser launch options
        launch_options = {"headless": self.headless}
        if self.user_data_dir:
            launch_options["user_data_dir"] = self.user_data_dir
            
        self.browser = await self.playwright.chromium.launch(**launch_options)
        
        # Configure context options
        context_options = {}
        if self.record_video:
            context_options["record_video_dir"] = self.video_dir
            context_options["record_video_size"] = {"width": 1280, "height": 720}
        
        self.context = await self.browser.new_context(**context_options)
        self.page = await self.context.new_page()
        
        # Set viewport for consistent screenshots
        await self.page.set_viewport_size({"width": 1280, "height": 720})
        
        print(f"Browser session {self.session_id} started (headless={self.headless})")
    
    async def navigate(self, url: str, wait_for_load: bool = True) -> str:
        """
        Navigate to a URL and optionally capture screenshot.
        
        Args:
            url: URL to navigate to
            wait_for_load: Wait for page load event
            
        Returns:
            Current URL after navigation
        """
        if not self.page:
            raise RuntimeError("Session not started. Call start() first.")
        
        print(f"Navigating to: {url}")
        await self.page.goto(url, wait_until="networkidle" if wait_for_load else "load")
        
        if self.screenshot_mode == "auto":
            await self.take_screenshot("navigation")
        
        return self.page.url
    
    async def take_screenshot(self, event_name: str = "screenshot") -> str:
        """
        Take a screenshot and save it in PNG format (required by Gemini Computer Use API).
        
        Args:
            event_name: Name for the screenshot file
            
        Returns:
            Path to the saved screenshot
        """
        if not self.page:
            raise RuntimeError("Session not started. Call start() first.")
        
        self.screenshot_count += 1
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
        filename = f"{self.session_id}_{event_name}_{timestamp}.png"
        filepath = os.path.join(self.video_dir, filename)
        
        # Ensure PNG format for Gemini Computer Use API
        await self.page.screenshot(path=filepath, full_page=True, type='png')
        print(f"Screenshot saved: {filepath}")
        
        return filepath
    
    async def get_page_content(self) -> Dict[str, Any]:
        """Get current page content and metadata."""
        if not self.page:
            raise RuntimeError("Session not started. Call start() first.")
        
        return {
            "url": self.page.url,
            "title": await self.page.title(),
            "viewport": await self.page.viewport_size(),
            "timestamp": datetime.now().isoformat()
        }
    
    async def close(self):
        """Close the browser session and save video if recording."""
        if self.context and self.record_video:
            # Get video path before closing context
            video_path = await self.context.close()
            if video_path:
                print(f"Video saved: {video_path}")
        
        if self.browser:
            await self.browser.close()
        
        if self.playwright:
            await self.playwright.stop()

        print(f"Browser session {self.session_id} closed")


class GeminiComputerUse:
    """Handles Gemini 2.5 Computer Use API integration for vision-based browser control."""
    
    def __init__(self, api_key: str, model: str = "gemini-2.5-pro"):
        """
        Initialize Gemini Computer Use client.

        Args:
            api_key: Google AI API key
            model: Gemini model to use
        """
        self.api_key = api_key
        self.model = model
        
        # Configure the API
        genai.configure(api_key=api_key)
        
        # Initialize the model with Computer Use tool
        self.model_instance = genai.GenerativeModel(
            model_name=model,
            tools=[{"name": "computer_use"}]
        )
        
        print(f"Gemini Computer Use initialized with model: {model}")
    
    async def analyze_and_act(self, 
                            screenshot_path: str, 
                            goal: str,
                            context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Analyze screenshot with Gemini and get recommended actions.

        Args:
            screenshot_path: Path to screenshot image
            goal: What the AI should try to accomplish
            context: Additional context about the current state

        Returns:
            Dictionary with recommended actions
        """
        try:
            # Read and encode screenshot
            with open(screenshot_path, 'rb') as image_file:
                image_data = image_file.read()
            
            # Convert to base64 for API
            image_base64 = base64.b64encode(image_data).decode('utf-8')
            
            # Prepare prompt with context
            prompt = f"""
            Analyze this browser screenshot and provide specific actions to accomplish: {goal}
            
            Current context: {context or 'No additional context provided'}
            
            Please respond with a JSON object containing:
            - action_type: one of ['click', 'type', 'scroll', 'navigate', 'wait', 'screenshot']
            - target: description of what to interact with (for click/type)
            - text: text to type (for type action)
            - url: URL to navigate to (for navigate action)
            - coordinates: [x, y] array for click actions (e.g., [100, 200])
            - scroll_direction: 'up', 'down', 'left', 'right' (for scroll)
            - wait_time: seconds to wait (for wait action)
            - reasoning: explanation of why this action is recommended
            - confidence: 0.0 to 1.0 confidence in this action
            
            IMPORTANT: For click actions, provide coordinates as a two-element array [x, y] where x and y are numbers.
            
            If no clear action is possible, set action_type to 'screenshot' to take another view.
            """
            
            # Send to Gemini API with Computer Use tool
            response = self.model_instance.generate_content([
                prompt,
                {
                    "mime_type": "image/png",
                    "data": image_base64
                }
            ])
            
            # Parse response - focus on text responses
            response_text = ""
            
            if hasattr(response, 'candidates') and response.candidates:
                candidate = response.candidates[0]
                
                # Check if it's a function call response and handle it
                if hasattr(candidate, 'content') and candidate.content.parts:
                    part = candidate.content.parts[0]
                    
                    if hasattr(part, 'function_call') and part.function_call:
                        # Handle function call response by converting to text
                        function_call = part.function_call
                        print(f"Gemini made function call: {function_call.name}")
                        
                        # For Computer Use, treat function calls as requests for more analysis
                        action = {
                            "action_type": "screenshot",
                            "reasoning": f"Function call {function_call.name} - taking another screenshot for analysis",
                            "confidence": 0.8
                        }
                        
                        return action
                    elif hasattr(part, 'text') and part.text:
                        # Handle text response
                        response_text = part.text.strip()
                    else:
                        response_text = ""
                else:
                    response_text = ""
            else:
                response_text = response.text.strip() if hasattr(response, 'text') else ""
            
            # Try to extract JSON from response text
            if response_text:
                if "```json" in response_text:
                    json_start = response_text.find("```json") + 7
                    json_end = response_text.find("```", json_start)
                    json_text = response_text[json_start:json_end].strip()
                elif "{" in response_text and "}" in response_text:
                    json_start = response_text.find("{")
                    json_end = response_text.rfind("}") + 1
                    json_text = response_text[json_start:json_end]
                else:
                    # Fallback: create a basic response
                    json_text = '{"action_type": "screenshot", "reasoning": "Could not parse response", "confidence": 0.1}'
                
                action = json.loads(json_text)
            else:
                # No text response, create fallback
                action = {
                    "action_type": "screenshot",
                    "reasoning": "No response received from Gemini",
                    "confidence": 0.1
                }
            
            print(f"Gemini recommended action: {action['action_type']} - {action.get('reasoning', 'No reasoning provided')}")
            
            return action

        except Exception as e:
            print(f"Error analyzing screenshot with Gemini: {e}")
        return {
                "action_type": "screenshot",
                "reasoning": f"Error occurred: {str(e)}",
                "confidence": 0.0
            }
    
    async def execute_action(self, action: Dict[str, Any], page: Page) -> bool:
        """
        Execute the recommended action on the page.
        
        Args:
            action: Action dictionary from analyze_and_act
            page: Playwright page object
            
        Returns:
            True if action was executed successfully
        """
        try:
            action_type = action.get("action_type", "screenshot")
            
            if action_type == "click":
                target = action.get("target", "")
                coordinates = action.get("coordinates")
                
                if coordinates:
                    # Click at specific coordinates using page.mouse.click
                    try:
                        x, y = int(coordinates[0]), int(coordinates[1])
                        # Validate coordinates are within reasonable bounds
                        if x < 0 or y < 0 or x > 2000 or y > 2000:
                            print(f"Coordinates out of bounds: ({x}, {y})")
                            return False
                        await page.mouse.click(x, y)
                        print(f"Clicked at coordinates ({x}, {y})")
                    except (ValueError, IndexError, TypeError) as e:
                        print(f"Invalid coordinates format: {coordinates}, error: {e}")
                        return False
                elif target:
                    # Try to find element by text or selector
                    try:
                        await page.click(f"text={target}")
                    except Exception:
                        await page.click(target)
                else:
                    print("No click target specified")
                    return False
                    
            elif action_type == "type":
                text = action.get("text", "")
                target = action.get("target", "")
                
                if target:
                    try:
                        await page.fill(f"text={target}", text)
                    except Exception:
                        await page.fill(target, text)
                else:
                    # Type into focused element
                    await page.keyboard.type(text)
                    
            elif action_type == "scroll":
                direction = action.get("scroll_direction", "down")
                if direction == "down":
                    await page.keyboard.press("PageDown")
                elif direction == "up":
                    await page.keyboard.press("PageUp")
                elif direction == "left":
                    await page.keyboard.press("ArrowLeft")
                elif direction == "right":
                    await page.keyboard.press("ArrowRight")
                    
            elif action_type == "navigate":
                url = action.get("url", "")
                if url:
                    await page.goto(url)
                    
            elif action_type == "wait":
                wait_time = action.get("wait_time", 1)
                await asyncio.sleep(wait_time)
                
            elif action_type == "screenshot":
                # This is handled by the session manager
                pass
                
            elif action_type == "function_call":
                # Handle function call from Gemini
                function_name = action.get("function_name", "")
                function_args = action.get("function_args", {})
                print(f"Executing function call: {function_name} with args: {function_args}")
                
                # For now, treat function calls as general actions
                # In a more advanced implementation, you could map specific functions
                # to specific browser actions
                if function_name == "computer_use":
                    print("Computer Use function called - taking screenshot for further analysis")
                    return True
                else:
                    print(f"Unknown function: {function_name}")
                    return False
                
            else:
                print(f"Unknown action type: {action_type}")
                return False
            
            print(f"Executed action: {action_type}")
            return True
            
        except Exception as e:
            print(f"Error executing action {action_type}: {e}")
            return False


class ParallelSessionManager:
    """Manages multiple browser sessions running in parallel."""
    
    def __init__(self, 
                 num_sessions: int = 3,
                 headless: bool = True,
                 record_video: bool = False,
                 video_dir: str = "gemini_snapshots"):
        """
        Initialize parallel session manager.
        
        Args:
            num_sessions: Number of parallel sessions to run
            headless: Run browsers in headless mode
            record_video: Enable video recording
            video_dir: Directory for recordings
        """
        self.num_sessions = num_sessions
        self.headless = headless
        self.record_video = record_video
        self.video_dir = video_dir
        self.sessions: List[BrowserSession] = []
        self.results: List[Dict[str, Any]] = []
    
    async def create_sessions(self) -> List[BrowserSession]:
        """Create and start all browser sessions."""
        self.sessions = []
        
        for i in range(self.num_sessions):
            session = BrowserSession(
                headless=self.headless,
                record_video=self.record_video,
                video_dir=self.video_dir,
                session_id=f"parallel_session_{i+1}"
            )
            await session.start()
            self.sessions.append(session)
        
        print(f"Created {len(self.sessions)} parallel sessions")
        return self.sessions
    
    async def run_parallel_task(self, 
                               task_config: Dict[str, Any],
                               gemini: GeminiComputerUse) -> List[Dict[str, Any]]:
        """
        Run a task across all parallel sessions.
        
        Args:
            task_config: Configuration for the task
            gemini: Gemini Computer Use instance
            
        Returns:
            List of results from each session
        """
        if not self.sessions:
            await self.create_sessions()
        
        # Define the task function
        async def run_single_task(session: BrowserSession, task_id: int):
            try:
                # Navigate to starting URL
                start_url = task_config.get("start_url", "https://example.com")
                await session.navigate(start_url)
                
                # Take initial screenshot
                screenshot_path = await session.take_screenshot("initial")
                
                # Get goal from task config
                goal = task_config.get("goal", "Analyze the page")
                
                # Analyze with Gemini
                action = await gemini.analyze_and_act(
                    screenshot_path, 
                    goal,
                    {"task_id": task_id, "session_id": session.session_id}
                )
                
                # Execute action
                success = await gemini.execute_action(action, session.page)
                
                # Take final screenshot
                final_screenshot = await session.take_screenshot("final")
                
                return {
                    "session_id": session.session_id,
                    "task_id": task_id,
                    "success": success,
                    "action_taken": action,
                    "initial_screenshot": screenshot_path,
                    "final_screenshot": final_screenshot,
                    "page_content": await session.get_page_content()
                }
                
            except Exception as e:
                return {
                    "session_id": session.session_id,
                    "task_id": task_id,
                    "success": False,
                    "error": str(e),
                    "action_taken": None
                }
        
        # Run tasks in parallel
        tasks = [run_single_task(session, i) for i, session in enumerate(self.sessions)]
        self.results = await asyncio.gather(*tasks, return_exceptions=True)
        
        print(f"Completed {len(self.results)} parallel tasks")
        return self.results
    
    async def close_all_sessions(self):
        """Close all browser sessions."""
        for session in self.sessions:
            await session.close()
        self.sessions = []
        print("All parallel sessions closed")


# Example usage and helper functions
async def example_single_session(example_url: str = "https://reflect.app"):
    """Example of using a single browser session with Gemini control."""
    import os
    
    # Check for API key
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("ERROR: GEMINI_API_KEY environment variable not set!")
        print("Please set it with: export GEMINI_API_KEY='your_api_key_here'")
        print("You can get an API key from: https://aistudio.google.com/app/apikey")
        return
    
    # Initialize session
    session = BrowserSession(
        headless=True,
        record_video=True,
        screenshot_mode="auto"
    )
    
    # Initialize Gemini
    gemini = GeminiComputerUse(api_key=api_key)
    
    try:
        # Start session
        await session.start()
        
        # Navigate to a website
        await session.navigate(example_url)
        
        # Take screenshot and analyze with Gemini
        screenshot_path = await session.take_screenshot("analysis")
        action = await gemini.analyze_and_act(
            screenshot_path, 
            "Find and click on any links or buttons on this page"
        )
        
        # Execute the recommended action
        success = await gemini.execute_action(action, session.page)
        
        if success:
            print("Action executed successfully!")
            await session.take_screenshot("after_action")
        
    except Exception as e:
        print(f"Error in example: {e}")
    finally:
        # Always close the session
        await session.close()
if __name__ == "__main__":
    # Example usage
    print("Browser Automation with Gemini Computer Use API")
    print("=" * 50)
    
    # Check for API key first
    import os
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("ERROR: GEMINI_API_KEY environment variable not set!")
        print("Please set it with: export GEMINI_API_KEY='your_api_key_here'")
        print("You can get an API key from: https://aistudio.google.com/app/apikey")
        print("\nExample usage:")
        print("export GEMINI_API_KEY='your_key_here'")
        print("python browserAutomation.py")
    else:
        # print(f"Using API key: {api_key[:10]}...")
        print("Running examples...")
        asyncio.run(example_single_session())
        # asyncio.run(example_parallel_sessions())