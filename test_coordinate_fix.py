#!/usr/bin/env python3
"""
Test script to verify coordinate clicking fix works properly.
"""

import asyncio
import os
from browserAutomation import BrowserSession, GeminiComputerUse

async def test_coordinate_clicking():
    """Test coordinate clicking functionality."""
    print("🧪 Testing Coordinate Clicking Fix")
    print("=" * 40)
    
    # Check for API key
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("ERROR: GEMINI_API_KEY environment variable not set!")
        print("Please set it with: export GEMINI_API_KEY='your_api_key_here'")
        return
    
    # Create browser session
    session = BrowserSession()
    gemini = GeminiComputerUse(api_key)
    
    try:
        # Start browser
        print("🚀 Starting browser...")
        await session.start(headless=True)
        await session.navigate("https://devshelter.org")
        
        # Take initial screenshot
        print("📸 Taking screenshot...")
        screenshot_path = await session.take_screenshot()
        print(f"Screenshot saved: {screenshot_path}")
        
        # Test coordinate clicking with valid coordinates
        print("\n🎯 Testing coordinate clicking...")
        
        # Test 1: Valid coordinates
        test_action = {
            "action_type": "click",
            "coordinates": [100, 200],
            "reasoning": "Test click at valid coordinates",
            "confidence": 0.9
        }
        
        success = await session.execute_action(test_action)
        print(f"Valid coordinates test: {'✅ PASS' if success else '❌ FAIL'}")
        
        # Test 2: Invalid coordinates (out of bounds)
        test_action_invalid = {
            "action_type": "click",
            "coordinates": [3000, 3000],
            "reasoning": "Test click at invalid coordinates",
            "confidence": 0.9
        }
        
        success = await session.execute_action(test_action_invalid)
        print(f"Out of bounds test: {'✅ PASS (correctly rejected)' if not success else '❌ FAIL (should have been rejected)'}")
        
        # Test 3: Invalid format
        test_action_format = {
            "action_type": "click",
            "coordinates": "invalid_format",
            "reasoning": "Test click with invalid format",
            "confidence": 0.9
        }
        
        success = await session.execute_action(test_action_format)
        print(f"Invalid format test: {'✅ PASS (correctly rejected)' if not success else '❌ FAIL (should have been rejected)'}")
        
        # Test 4: Missing coordinates
        test_action_missing = {
            "action_type": "click",
            "target": "some button",
            "reasoning": "Test click without coordinates",
            "confidence": 0.9
        }
        
        success = await session.execute_action(test_action_missing)
        print(f"Missing coordinates test: {'✅ PASS' if success else '❌ FAIL'}")
        
        print("\n🎉 Coordinate clicking tests completed!")
        
    except Exception as e:
        print(f"❌ Error during test: {e}")
    finally:
        # Clean up
        await session.close()
        print("🔚 Browser session closed")

if __name__ == "__main__":
    asyncio.run(test_coordinate_clicking())

