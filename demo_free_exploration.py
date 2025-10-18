#!/usr/bin/env python3
"""
Demo script showing how the AI agent performs free exploration of websites.
"""

import asyncio
import os
from userReviewGeneration import UserProfile, UserAgent, ReviewGenerator, create_mock_user_profile

async def demo_free_exploration():
    """Demonstrate free exploration vs goal-driven exploration."""
    print("🤖 AI Agent Free Exploration Demo")
    print("=" * 50)
    
    # Check for API key
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("ERROR: GEMINI_API_KEY environment variable not set!")
        print("Please set it with: export GEMINI_API_KEY='your_api_key_here'")
        return
    
    # Create a mock user profile
    user_profile = create_mock_user_profile()
    print(f"👤 Created user: {user_profile.id}")
    print(f"   Demographics: {user_profile.demographics}")
    print(f"   Browsing style: {user_profile.browsing_behavior['browsing_style']}")
    print(f"   Tech savvy: {user_profile.psychographics['tech_savvy']}")
    print()
    
    # Test website
    website_url = "https://devshelter.org"
    print(f"🌐 Testing website: {website_url}")
    print()
    
    # Create user agent
    user_agent = UserAgent(user_profile, api_key)
    
    try:
        # Start browser session
        print("🚀 Starting browser session...")
        await user_agent.start_session(headless=True, record_video=True)
        
        # Demo 1: Free Exploration
        print("\n📖 DEMO 1: FREE EXPLORATION")
        print("-" * 30)
        print("The AI agent will explore the website naturally, like a curious user")
        print("who wants to discover what the site has to offer.")
        print()
        
        session_data_free = await user_agent.explore_website(
            website_url, 
            exploration_mode="free", 
            max_interactions=10
        )
        
        print(f"\n✅ Free exploration completed!")
        print(f"   Pages visited: {len(session_data_free['pages_visited'])}")
        print(f"   Interactions: {sum(session_data_free['key_interactions'].values())}")
        print(f"   Duration: {session_data_free['session_duration']:.1f} seconds")
        print(f"   Success rate: {session_data_free['success_rate']:.2f}")
        
        # Demo 2: Goal-Driven Exploration (for comparison)
        print("\n🎯 DEMO 2: GOAL-DRIVEN EXPLORATION")
        print("-" * 30)
        print("The AI agent will explore with a specific goal in mind.")
        print()
        
        session_data_goal = await user_agent.explore_website(
            website_url, 
            exploration_mode="goal_driven", 
            max_interactions=8
        )
        
        print(f"\n✅ Goal-driven exploration completed!")
        print(f"   Pages visited: {len(session_data_goal['pages_visited'])}")
        print(f"   Interactions: {sum(session_data_goal['key_interactions'].values())}")
        print(f"   Duration: {session_data_goal['session_duration']:.1f} seconds")
        print(f"   Success rate: {session_data_goal['success_rate']:.2f}")
        
        # Compare the two approaches
        print("\n📊 COMPARISON")
        print("-" * 20)
        print(f"Free exploration:")
        print(f"  - More pages visited: {len(session_data_free['pages_visited'])} vs {len(session_data_goal['pages_visited'])}")
        print(f"  - More interactions: {sum(session_data_free['key_interactions'].values())} vs {sum(session_data_goal['key_interactions'].values())}")
        print(f"  - Longer duration: {session_data_free['session_duration']:.1f}s vs {session_data_goal['session_duration']:.1f}s")
        print(f"  - Different success rate: {session_data_free['success_rate']:.2f} vs {session_data_goal['success_rate']:.2f}")
        
        # Show action breakdown
        print(f"\n🔍 ACTION BREAKDOWN (Free Exploration):")
        for action_type, count in session_data_free['key_interactions'].items():
            print(f"   {action_type}: {count}")
        
        print(f"\n🔍 ACTION BREAKDOWN (Goal-Driven):")
        for action_type, count in session_data_goal['key_interactions'].items():
            print(f"   {action_type}: {count}")
        
    except Exception as e:
        print(f"❌ Error during demo: {e}")
    finally:
        # Always close the session
        await user_agent.close_session()
        print("\n🔚 Browser session closed")

if __name__ == "__main__":
    asyncio.run(demo_free_exploration())

