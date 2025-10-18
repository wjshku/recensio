# Recensio - AI-Powered Review Generation System

Recensio is a comprehensive tool for generating realistic, diverse user reviews for startup websites using Claude AI and sophisticated user profiling.

## Features

- 🎯 **Diverse User Profiles**: Generate realistic user profiles with varied demographics, occupations, and personality traits
- 🤖 **Claude AI Integration**: Uses Anthropic's Claude AI to generate authentic, context-aware reviews
- 📊 **Advanced Analytics**: Comprehensive visualization and analysis of review data
- 🔄 **Complete Pipeline**: End-to-end solution from profile generation to visualization
- 💾 **Data Persistence**: JSON-based storage for all generated data
- 🎨 **Interactive Dashboard**: HTML dashboard for exploring review insights

## Quick Start

### 1. Setup Environment

```bash
# Clone or navigate to the project directory
cd /path/to/recensio

# Install dependencies
pip install -r requirements.txt

# Set your Anthropic API key
export ANTHROPIC_API_KEY='your-api-key-here'
```

Get your API key from [Anthropic Console](https://console.anthropic.com/).

### 2. Run the Complete Pipeline

```bash
# Generate 20 profiles, create reviews, and visualize results
python main.py full-pipeline --count 20 --content "Your website content here..."
```

## Detailed Usage

### Generate User Profiles

```bash
# Generate 15 diverse user profiles
python main.py generate-profiles --count 20 --output user_profiles.json
```

### Generate Reviews

```bash
# Generate reviews from text content
python main.py generate-reviews --content "Welcome to TechStart Solutions. We are a cutting-edge startup..."

# Generate reviews from a content file
python main.py generate-reviews --content-file website_content.txt

# Use custom profiles and output file
python main.py generate-reviews --profiles user_profiles.json --content "https://devshelter.org" --output user_reviews.json
```

### Create Visualizations

```bash
# Generate all visualizations from review data
python main.py visualize --reviews user_reviews.json
```

This creates:
- `score_distributions.png` - Histograms of clarity, UX, and value scores
- `score_correlations.png` - Correlation heatmap between scores
- `demographic_analysis.png` - Demographic breakdown of scores
- `review_dashboard.html` - Interactive HTML dashboard

## How It Works

### User Profile Generation

The system generates diverse user profiles with:
- **Demographics**: Age, gender, occupation, marital status
- **Personality Traits**: Risk tolerance (1-10), trustfulness (1-10)
- **Life Views**: Optimistic, practical, adventurous, etc.
- **Innovation Attitudes**: From tech-enthusiastic to skeptical

### Review Generation

Using Claude AI, the system:
1. **Personalizes prompts** with each user's unique profile
2. **Analyzes website content** through the user's perspective
3. **Generates authentic reviews** (150-350 characters) that reflect real user opinions
4. **Provides quantitative scores** for Clarity, UX/Design, and Value Proposition

### Review Characteristics

- **Balanced**: Includes both positive and negative aspects
- **Personal**: Based on user's age, occupation, and personality
- **Realistic**: Avoids generic praise, focuses on specific strengths/weaknesses
- **Contextual**: Reacts to actual website content provided

## API Reference

### UserProfileGenerator

```python
from userProfileGeneration import UserProfileGenerator

generator = UserProfileGenerator()
profiles = generator.generate_multiple_profiles(10)
generator.save_profiles_to_json(profiles, 'profiles.json')
```

### ClaudeReviewGenerator

```python
from userReviewGeneration import ClaudeReviewGenerator

generator = ClaudeReviewGenerator()
reviews = generator.generate_multiple_reviews(profiles, website_content)
save_reviews_to_json(reviews, 'reviews.json')
```

### ReviewVisualizer

```python
from visualization import ReviewVisualizer

visualizer = ReviewVisualizer(reviews_file='reviews.json')
visualizer.plot_score_distributions()
visualizer.generate_summary_report()
```

## Configuration

### Environment Variables

- `ANTHROPIC_API_KEY`: Your Anthropic API key (required)

### Model Selection

Default model is `claude-3-haiku-20240307`. You can change this in the code:

```python
generator = ClaudeReviewGenerator(model="claude-3-haiku-20240307")
```

## Output Files

### Generated Files

- `user_profiles.json` - User profile data
- `generated_reviews.json` - Review data with scores
- `score_distributions.png` - Score histograms
- `score_correlations.png` - Correlation analysis
- `demographic_analysis.png` - Demographic insights
- `review_dashboard.html` - Interactive dashboard

### Data Format

#### User Profile
```json
{
  "name": "John Smith",
  "age": 35,
  "gender": "male",
  "occupation": "Software Engineer",
  "marital_status": "married",
  "life_views": "optimistic and forward-thinking",
  "risk_propensity": 7,
  "trustfulness": 8,
  "attitude_to_innovation": "enthusiastic about cutting-edge technology"
}
```

#### Review Data
```json
{
  "user_profile": {...},
  "review_text": "As a 35-year-old software engineer...",
  "clarity_score": 85,
  "ux_design_score": 78,
  "value_proposition_score": 82,
  "timestamp": "2024-01-15T10:30:00",
  "model_used": "claude-3-haiku-20240307"
}
```

## Advanced Features

### Custom Website Content

You can provide detailed website content for more accurate reviews:

```bash
# From file
echo "Welcome to StartupXYZ. We provide AI-powered analytics..." > content.txt
python main.py full-pipeline --content-file content.txt --count 25

# From URL (basic scraping)
python main.py generate-reviews --content "https://startupxyz.com"
```

### Rate Limiting

Control API call frequency to avoid rate limits:

```bash
python main.py generate-reviews --delay 2.0 --content "..."
```

### Analysis Insights

The visualization system provides:
- **Score distributions** across all reviews
- **Correlation analysis** between different metrics
- **Demographic breakdowns** by age, gender, occupation
- **Personality trait analysis** (risk tolerance vs scores)
- **Interactive HTML dashboard** for exploration

## Troubleshooting

### Common Issues

1. **"anthropic package not installed"**
   ```bash
   pip install anthropic
   ```

2. **"API key not found"**
   ```bash
   export ANTHROPIC_API_KEY='your-key-here'
   ```

3. **"No review data found"**
   - Generate reviews first: `python main.py generate-reviews --content "..."`

4. **Rate limiting errors**
   - Increase delay: `--delay 3.0`
   - Use fewer profiles initially

### Performance Tips

- Start with small profile counts (5-10) for testing
- Use `--delay 1.0` or higher for production runs
- Profile generation is fast; review generation takes time due to API calls

## Contributing

This is a complete, production-ready system. Key areas for enhancement:
- Additional demographic diversity
- More sophisticated website scraping
- Advanced NLP analysis of reviews
- Integration with other AI models
- Web-based dashboard improvements

## License

This project is provided as-is for educational and commercial use.

---

**Made with ❤️ for startup founders who want authentic user feedback**
