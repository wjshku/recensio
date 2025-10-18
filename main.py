#!/usr/bin/env python3
"""
Recensio - AI-Powered Review Generation System

A comprehensive tool for generating realistic user reviews for startup websites
using diverse user profiles and Claude AI.

Usage:
    python main.py generate-profiles --count 10
    python main.py generate-reviews --profiles 10 --content-file website_content.txt
    python main.py visualize
    python main.py full-pipeline --count 20 --content "Your website content here"
"""

import argparse
import os
import sys
from typing import Optional
from dataclasses import asdict

# Import our modules
from userProfileGeneration import UserProfileGenerator, generate_user_profiles
from userReviewGeneration import ClaudeReviewGenerator, save_reviews_to_json
from visualization import ReviewVisualizer

def setup_environment():
    """Check and setup environment requirements"""
    print("🔧 Checking environment setup...")

    # Check for API key
    api_key = os.getenv('ANTHROPIC_API_KEY')
    if not api_key:
        print("⚠️  Warning: ANTHROPIC_API_KEY environment variable not found.")
        print("   Please set it with: export ANTHROPIC_API_KEY='your-api-key'")
        print("   You can get an API key from: https://console.anthropic.com/")
        return False

    # Check for required packages
    try:
        import anthropic
        import pandas
        import matplotlib
        print("✅ All required packages are installed.")
        return True
    except ImportError as e:
        print(f"❌ Missing required package: {e}")
        print("Run: pip install -r requirements.txt")
        return False

def generate_profiles_command(count: int, output_file: str = 'user_profiles.json'):
    """Generate user profiles"""
    print(f"👥 Generating {count} user profiles...")

    try:
        generator = UserProfileGenerator()
        profiles = generator.generate_multiple_profiles(count)
        generator.save_profiles_to_json(profiles, output_file)

        print(f"✅ Generated {len(profiles)} profiles and saved to {output_file}")

        # Show sample
        if profiles:
            profile = profiles[0]
            print("\n📋 Sample Profile:")
            print(f"   Name: {profile.name}")
            print(f"   Age: {profile.age}, Gender: {profile.gender}")
            print(f"   Occupation: {profile.occupation}")
            print(f"   Risk Tolerance: {profile.risk_propensity}/10")
            print(f"   Trustfulness: {profile.trustfulness}/10")

    except Exception as e:
        print(f"❌ Error generating profiles: {e}")
        return False

    return True

def scrape_website_content(url: str) -> Optional[str]:
    """Scrape website content (basic implementation)"""
    try:
        import requests
        from bs4 import BeautifulSoup

        print(f"🌐 Scraping content from {url}...")

        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }

        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()

        soup = BeautifulSoup(response.content, 'html.parser')

        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()

        # Extract text content
        text = soup.get_text(separator='\n', strip=True)

        # Clean up the text (remove excessive whitespace)
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        clean_text = '\n'.join(lines[:50])  # Limit to first 50 lines to avoid too much content

        print("✅ Successfully scraped website content.")
        return clean_text

    except ImportError:
        print("❌ BeautifulSoup4 not installed. Run: pip install beautifulsoup4")
        return None
    except Exception as e:
        print(f"❌ Error scraping website: {e}")
        return None

def generate_reviews_command(profiles_file: str, content: str, content_file: Optional[str],
                           output_file: str = 'generated_reviews.json', delay: float = 1.0):
    """Generate reviews using Claude API"""
    print("🤖 Generating reviews with Claude AI...")

    # Load profiles
    try:
        from userProfileGeneration import UserProfileGenerator
        generator = UserProfileGenerator()
        profiles = generator.load_profiles_from_json(profiles_file)

        if not profiles:
            print(f"❌ No profiles found in {profiles_file}. Generate profiles first.")
            return False

        print(f"📋 Loaded {len(profiles)} user profiles.")

    except Exception as e:
        print(f"❌ Error loading profiles: {e}")
        return False

    # Get website content
    if content_file:
        try:
            with open(content_file, 'r', encoding='utf-8') as f:
                site_content = f.read().strip()
            print(f"📄 Loaded content from {content_file}")
        except FileNotFoundError:
            print(f"❌ Content file {content_file} not found.")
            return False
    elif content.startswith('http'):
        site_content = scrape_website_content(content)
        if not site_content:
            return False
    else:
        site_content = content

    if len(site_content) < 50:
        print("❌ Website content is too short. Please provide more detailed content.")
        return False

    # Initialize Claude generator
    try:
        review_generator = ClaudeReviewGenerator()
    except ValueError as e:
        print(f"❌ Claude API setup error: {e}")
        return False

    # Generate reviews
    profiles_dicts = [asdict(profile) for profile in profiles]

    try:
        reviews = review_generator.generate_multiple_reviews(
            profiles_dicts,
            site_content,
            delay_between_calls=delay
        )

        if not reviews:
            print("❌ No reviews were successfully generated.")
            return False

        # Save reviews
        save_reviews_to_json(reviews, output_file)
        print(f"✅ Generated {len(reviews)} reviews and saved to {output_file}")

        # Show sample review
        if reviews:
            review = reviews[0]
            print("\n📝 Sample Review:")
            print(f"   Reviewer: {review.user_profile['name']}")
            print(f"   Review: {review.review_text[:100]}...")
            print(f"   Scores - Clarity: {review.clarity_score}, UX: {review.ux_design_score}, Value: {review.value_proposition_score}")

    except Exception as e:
        print(f"❌ Error generating reviews: {e}")
        return False

    return True

