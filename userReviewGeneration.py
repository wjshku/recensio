# Python Script to generate user reviews for a startup's website

import os
import re
import json
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
import time
from datetime import datetime

try:
    import anthropic
except ImportError:
    print("Error: anthropic package not installed. Run: pip install anthropic")
    exit(1)

@dataclass
class ReviewResult:
    user_profile: Dict
    review_text: str
    clarity_score: int
    ux_design_score: int
    value_proposition_score: int
    timestamp: str
    model_used: str

REVIEW_PROMPT = """
You are {name}, a {age}-year-old {gender} working as a {occupation}. You are {marital_status}. Your life views: {life_views}.

Your personality profile:
- Risk tolerance: {risk_propensity}/10 (1=very risk-averse, 10=risk-seeking)
- Trustfulness: {trustfulness}/10 (1=highly skeptical, 10=very trusting)
- Innovation attitude: {attitude_to_innovation}

Your task is to visit this startup's website and write a first-impression review as {name}.

Website content:
```
{site_content}
```

CRITICAL INSTRUCTIONS:
1. React based on YOUR personal situation and needs as {name}. Don't evaluate it for hypothetical other people
2. Let your personality traits strongly influence your reaction:
   - Low risk tolerance? Be more cautious about new/unproven solutions
   - Low trustfulness? Question bold claims and look for proof
   - Skeptical about innovation? Prefer established approaches
3. Write a natural, conversational review reflecting YOUR honest reaction—not what founders want to hear
4. Be balanced and truthful. Point out both strengths AND weaknesses. Real people aren't universally positive or negative
5. Avoid generic praise like "amazing" or "revolutionary" unless you truly feel that way. Be specific about what works or doesn't work for YOU
6. Your review length should feel organic (150-350 characters). Don't artificially pad it to reach maximum length—stop when you've said what you need to say

Your job:
1. Write your review in 150-350 characters

2. Rate these specific aspects (provide ONLY numbers 1-100, no explanations):
- Clarity: [number only]
- UX/Design: [number only]  
- Value Proposition: [number only]

Format your response exactly like this:
Review: [your 150-350 character review]

Clarity: [number]
UX/Design: [number]
Value Proposition: [number]
"""

class ClaudeReviewGenerator:
    def __init__(self, api_key: Optional[str] = None, model: str = "claude-sonnet-4-20250514"):
        """
        Initialize Claude API client

        Args:
            api_key: Anthropic API key. If None, looks for ANTHROPIC_API_KEY env var
            model: Claude model to use
        """
        self.api_key = api_key or os.getenv('ANTHROPIC_API_KEY')
        if not self.api_key:
            raise ValueError("Anthropic API key not found. Set ANTHROPIC_API_KEY environment variable or pass api_key parameter.")

        self.client = anthropic.Anthropic(api_key=self.api_key)
        self.model = model

    def generate_review(self, user_profile: Dict, site_content: str, max_retries: int = 3) -> Optional[ReviewResult]:
        """
        Generate a review using Claude API

        Args:
            user_profile: Dictionary containing user profile information
            site_content: The website content to review
            max_retries: Maximum number of API call retries

        Returns:
            ReviewResult object or None if generation failed
        """
        # Format the prompt with user profile data
        prompt = REVIEW_PROMPT.format(
            name=user_profile['name'],
            age=user_profile['age'],
            gender=user_profile['gender'],
            occupation=user_profile['occupation'],
            marital_status=user_profile['marital_status'],
            life_views=user_profile['life_views'],
            risk_propensity=user_profile['risk_propensity'],
            trustfulness=user_profile['trustfulness'],
            attitude_to_innovation=user_profile['attitude_to_innovation'],
            site_content=site_content
        )

        for attempt in range(max_retries):
            try:
                # Call Claude API
                response = self.client.messages.create(
                    model=self.model,
                    max_tokens=1000,
                    temperature=0.7,  # Add some creativity while maintaining consistency
                    system="You are a helpful assistant that generates realistic user reviews based on provided profiles and website content.",
                    messages=[
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ]
                )

                response_text = response.content[0].text

                # Parse the response
                parsed_result = self._parse_claude_response(response_text)
                if parsed_result:
                    review_text, clarity, ux_design, value_prop = parsed_result

                    return ReviewResult(
                        user_profile=user_profile,
                        review_text=review_text,
                        clarity_score=clarity,
                        ux_design_score=ux_design,
                        value_proposition_score=value_prop,
                        timestamp=datetime.now().isoformat(),
                        model_used=self.model
                    )

            except Exception as e:
                print(f"Attempt {attempt + 1} failed: {str(e)}")
                if attempt < max_retries - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                else:
                    print(f"Failed to generate review after {max_retries} attempts")

        return None

    def _parse_claude_response(self, response_text: str) -> Optional[Tuple[str, int, int, int]]:
        """
        Parse Claude's response to extract review and scores

        Args:
            response_text: Raw response from Claude

        Returns:
            Tuple of (review_text, clarity_score, ux_score, value_score) or None if parsing failed
        """
        try:
            # Split response into lines
            lines = response_text.strip().split('\n')

            review_text = ""
            clarity_score = None
            ux_score = None
            value_score = None

            # Extract review text (everything before the scores)
            score_started = False
            for line in lines:
                line = line.strip()
                if line.lower().startswith('clarity:'):
                    score_started = True
                    # Extract number from "Clarity: [number]"
                    match = re.search(r'Clarity:\s*(\d+)', line, re.IGNORECASE)
                    if match:
                        clarity_score = int(match.group(1))
                elif line.lower().startswith('ux/design:') or line.lower().startswith('ux design:'):
                    match = re.search(r'UX/?Design:\s*(\d+)', line, re.IGNORECASE)
                    if match:
                        ux_score = int(match.group(1))
                elif line.lower().startswith('value proposition:'):
                    match = re.search(r'Value Proposition:\s*(\d+)', line, re.IGNORECASE)
                    if match:
                        value_score = int(match.group(1))
                elif not score_started:
                    # This is part of the review text
                    if line.lower().startswith('review:'):
                        review_text += line[7:].strip() + " "  # Remove "Review:" prefix
                    else:
                        review_text += line + " "

            review_text = review_text.strip()

            # Validate scores are in range 1-100
            if not all(1 <= score <= 100 for score in [clarity_score, ux_score, value_score] if score is not None):
                print(f"Invalid scores found: Clarity={clarity_score}, UX={ux_score}, Value={value_score}")
                return None

            if not all([review_text, clarity_score is not None, ux_score is not None, value_score is not None]):
                print("Missing required components in response")
                return None

            return review_text, clarity_score, ux_score, value_score

        except Exception as e:
            print(f"Error parsing Claude response: {str(e)}")
            print(f"Response text: {response_text}")
            return None

    def generate_multiple_reviews(self, user_profiles: List[Dict], site_content: str,
                                delay_between_calls: float = 1.0) -> List[ReviewResult]:
        """
        Generate reviews for multiple user profiles

        Args:
            user_profiles: List of user profile dictionaries
            site_content: Website content to review
            delay_between_calls: Delay in seconds between API calls to avoid rate limits

        Returns:
            List of ReviewResult objects
        """
        results = []
        for i, profile in enumerate(user_profiles):
            print(f"Generating review {i+1}/{len(user_profiles)} for {profile['name']}...")

            result = self.generate_review(profile, site_content)
            if result:
                results.append(result)
                print(f"✓ Generated review for {profile['name']}")
            else:
                print(f"✗ Failed to generate review for {profile['name']}")

            if i < len(user_profiles) - 1:  # Don't delay after last call
                time.sleep(delay_between_calls)

        return results

