# User Review Generation
# Each user is a separate browser session powered by Gemini Computer Use Agent
# Agents give feedbacks based on interactions with the website

import random
import asyncio
import os
import json
from datetime import datetime
from typing import Dict, List, Any, Optional
from browserAutomation import BrowserSession, GeminiComputerUse, ParallelSessionManager


class UserProfile:
    """Represents a mock user profile with demographics, psychographics, and goals."""
    
    def __init__(self, profile_data: Dict[str, Any]):
        self.id = profile_data["id"]
        self.demographics = profile_data["demographics"]
        self.psychographics = profile_data["psychographics"]
        self.goal_context = profile_data["goal_context"]
        self.browsing_behavior = profile_data["browsing_behavior"]


class UserAgent:
    """A Gemini-powered user agent that simulates real user behavior."""
    
    def __init__(self, profile: UserProfile, gemini_api_key: str):
        self.profile = profile
        self.gemini = GeminiComputerUse(api_key=gemini_api_key)
        self.session = None
        self.action_log = []
        self.session_start_time = None
        self.pages_visited = []
        self.screenshots_taken = []
        
    async def start_session(self, headless: bool = True, record_video: bool = True):
        """Start a browser session for this user agent."""
        self.session = BrowserSession(
            headless=headless,
            record_video=record_video,
            screenshot_mode="auto",
            session_id=f"user_{self.profile.id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        )
        await self.session.start()
        self.session_start_time = datetime.now()
        self._log_action("session_start", {"timestamp": self.session_start_time.isoformat()})
        
    async def explore_website(self, url: str, exploration_mode: str = "free", max_interactions: int = 15) -> Dict[str, Any]:
        """
        Simulate user exploring a website with AI-driven interactions.
        
        Args:
            url: Website to explore
            exploration_mode: "free" for open exploration, "goal_driven" for specific goal
            max_interactions: Maximum number of interactions to perform
        """
        print(f"User {self.profile.id} starting {exploration_mode} exploration of {url}")
        
        # Navigate to the website
        await self.session.navigate(url)
        self.pages_visited.append(url)
        
        # Take initial screenshot
        initial_screenshot = await self.session.take_screenshot("initial_view")
        self.screenshots_taken.append(initial_screenshot)
        
        # Generate exploration strategy based on mode
        if exploration_mode == "free":
            exploration_goal = self._generate_free_exploration_goal()
            print(f"Free exploration goal: {exploration_goal}")
        else:
            exploration_goal = self._generate_user_goal()
            print(f"Goal-driven exploration: {exploration_goal}")
        
        # Simulate user interactions
        interactions = 0
        current_url = url
        exploration_phases = ["initial_discovery", "deep_dive", "final_exploration"]
        current_phase = 0
        
        while interactions < max_interactions:
            try:
                # Take screenshot for analysis
                screenshot = await self.session.take_screenshot(f"interaction_{interactions}")
                self.screenshots_taken.append(screenshot)
                
                # Create dynamic context based on exploration phase
                context = self._create_exploration_context(interactions, current_url, current_phase, exploration_mode)
                
                # Generate phase-specific goal
                phase_goal = self._generate_phase_goal(exploration_goal, current_phase, interactions)
                
                # Analyze with Gemini using dynamic context
                action = await self.gemini.analyze_and_act(
                    screenshot, 
                    phase_goal,
                    context
                )
                
                # Execute the action
                success = await self.gemini.execute_action(action, self.session.page)
                
                # Log the action with phase information
                self._log_action(
                    action["action_type"], 
                    {
                        "target": action.get("target", ""),
                        "success": success,
                        "reasoning": action.get("reasoning", ""),
                        "confidence": action.get("confidence", 0.0),
                        "phase": exploration_phases[current_phase],
                        "timestamp": datetime.now().isoformat()
                    }
                )
                
                # Update current URL if navigation occurred
                if action["action_type"] == "navigate":
                    current_url = self.session.page.url
                    if current_url not in self.pages_visited:
                        self.pages_visited.append(current_url)
                
                # Add realistic delay between actions
                delay = self._calculate_realistic_delay(interactions, current_phase)
                await asyncio.sleep(delay)
                
                interactions += 1
                
                # Progress through exploration phases
                if interactions > 5 and current_phase == 0:
                    current_phase = 1  # Move to deep dive
                    print(f"  → Moving to deep dive phase")
                elif interactions > 10 and current_phase == 1:
                    current_phase = 2  # Move to final exploration
                    print(f"  → Moving to final exploration phase")
                
                # Check if user would naturally end session
                if self._should_end_session(interactions, current_phase):
                    break
                    
            except Exception as e:
                print(f"Error during interaction {interactions}: {e}")
                self._log_action("error", {"error": str(e), "timestamp": datetime.now().isoformat()})
                break
        
        # Take final screenshot
        final_screenshot = await self.session.take_screenshot("final_view")
        self.screenshots_taken.append(final_screenshot)
        
        # Generate session summary
        session_data = self._generate_session_data()
        print(f"User {self.profile.id} completed {exploration_mode} exploration with {interactions} interactions")
        
        return session_data
    
    def _generate_free_exploration_goal(self) -> str:
        """Generate a free exploration goal that encourages natural browsing."""
        browsing_style = self.profile.browsing_behavior["browsing_style"]
        tech_savvy = self.profile.psychographics["tech_savvy"]
        
        # Free exploration goals that encourage natural discovery
        exploration_goals = [
            "Explore this website naturally and see what catches my interest",
            "Browse around and discover what this site has to offer",
            "Look around and see what features and content are available",
            "Navigate through the site to understand its purpose and functionality",
            "Check out different sections and see what's interesting",
            "Explore the website to get a feel for its design and usability"
        ]
        
        # Add tech-savvy specific exploration goals
        if tech_savvy in ["Advanced", "Expert"]:
            advanced_goals = [
                "Explore the website's features and functionality in detail",
                "Navigate through different sections to understand the site's architecture",
                "Test the website's usability and discover its capabilities",
                "Browse the site to evaluate its design and user experience"
            ]
            exploration_goals.extend(advanced_goals)
        
        return random.choice(exploration_goals)
    
    def _generate_user_goal(self) -> str:
        """Generate a realistic user goal based on profile."""
        primary_goal = self.profile.goal_context["primary_goal"]
        tech_savvy = self.profile.psychographics["tech_savvy"]
        
        # Adjust goal complexity based on tech savviness
        if tech_savvy in ["Advanced", "Expert"]:
            complex_goals = [
                f"Find detailed information about {primary_goal}",
                f"Compare different options for {primary_goal}",
                f"Look for advanced features related to {primary_goal}",
                f"Navigate through multiple sections to understand {primary_goal}"
            ]
            return random.choice(complex_goals)
        else:
            simple_goals = [
                f"Learn about {primary_goal}",
                f"Find basic information on {primary_goal}",
                f"Look for {primary_goal}",
                f"See what's available for {primary_goal}"
            ]
            return random.choice(simple_goals)
    
    def _create_exploration_context(self, interactions: int, current_url: str, phase: int, mode: str) -> Dict[str, Any]:
        """Create dynamic context for exploration based on current phase."""
        phases = ["initial_discovery", "deep_dive", "final_exploration"]
        current_phase = phases[phase]
        
        context = {
            "user_profile": {
                "tech_savvy": self.profile.psychographics["tech_savvy"],
                "browsing_style": self.profile.browsing_behavior["browsing_style"],
                "trust_level": self.profile.psychographics["trust_level"]
            },
            "session_context": {
                "interactions_count": interactions,
                "current_url": current_url,
                "pages_visited": len(self.pages_visited),
                "current_phase": current_phase,
                "exploration_mode": mode
            },
            "exploration_guidance": self._get_phase_guidance(current_phase, mode)
        }
        
        return context
    
    def _get_phase_guidance(self, phase: str, mode: str) -> str:
        """Get guidance for the current exploration phase."""
        if mode == "free":
            guidance = {
                "initial_discovery": "Look around and get familiar with the website. Click on interesting elements, explore the main navigation, and see what's available.",
                "deep_dive": "Now that you've seen the basics, explore more deeply. Look for specific features, read content, and interact with different sections.",
                "final_exploration": "Wrap up your exploration by checking out any remaining interesting areas and getting a complete picture of the site."
            }
        else:
            guidance = {
                "initial_discovery": "Start by looking for information related to your specific goal. Explore the main areas that might contain what you're looking for.",
                "deep_dive": "Focus on finding detailed information about your goal. Look in specific sections and interact with relevant features.",
                "final_exploration": "Make sure you've found everything you need related to your goal and explore any remaining relevant areas."
            }
        
        return guidance.get(phase, "Continue exploring the website naturally.")
    
    def _generate_phase_goal(self, base_goal: str, phase: int, interactions: int) -> str:
        """Generate a specific goal for the current exploration phase."""
        phases = ["initial_discovery", "deep_dive", "final_exploration"]
        current_phase = phases[phase]
        
        if current_phase == "initial_discovery":
            return f"Start by getting familiar with this website. {base_goal} Begin by looking at the main page and navigation."
        elif current_phase == "deep_dive":
            return f"Now explore more deeply. {base_goal} Look for specific features, content, and functionality that interest you."
        else:  # final_exploration
            return f"Complete your exploration. {base_goal} Check out any remaining areas and get a complete understanding of the site."
    
    def _calculate_realistic_delay(self, interactions: int, phase: int) -> float:
        """Calculate realistic delay between actions based on user behavior."""
        browsing_style = self.profile.browsing_behavior["browsing_style"]
        
        # Base delay
        if browsing_style == "Quick":
            base_delay = random.uniform(0.5, 1.5)
        elif browsing_style == "Thorough":
            base_delay = random.uniform(2.0, 4.0)
        else:  # Moderate
            base_delay = random.uniform(1.0, 2.5)
        
        # Add phase-specific variation
        if phase == 0:  # initial_discovery
            base_delay *= 1.2  # Slightly longer as user is learning
        elif phase == 1:  # deep_dive
            base_delay *= 0.8  # Faster as user is focused
        else:  # final_exploration
            base_delay *= 1.1  # Slightly longer as user is wrapping up
        
        return base_delay
    
    def _should_end_session(self, interactions: int, phase: int) -> bool:
        """Determine if user would naturally end the session."""
        browsing_style = self.profile.browsing_behavior["browsing_style"]
        
        # Base interaction limits by browsing style
        if browsing_style == "Quick":
            max_interactions = 6
        elif browsing_style == "Thorough":
            max_interactions = 20
        else:  # Moderate
            max_interactions = 12
        
        # Check if we've exceeded the limit
        if interactions >= max_interactions:
            return True
        
        # Check if we've completed all phases and user seems satisfied
        if phase >= 2 and interactions >= 8:  # Completed final exploration phase
            # Random chance to end based on user satisfaction
            satisfaction_chance = 0.3 if browsing_style == "Quick" else 0.1
            return random.random() < satisfaction_chance
        
        return False
    
    def _log_action(self, action_type: str, details: Dict[str, Any]):
        """Log an action taken by the user."""
        self.action_log.append({
            "type": action_type,
            "details": details,
            "timestamp": datetime.now().isoformat()
        })
    
    def _generate_session_data(self) -> Dict[str, Any]:
        """Generate comprehensive session data for review generation."""
        session_duration = (datetime.now() - self.session_start_time).total_seconds()
        
        # Count different types of interactions
        interaction_counts = {}
        for action in self.action_log:
            action_type = action["type"]
            if action_type not in ["session_start", "session_end", "error"]:
                interaction_counts[action_type] = interaction_counts.get(action_type, 0) + 1
        
        # Calculate success rate
        successful_actions = len([a for a in self.action_log if a.get("details", {}).get("success", False)])
        total_actions = len([a for a in self.action_log if a["type"] not in ["session_start", "session_end"]])
        success_rate = successful_actions / total_actions if total_actions > 0 else 0
        
        return {
            "session_duration": session_duration,
            "pages_visited": self.pages_visited,
            "key_interactions": interaction_counts,
            "action_log": self.action_log,
            "screenshots_taken": self.screenshots_taken,
            "browser_success": success_rate > 0.5,
            "success_rate": success_rate,
            "user_profile": {
                "id": self.profile.id,
                "demographics": self.profile.demographics,
                "psychographics": self.profile.psychographics,
                "goal_context": self.profile.goal_context,
                "browsing_behavior": self.profile.browsing_behavior
            }
        }
    
    async def close_session(self):
        """Close the browser session."""
        if self.session:
            self._log_action("session_end", {"timestamp": datetime.now().isoformat()})
            await self.session.close()


class ReviewGenerator:
    """Generates authentic user reviews based on AI-driven browser sessions."""
    
    def __init__(self, gemini_api_key: str = None):
        self.gemini_api_key = gemini_api_key or os.getenv("GEMINI_API_KEY")
        if not self.gemini_api_key:
            raise ValueError("GEMINI_API_KEY not set. Please set your API key.")
        
        # Review templates and phrases
        self.first_impressions = {
            "positive": [
                "The website looks clean and professional",
                "Great first impression with an intuitive layout",
                "The design immediately caught my attention",
                "I was impressed by how modern the site looks",
                "The homepage clearly communicates the value proposition"
            ],
            "neutral": [
                "The website loads fine but nothing stands out",
                "Standard design that gets the job done",
                "Decent first impression, nothing remarkable",
                "The site looks functional and straightforward"
            ],
            "negative": [
                "The website feels outdated and cluttered",
                "Poor first impression - too busy and confusing",
                "The design looks amateurish",
                "Hard to understand what this site is about at first glance"
            ]
        }
        
        self.task_experience_templates = {
            "successful": [
                "I was able to {goal} without any issues",
                "Found everything I needed quickly and easily",
                "The navigation made it simple to accomplish my goal",
                "Clear information hierarchy helped me find what I wanted"
            ],
            "challenging": [
                "Had some difficulty finding {goal}",
                "Navigation was confusing and I got lost several times",
                "It took longer than expected to find the information I needed",
                "Unclear where to go for {goal}"
            ],
            "failed": [
                "Couldn't find how to {goal} at all",
                "Frustrating experience - gave up trying to find what I needed",
                "Poor user experience made it impossible to complete my task"
            ]
        }
        
        self.likes_dislikes = {
            "design_likes": [
                "Clean, modern design",
                "Intuitive navigation",
                "Good use of white space",
                "Professional color scheme",
                "Responsive layout",
                "Clear typography"
            ],
            "design_dislikes": [
                "Cluttered layout",
                "Poor color choices",
                "Hard to read text",
                "Inconsistent design",
                "Too many pop-ups",
                "Slow loading elements"
            ],
            "functionality_likes": [
                "Fast loading times",
                "Easy search functionality",
                "Good mobile experience",
                "Clear call-to-actions",
                "Helpful tooltips",
                "Logical information flow"
            ],
            "functionality_dislikes": [
                "Slow page loads",
                "Broken links",
                "Poor search results",
                "Mobile usability issues",
                "Confusing forms",
                "Missing information"
            ]
        }
        
        self.suggestions = [
            "Add a search bar to the homepage",
            "Improve mobile responsiveness",
            "Simplify the navigation menu",
            "Add more customer testimonials",
            "Include a live chat feature",
            "Create a FAQ section",
            "Add breadcrumb navigation",
            "Improve loading speeds",
            "Add more visual elements",
            "Simplify the signup process"
        ]
    
    async def generate_review_with_ai_session(self, profile: UserProfile, url: str) -> Dict[str, Any]:
        """Generate a review by having an AI agent actually browse the website."""
        print(f"Generating review for user {profile.id} by browsing {url}")
        
        # Create user agent
        user_agent = UserAgent(profile, self.gemini_api_key)
        
        try:
            # Start browser session
            await user_agent.start_session(headless=True, record_video=True)
            
            # Simulate user exploration with free exploration mode
            session_data = await user_agent.explore_website(url, exploration_mode="free", max_interactions=15)
            
            # Generate review based on real session data
            review = self._generate_review_from_session_data(profile, session_data)
            
            return review
            
        finally:
            # Always close the session
            await user_agent.close_session()
    
    def _generate_review_from_session_data(self, profile: UserProfile, session_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate review based on actual session data."""
        # Analyze session quality
        session_quality = self._analyze_session_quality(session_data)
        
        # Generate review components
        review = {
            "profile_id": profile.id,
            "user_demographics": profile.demographics,
            "session_summary": {
                "duration_seconds": session_data["session_duration"],
                "pages_visited": len(session_data["pages_visited"]),
                "interactions_count": sum(session_data["key_interactions"].values()),
                "success_rate": session_data["success_rate"]
            },
            "first_impression": self._generate_first_impression(session_quality),
            "task_experience": self._generate_task_experience(profile, session_data, session_quality),
            "likes_dislikes": self._generate_likes_dislikes(session_quality),
            "emotion_trust_signal": self._generate_emotion_trust(profile, session_quality),
            "suggested_improvements": self._generate_suggestions(session_quality),
            "ratings": self._generate_ratings(session_quality),
            "ai_insights": self._generate_ai_insights(session_data),
            "screenshots": session_data["screenshots_taken"],
            "generated_at": datetime.now().isoformat()
        }
        
        return review
    
    def _analyze_session_quality(self, session_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze session quality based on real browser data."""
        duration = session_data["session_duration"]
        interactions = session_data["key_interactions"]
        pages_visited = len(session_data["pages_visited"])
        success_rate = session_data["success_rate"]
        
        # Calculate quality scores
        usability_score = min(1.0, (sum(interactions.values()) / 10) * success_rate)
        engagement_score = min(1.0, duration / 60)  # Normalize to 1 minute
        trust_score = success_rate  # Higher success rate = more trust
        
        overall_quality = (usability_score + engagement_score + trust_score) / 3
        
        return {
            "usability_score": usability_score,
            "engagement_score": engagement_score,
            "trust_score": trust_score,
            "overall_quality": overall_quality,
            "session_metrics": {
                "duration": duration,
                "interactions": sum(interactions.values()),
                "pages_visited": pages_visited,
                "success_rate": success_rate
            }
        }
    
    def _generate_first_impression(self, session_quality: Dict[str, Any]) -> str:
        """Generate first impression based on session quality."""
        quality = session_quality["overall_quality"]
        
        if quality >= 0.7:
            return random.choice(self.first_impressions["positive"])
        elif quality >= 0.4:
            return random.choice(self.first_impressions["neutral"])
        else:
            return random.choice(self.first_impressions["negative"])
    
    def _generate_task_experience(self, profile: UserProfile, session_data: Dict[str, Any], session_quality: Dict[str, Any]) -> str:
        """Generate task experience feedback."""
        goal = profile.goal_context["primary_goal"]
        usability = session_quality["usability_score"]
        
        if usability >= 0.7:
            template = random.choice(self.task_experience_templates["successful"])
        elif usability >= 0.4:
            template = random.choice(self.task_experience_templates["challenging"])
        else:
            template = random.choice(self.task_experience_templates["failed"])
        
        return template.format(goal=goal.lower())
    
    def _generate_likes_dislikes(self, session_quality: Dict[str, Any]) -> Dict[str, List[str]]:
        """Generate likes and dislikes based on session quality."""
        quality = session_quality["overall_quality"]
        
        likes = []
        dislikes = []
        
        # Determine how many likes/dislikes to include
        if quality >= 0.7:
            num_likes = random.randint(2, 4)
            num_dislikes = random.randint(0, 2)
        elif quality >= 0.4:
            num_likes = random.randint(1, 3)
            num_dislikes = random.randint(1, 3)
        else:
            num_likes = random.randint(0, 2)
            num_dislikes = random.randint(2, 4)
        
        # Add design feedback
        design_likes_count = min(num_likes // 2 + 1, len(self.likes_dislikes["design_likes"]))
        design_likes = random.sample(self.likes_dislikes["design_likes"], design_likes_count) if design_likes_count > 0 else []
        
        design_dislikes_count = min(num_dislikes // 2 + 1, len(self.likes_dislikes["design_dislikes"]))
        design_dislikes = random.sample(self.likes_dislikes["design_dislikes"], design_dislikes_count) if design_dislikes_count > 0 else []
        
        # Add functionality feedback
        remaining_likes = num_likes - len(design_likes)
        func_likes_count = min(remaining_likes, len(self.likes_dislikes["functionality_likes"]))
        func_likes = random.sample(self.likes_dislikes["functionality_likes"], func_likes_count) if func_likes_count > 0 else []
        
        remaining_dislikes = num_dislikes - len(design_dislikes)
        func_dislikes_count = min(remaining_dislikes, len(self.likes_dislikes["functionality_dislikes"]))
        func_dislikes = random.sample(self.likes_dislikes["functionality_dislikes"], func_dislikes_count) if func_dislikes_count > 0 else []
        
        likes.extend(design_likes + func_likes)
        dislikes.extend(design_dislikes + func_dislikes)
        
        return {
            "likes": likes,
            "dislikes": dislikes
        }
    
    def _generate_emotion_trust(self, profile: UserProfile, session_quality: Dict[str, Any]) -> str:
        """Generate emotion and trust signal."""
        trust_score = session_quality["trust_score"]
        
        if trust_score >= 0.7:
            return "This site feels trustworthy and professional"
        elif trust_score >= 0.4:
            return "The site seems legitimate but not particularly trustworthy"
        else:
            return "Questionable design makes me doubt the legitimacy"
    
    def _generate_suggestions(self, session_quality: Dict[str, Any]) -> List[str]:
        """Generate suggested improvements."""
        quality = session_quality["overall_quality"]
        
        if quality >= 0.7:
            num_suggestions = random.randint(1, 3)
        elif quality >= 0.4:
            num_suggestions = random.randint(2, 4)
        else:
            num_suggestions = random.randint(3, 5)
        
        return random.sample(self.suggestions, min(num_suggestions, len(self.suggestions)))
    
    def _generate_ratings(self, session_quality: Dict[str, Any]) -> Dict[str, int]:
        """Generate numerical ratings across different categories."""
        quality = session_quality["overall_quality"]
        
        # Base ratings on quality score
        base_rating = int(quality * 100)
        
        # Add some variation
        ratings = {
            "overall": max(10, min(100, base_rating + random.randint(-15, 15))),
            "usability": max(10, min(100, int(session_quality["usability_score"] * 100) + random.randint(-10, 10))),
            "design": max(10, min(100, base_rating + random.randint(-10, 20))),
            "trust": max(5, min(100, int(session_quality["trust_score"] * 100) + random.randint(-10, 10))),
            "value": max(10, min(100, base_rating + random.randint(-20, 10)))
        }
        
        return ratings
    
    def _generate_ai_insights(self, session_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate AI-powered insights from the session."""
        return {
            "interaction_pattern": "The user showed a " + ("thorough" if session_data["session_duration"] > 60 else "quick") + " browsing pattern",
            "navigation_effectiveness": "High" if session_data["success_rate"] > 0.7 else "Low",
            "engagement_level": "High" if len(session_data["pages_visited"]) > 3 else "Low",
            "technical_issues": "None detected" if session_data["success_rate"] > 0.8 else "Some interaction failures observed"
        }


def create_mock_user_profile() -> UserProfile:
    """Create a mock user profile for testing."""
    profile_data = {
        "id": "user_001",
        "demographics": {
            "age": random.randint(25, 45),
            "gender": random.choice(["Male", "Female", "Other"]),
            "location": random.choice(["Urban", "Suburban", "Rural"]),
            "education": random.choice(["High School", "Bachelor's", "Master's", "PhD"]),
            "income": random.choice(["Low", "Medium", "High"])
        },
        "psychographics": {
            "tech_savvy": random.choice(["Beginner", "Intermediate", "Advanced", "Expert"]),
            "trust_level": random.choice(["Very Low", "Low", "Moderate", "High", "Very High"]),
            "innovation_attitude": random.choice(["Very Conservative", "Conservative", "Neutral", "Progressive", "Very Progressive"])
        },
        "goal_context": {
            "primary_goal": random.choice([
                "find product information",
                "learn about services",
            ]),
            "urgency": random.choice(["Low", "Medium", "High"]),
            "budget_conscious": random.choice([True, False])
        },
        "browsing_behavior": {
            "browsing_style": random.choice(["Quick", "Moderate", "Thorough"]),
            "device_preference": random.choice(["Desktop", "Mobile", "Tablet"]),
            "time_of_day": random.choice(["Morning", "Afternoon", "Evening", "Night"])
        }
    }
    
    return UserProfile(profile_data)


async def main():
    """Main function to demonstrate the review generation system."""
    print("AI-Powered User Review Generation System")
    print("=" * 50)
    
    # Check for API key
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("ERROR: GEMINI_API_KEY environment variable not set!")
        print("Please set it with: export GEMINI_API_KEY='your_api_key_here'")
        return
    
    # Create mock user profile
    user_profile = create_mock_user_profile()
    print(f"Created mock user profile: {user_profile.id}")
    print(f"Demographics: {user_profile.demographics}")
    print(f"Goal: {user_profile.goal_context['primary_goal']}")
    print()
    
    # Initialize review generator
    review_generator = ReviewGenerator(api_key)
    
    # Generate review by having AI browse the website
    website_url = "https://devshelter.org"
    print(f"Generating review by having AI browse: {website_url}")
    print("This may take a few minutes...")
    print()
    
    try:
        review = await review_generator.generate_review_with_ai_session(user_profile, website_url)
        
        # Display the generated review
        print("Generated Review:")
        print("=" * 30)
        print(json.dumps(review, indent=2))
        
        # Save review to file
        filename = f"review_{user_profile.id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, 'w') as f:
            json.dump(review, f, indent=2)
        print(f"\nReview saved to: {filename}")
        
    except Exception as e:
        print(f"Error generating review: {e}")


if __name__ == "__main__":
    asyncio.run(main())