# Recensio - User Experience Simulation System

Recensio is an advanced user experience simulation platform that generates realistic feedback by simulating how 30 distinct user profiles interact with websites. Using real browser automation, the system captures authentic user interactions and generates structured feedback for website optimization.

## 🚀 Features

- **30 Diverse User Profiles**: Automatically generates realistic user profiles with demographics, psychographics, and behavioral patterns
- **Real Browser Automation**: Uses Playwright to simulate actual browsing behavior, not just theoretical interactions
- **Intelligent Feedback Generation**: Analyzes browsing sessions to generate contextual feedback including:
  - First impressions
  - Task completion experience
  - Likes and dislikes
  - Trust signals
  - Suggested improvements
  - Numerical ratings (0-100)
- **Comprehensive Analytics**: Aggregates results to identify top pain points, praised features, and segment differences
- **Structured Output**: Produces detailed JSON reports for further analysis

## 📊 User Profile Characteristics

Each simulated user includes:

### Demographics
- Age (18-75)
- Gender (Male, Female, Non-binary, Prefer not to say)
- Region (North America, Europe, Asia-Pacific, etc.)

### Psychographics
- Tech Savviness (Beginner, Intermediate, Advanced, Expert)
- Risk Tolerance (Very Low to Very High)
- Trust Level (Very Low to Very High)
- Innovation Attitude (Very Conservative to Very Progressive)

### Goals & Context
- Primary browsing goal (research, purchase, support, etc.)
- Device context (mobile, desktop, tablet)
- Time context (commute, work break, leisure, etc.)
- Urgency level and brand familiarity

## 🛠️ Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd recensio
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Install Playwright browsers:
```bash
playwright install
```

## 🚀 Usage

### Basic Usage

```bash
python main.py https://example.com
```

### Advanced Usage

```bash
# Simulate 50 users and save results
python main.py https://example.com --users 50 --output results.json

# Simulate 10 users with reduced output
python main.py https://example.com --users 10 --quiet
```

### Command Line Options

- `website_url`: The website URL to test (required)
- `--users, -u`: Number of user profiles to simulate (default: 30)
- `--output, -o`: Output file to save results (JSON format)
- `--quiet, -q`: Reduce output verbosity

## 📋 Output Format

The system generates a comprehensive JSON report with:

```json
{
  "website_url": "https://example.com",
  "simulation_config": {
    "num_users": 30,
    "timestamp": "2025-01-01T00:00:00Z"
  },
  "profiles": [...],     // 30 user profile objects
  "reviews": [...],      // 30 review objects
  "session_data": [...], // 30 session data objects
  "summary": {           // Aggregated analysis
    "total_users": 30,
    "average_scores": {
      "clarity": 72.5,
      "usefulness": 68.3,
      "design": 75.1,
      "trust": 71.8,
      "overall": 71.9
    },
    "top_pain_points": [...],
    "top_praised_features": [...],
    "segment_analysis": {...},
    "session_metrics": {...},
    "demographic_breakdown": {...}
  }
}
```

## 🔍 Analysis Features

### Average Scores
- **Clarity**: How clear the website's purpose and navigation are
- **Usefulness**: How well the site helps users achieve their goals
- **Design**: Visual appeal and user interface quality
- **Trust**: Credibility and security perceptions

### Top Insights
- **Pain Points**: Most common user complaints (with frequency percentages)
- **Praised Features**: Most appreciated aspects (with frequency percentages)

### Segment Analysis
- **Trust-based**: Differences between high-trust vs. skeptical users
- **Tech-savvy**: Variations between beginner and expert users
- **Regional**: Geographic differences in perception

### Session Metrics
- Average session duration
- Average interactions per session
- Average pages visited

## 🧠 How It Works

1. **Profile Generation**: Creates 30 diverse user profiles based on real demographic and psychographic distributions

2. **Browser Simulation**: For each user profile:
   - Launches a real browser instance
   - Navigates to the target website
   - Performs actions based on user characteristics (tech savviness, goals, etc.)
   - Captures detailed interaction logs

3. **Feedback Generation**: Analyzes the browsing session to generate realistic feedback:
   - Evaluates action success rates and natural browsing patterns
   - Considers user psychographics in scoring
   - Generates contextual likes, dislikes, and suggestions

4. **Aggregation**: Combines all reviews to identify patterns and insights

## 🎯 Use Cases

- **Website Optimization**: Identify UX issues before launch
- **A/B Testing**: Compare user experience across design variations
- **Accessibility Testing**: Simulate users with different tech savviness levels
- **Conversion Optimization**: Understand user behavior patterns
- **Content Strategy**: Identify which pages and features resonate most

## 🤝 Contributing

Contributions are welcome! Please feel free to submit pull requests, report issues, or suggest enhancements.

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## ⚠️ Disclaimer

This tool simulates user behavior for research and testing purposes. Results should be used as one data point among many in user experience research. Always combine automated testing with real user studies for comprehensive insights.