def save_reviews_to_json(reviews: List[ReviewResult], filename: str = 'generated_reviews.json'):
    """Save reviews to JSON file"""
    reviews_data = [asdict(review) for review in reviews]
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(reviews_data, f, indent=2, ensure_ascii=False)

def load_reviews_from_json(filename: str = 'generated_reviews.json') -> List[ReviewResult]:
    """Load reviews from JSON file"""
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            reviews_data = json.load(f)
        return [ReviewResult(**data) for data in reviews_data]
    except FileNotFoundError:
        return []

# Example usage function
def example_usage():
    """Example of how to use the review generator"""
    # This would typically be imported from userProfileGeneration.py
    from userProfileGeneration import generate_user_profiles

    # Generate some test profiles
    profiles = generate_user_profiles(3)
    profiles_dicts = [asdict(profile) for profile in profiles]

    # Sample website content (replace with actual website scraping)
    sample_site_content = """
    Welcome to TechStart Solutions

    We are a cutting-edge startup revolutionizing project management for small businesses.
    Our AI-powered platform helps teams collaborate seamlessly with intelligent task assignment,
    real-time progress tracking, and predictive analytics.

    Key Features:
    - Smart task allocation based on team member skills
    - Real-time collaboration tools
    - Advanced analytics dashboard
    - Mobile-first design
    - Integration with popular tools

    Pricing: Starts at $29/month per user
    """

    # Initialize generator (make sure ANTHROPIC_API_KEY is set)
    try:
        generator = ClaudeReviewGenerator()

        # Generate reviews
        reviews = generator.generate_multiple_reviews(profiles_dicts, sample_site_content)

        # Save results
        save_reviews_to_json(reviews)

        print(f"\nGenerated {len(reviews)} reviews and saved to generated_reviews.json")

        # Print sample review
        if reviews:
            review = reviews[0]
            print("\nSample Review:")
            print(f"Reviewer: {review.user_profile['name']}")
            print(f"Review: {review.review_text}")
            print(f"Clarity: {review.clarity_score}/100")
            print(f"UX/Design: {review.ux_design_score}/100")
            print(f"Value Proposition: {review.value_proposition_score}/100")

    except ValueError as e:
        print(f"Setup error: {e}")
        print("Please set your ANTHROPIC_API_KEY environment variable")
        print("Example: export ANTHROPIC_API_KEY='your-api-key-here'")

if __name__ == "__main__":
    example_usage()