def visualize_command(reviews_file: str = 'generated_reviews.json'):
    """Generate interactive dashboard from review data"""
    print("📊 Generating interactive dashboard...")

    try:
        visualizer = ReviewVisualizer(reviews_file=reviews_file)

        if visualizer.reviews_df.empty:
            print(f"❌ No review data found in {reviews_file}. Generate reviews first.")
            return False

        print(f"📈 Analyzing {len(visualizer.reviews_df)} reviews...")

        # Create interactive dashboard
        print("\n🎨 Creating interactive dashboard...")
        visualizer.create_interactive_dashboard()

        print("\n🎉 Dashboard complete! Open 'review_dashboard.html' in your browser to explore the reviews.")

    except Exception as e:
        print(f"❌ Error generating dashboard: {e}")
        return False

    return True

def full_pipeline_command(count: int, content: str, content_file: Optional[str] = None,
                         delay: float = 1.0):
    """Run the complete pipeline: generate profiles -> generate reviews -> visualize"""
    print("🚀 Starting full pipeline...")

    # Step 1: Generate profiles
    print("\n" + "="*50)
    print("STEP 1: Generating User Profiles")
    print("="*50)
    if not generate_profiles_command(count):
        return False

    # Step 2: Generate reviews
    print("\n" + "="*50)
    print("STEP 2: Generating Reviews with Claude AI")
    print("="*50)
    if not generate_reviews_command('user_profiles.json', content, content_file, delay=delay):
        return False

    # Step 3: Visualize results
    print("\n" + "="*50)
    print("STEP 3: Generating Visualizations")
    print("="*50)
    if not visualize_command():
        return False

    print("\n" + "="*50)
    print("🎉 FULL PIPELINE COMPLETE!")
    print("="*50)
    print("Generated files:")
    print("  • user_profiles.json - User profiles")
    print("  • generated_reviews.json - Review data")
    print("  • score_distributions.png - Score histograms")
    print("  • score_correlations.png - Correlation heatmap")
    print("  • demographic_analysis.png - Demographic insights")
    print("  • review_dashboard.html - Interactive dashboard")
    print("\n💡 Use 'python main.py visualize --reviews generated_reviews.json' for dashboard-only generation")
    print("Open 'review_dashboard.html' in your browser for interactive analysis!")

    return True

def main():
    parser = argparse.ArgumentParser(
        description="Recensio - AI-Powered Review Generation System",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate 10 user profiles
  python main.py generate-profiles --count 10

  # Generate reviews using website content
  python main.py generate-reviews --content "Your website content here"

  # Generate reviews from file
  python main.py generate-reviews --content-file website_content.txt

  # Create interactive dashboard
  python main.py visualize --reviews user_reviews.json

  # Run complete pipeline
  python main.py full-pipeline --count 15 --content "Website content..."
        """
    )

    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # Generate profiles command
    profiles_parser = subparsers.add_parser('generate-profiles', help='Generate diverse user profiles')
    profiles_parser.add_argument('--count', type=int, default=10, help='Number of profiles to generate')
    profiles_parser.add_argument('--output', default='user_profiles.json', help='Output file for profiles')

    # Generate reviews command
    reviews_parser = subparsers.add_parser('generate-reviews', help='Generate reviews using Claude AI')
    reviews_parser.add_argument('--profiles', default='user_profiles.json', help='Input profiles file')
    reviews_parser.add_argument('--content', help='Website content as text')
    reviews_parser.add_argument('--content-file', help='File containing website content')
    reviews_parser.add_argument('--output', default='generated_reviews.json', help='Output file for reviews')
    reviews_parser.add_argument('--delay', type=float, default=1.0, help='Delay between API calls (seconds)')

    # Visualize command
    visualize_parser = subparsers.add_parser('visualize', help='Generate interactive dashboard from review data')
    visualize_parser.add_argument('--reviews', default='generated_reviews.json', help='Input reviews file')

    # Full pipeline command
    pipeline_parser = subparsers.add_parser('full-pipeline', help='Run complete pipeline')
    pipeline_parser.add_argument('--count', type=int, default=10, help='Number of profiles/reviews to generate')
    pipeline_parser.add_argument('--content', help='Website content as text')
    pipeline_parser.add_argument('--content-file', help='File containing website content')
    pipeline_parser.add_argument('--delay', type=float, default=1.0, help='Delay between API calls (seconds)')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    # Check environment (API key only needed for review generation)
    needs_api_key = args.command in ['generate-reviews', 'full-pipeline']
    if needs_api_key and not setup_environment():
        print("\n❌ Environment setup incomplete. Please fix the issues above and try again.")
        sys.exit(1)
    elif not needs_api_key:
        # For other commands, just check basic packages
        try:
            import pandas
            import matplotlib
        except ImportError as e:
            print(f"❌ Missing required package: {e}")
            print("Run: pip install -r requirements.txt")
            sys.exit(1)

    # Execute commands
    try:
        if args.command == 'generate-profiles':
            success = generate_profiles_command(args.count, args.output)

        elif args.command == 'generate-reviews':
            if not args.content and not args.content_file:
                print("❌ Must provide either --content or --content-file")
                sys.exit(1)
            success = generate_reviews_command(
                args.profiles, args.content or "", args.content_file, args.output, args.delay
            )

        elif args.command == 'visualize':
            success = visualize_command(args.reviews)

        elif args.command == 'full-pipeline':
            if not args.content and not args.content_file:
                print("❌ Must provide either --content or --content-file")
                sys.exit(1)
            success = full_pipeline_command(
                args.count, args.content or "", args.content_file, args.delay
            )

        if success:
            print("\n✅ Command completed successfully!")
        else:
            print("\n❌ Command failed. Check the error messages above.")
            sys.exit(1)

    except KeyboardInterrupt:
        print("\n⚠️  Operation cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
