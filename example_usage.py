#!/usr/bin/env python3
"""
Example usage of the Browser Automation with Gemini Computer Use API.

This file demonstrates how to use the browserAutomation.py module
for AI-driven browser control using Gemini's vision capabilities.
"""

import asyncio
import os
from browserAutomation import BrowserSession, GeminiComputerUse, ParallelSessionManager


async def demo_single_session():
    """Demonstrate single browser session with Gemini control."""
    print("=== Single Session Demo ===")
    
    # Initialize session (set headless=False to see the browser)
    session = BrowserSession(
        headless=False,  # Set to True for headless mode
        record_video=True,
        screenshot_mode="auto"
    )
    
    # Initialize Gemini (replace with your actual API key)
    # You can get an API key from: https://aistudio.google.com/app/apikey
    api_key = os.getenv("GEMINI_API_KEY", "YOUR_GEMINI_API_KEY")
    if api_key == "YOUR_GEMINI_API_KEY":
        print("Please set your GEMINI_API_KEY environment variable or update the code")
        return
    
    gemini = GeminiComputerUse(api_key=api_key)
    
    try:
        # Start session
        await session.start()
        
        # Navigate to a website
        print("Navigating to example.com...")
        await session.navigate("https://example.com")
        
        # Take screenshot and analyze with Gemini
        print("Taking screenshot and analyzing with Gemini...")
        screenshot_path = await session.take_screenshot("analysis")
        
        action = await gemini.analyze_and_act(
            screenshot_path, 
            "Look for any clickable elements or links on this page and click on one"
        )
        
        print(f"Gemini recommended: {action['action_type']} - {action.get('reasoning', 'No reasoning')}")
        
        # Execute the recommended action
        if action['action_type'] != 'screenshot':
            print("Executing recommended action...")
            success = await gemini.execute_action(action, session.page)
            
            if success:
                print("Action executed successfully!")
                await session.take_screenshot("after_action")
            else:
                print("Action failed to execute")
        else:
            print("Gemini wants to take another screenshot for better analysis")
        
    except Exception as e:
        print(f"Error in demo: {e}")
    finally:
        # Always close the session
        await session.close()
        print("Session closed")


async def demo_parallel_sessions():
    """Demonstrate parallel browser sessions."""
    print("\n=== Parallel Sessions Demo ===")
    
    # Initialize parallel manager
    manager = ParallelSessionManager(
        num_sessions=2,  # Run 2 parallel sessions
        headless=False,  # Set to True for headless mode
        record_video=True
    )
    
    # Initialize Gemini
    api_key = os.getenv("GEMINI_API_KEY", "YOUR_GEMINI_API_KEY")
    if api_key == "YOUR_GEMINI_API_KEY":
        print("Please set your GEMINI_API_KEY environment variable or update the code")
        return
    
    gemini = GeminiComputerUse(api_key=api_key)
    
    try:
        # Define different tasks for each session
        task_configs = [
            {
                "start_url": "https://httpbin.org/forms/post",
                "goal": "Find the form and fill out the name field with 'Test User'"
            },
            {
                "start_url": "https://example.com",
                "goal": "Look for any links and click on one if available"
            }
        ]
        
        # Run tasks in parallel
        print("Running parallel tasks...")
        results = []
        
        for i, task_config in enumerate(task_configs):
            result = await manager.run_parallel_task(task_config, gemini)
            results.extend(result)
        
        # Print results
        print("\nResults:")
        for result in results:
            print(f"Session {result['session_id']}: {'Success' if result['success'] else 'Failed'}")
            if result.get('action_taken'):
                print(f"  Action: {result['action_taken']['action_type']}")
                print(f"  Reasoning: {result['action_taken'].get('reasoning', 'N/A')}")
            if result.get('error'):
                print(f"  Error: {result['error']}")
        
    except Exception as e:
        print(f"Error in parallel demo: {e}")
    finally:
        # Close all sessions
        await manager.close_all_sessions()
        print("All parallel sessions closed")


async def demo_review_scraping():
    """Demonstrate using the automation for review scraping."""
    print("\n=== Review Scraping Demo ===")
    
    session = BrowserSession(
        headless=False,
        record_video=True,
        screenshot_mode="auto"
    )
    
    api_key = os.getenv("GEMINI_API_KEY", "YOUR_GEMINI_API_KEY")
    if api_key == "YOUR_GEMINI_API_KEY":
        print("Please set your GEMINI_API_KEY environment variable or update the code")
        return
    
    gemini = GeminiComputerUse(api_key=api_key)
    
    try:
        await session.start()
        
        # Navigate to a review site
        print("Navigating to a review site...")
        await session.navigate("https://www.yelp.com/biz/coffee-shop-san-francisco")
        
        # Analyze the page for reviews
        screenshot_path = await session.take_screenshot("review_analysis")
        
        action = await gemini.analyze_and_act(
            screenshot_path,
            "Find and click on reviews or ratings section to see customer reviews"
        )
        
        print(f"Gemini recommended: {action['action_type']}")
        
        if action['action_type'] != 'screenshot':
            success = await gemini.execute_action(action, session.page)
            if success:
                print("Navigated to reviews section")
                await session.take_screenshot("reviews_found")
                
                # Try to scroll down to see more reviews
                scroll_action = {
                    "action_type": "scroll",
                    "scroll_direction": "down",
                    "reasoning": "Scroll down to see more reviews"
                }
                await gemini.execute_action(scroll_action, session.page)
                await session.take_screenshot("scrolled_reviews")
        
    except Exception as e:
        print(f"Error in review scraping demo: {e}")
    finally:
        await session.close()


async def main():
    """Run all demos."""
    print("Browser Automation with Gemini Computer Use API - Demo")
    print("=" * 60)
    
    # Check if API key is set
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("WARNING: GEMINI_API_KEY environment variable not set!")
        print("Please set it with: export GEMINI_API_KEY='your_api_key_here'")
        print("You can get an API key from: https://aistudio.google.com/app/apikey")
        print()
    
    # Run demos
    await demo_single_session()
    await demo_parallel_sessions()
    await demo_review_scraping()
    
    print("\nDemo completed! Check the 'gemini_snapshots' folder for screenshots and videos.")


if __name__ == "__main__":
    # Run the demo
    asyncio.run(main())
