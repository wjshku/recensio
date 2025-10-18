# Browser Automation with Gemini Computer Use API

This implementation provides AI-driven browser automation using Google's Gemini 2.5 Computer Use API combined with Playwright for browser control.

## Features

- **AI Vision Control**: Uses Gemini's multimodal capabilities to analyze screenshots and recommend actions
- **Parallel Sessions**: Run multiple browser sessions concurrently
- **Configurable Recording**: Screenshots and video recording with timestamp-based naming
- **Headless/Headed Mode**: Choose between visible or headless browser operation
- **Session Management**: Isolated browser contexts with persistent storage options

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
playwright install
```

2. Get a Gemini API key from [Google AI Studio](https://aistudio.google.com/app/apikey)

3. Set your API key:
```bash
export GEMINI_API_KEY="your_api_key_here"
```

## Quick Start

### Single Session Example

```python
import asyncio
from browserAutomation import BrowserSession, GeminiComputerUse

async def main():
    # Create session
    session = BrowserSession(headless=False, record_video=True)
    gemini = GeminiComputerUse(api_key="YOUR_API_KEY")
    
    await session.start()
    await session.navigate("https://example.com")
    
    # Take screenshot and get AI recommendation
    screenshot = await session.take_screenshot("analysis")
    action = await gemini.analyze_and_act(screenshot, "Find and click on any links")
    
    # Execute the action
    await gemini.execute_action(action, session.page)
    
    await session.close()

asyncio.run(main())
```

### Parallel Sessions Example

```python
from browserAutomation import ParallelSessionManager, GeminiComputerUse

async def main():
    manager = ParallelSessionManager(num_sessions=3, headless=False)
    gemini = GeminiComputerUse(api_key="YOUR_API_KEY")
    
    task_config = {
        "start_url": "https://example.com",
        "goal": "Find interactive elements and click on them"
    }
    
    results = await manager.run_parallel_task(task_config, gemini)
    await manager.close_all_sessions()

asyncio.run(main())
```

## Running the Demo

```bash
python example_usage.py
```

This will run three demo scenarios:
1. Single session with basic interaction
2. Parallel sessions with different tasks
3. Review scraping example

## Configuration Options

### BrowserSession Parameters

- `headless` (bool): Run browser without UI (default: True)
- `record_video` (bool): Enable video recording (default: False)
- `screenshot_mode` (str): "auto" for key moments, "manual" for on-demand
- `video_dir` (str): Directory for recordings (default: "gemini_snapshots/")
- `user_data_dir` (str): Persistent session storage (optional)

### GeminiComputerUse Parameters

- `api_key` (str): Your Gemini API key
- `model` (str): Gemini model to use (default: "gemini-2.5-computer-use-preview-10-2025")

## Supported Actions

The system can execute these actions based on Gemini's analysis:

- **click**: Click on elements (by text, selector, or coordinates)
- **type**: Type text into form fields
- **scroll**: Scroll in any direction
- **navigate**: Navigate to a new URL
- **wait**: Wait for a specified time
- **screenshot**: Take another screenshot for analysis

## File Structure

```
browserAutomation.py          # Main implementation
example_usage.py             # Demo and usage examples
requirements.txt             # Python dependencies
gemini_snapshots/           # Screenshots and videos (created automatically)
BROWSER_AUTOMATION_README.md # This file
```

## Recording Output

All screenshots and videos are saved to the `gemini_snapshots/` directory with timestamped filenames:

- Screenshots: `session_id_event_timestamp.png`
- Videos: `session_id_timestamp.webm`

## Error Handling

The system includes comprehensive error handling:
- Graceful fallbacks for failed actions
- Session cleanup on errors
- Detailed logging of actions and results

## Use Cases

- **Web Scraping**: AI-driven data extraction from complex websites
- **Form Automation**: Intelligent form filling and submission
- **Testing**: Automated UI testing with AI decision making
- **Review Collection**: Automated review scraping and analysis
- **E-commerce**: Product research and price monitoring

## Troubleshooting

1. **API Key Issues**: Ensure your Gemini API key is valid and has proper permissions
2. **Playwright Installation**: Run `playwright install` after installing requirements
3. **Permission Errors**: Ensure write permissions for the `gemini_snapshots/` directory
4. **Browser Launch Issues**: Try running with `headless=False` to see browser errors

## Advanced Usage

For more complex scenarios, you can:

- Customize the Gemini prompt in `analyze_and_act()` method
- Add custom action types in `execute_action()` method
- Implement session persistence with `user_data_dir`
- Add custom screenshot processing before sending to Gemini

