import json
import pandas as pd
from typing import List, Dict, Any

class ReviewVisualizer:
    def __init__(self, reviews_data: List[Dict] = None, reviews_file: str = 'generated_reviews.json'):
        """
        Initialize visualizer with review data

        Args:
            reviews_data: List of review dictionaries (optional)
            reviews_file: Path to JSON file containing reviews
        """
        if reviews_data:
            self.reviews_df = pd.DataFrame(reviews_data)
        else:
            self.reviews_df = self._load_reviews_from_file(reviews_file)


    def _load_reviews_from_file(self, filename: str) -> pd.DataFrame:
        """Load reviews from JSON file"""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                reviews_data = json.load(f)
            return pd.DataFrame(reviews_data)
        except FileNotFoundError:
            print(f"File {filename} not found. Please generate some reviews first.")
            return pd.DataFrame()
        except json.JSONDecodeError:
            print(f"Error parsing {filename}. Invalid JSON format.")
            return pd.DataFrame()

    def create_interactive_dashboard(self):
        """Create an HTML dashboard for interactive exploration with review cards"""
        if self.reviews_df.empty:
            print("No data available for dashboard")
            return

        # Extract occupation and gender data for filters
        occupations = set()
        genders = set()

        for idx, row in self.reviews_df.iterrows():
            user_profile = row.get('user_profile', {})
            if isinstance(user_profile, str):
                try:
                    user_profile = json.loads(user_profile)
                except:
                    user_profile = {}

            if isinstance(user_profile, dict):
                occ = user_profile.get('occupation')
                if occ:
                    occupations.add(occ)

                gen = user_profile.get('gender')
                if gen:
                    genders.add(gen)

        # Prepare review cards HTML
        review_cards = []
        for idx, row in self.reviews_df.iterrows():
            user_profile = row.get('user_profile', {})
            if isinstance(user_profile, str):
                try:
                    user_profile = json.loads(user_profile)
                except:
                    user_profile = {}

            review_text = row.get('review_text', 'No review text available')
            clarity_score = row.get('clarity_score', 'N/A')
            ux_score = row.get('ux_design_score', 'N/A')
            value_score = row.get('value_proposition_score', 'N/A')

            # Extract profile info
            name = user_profile.get('name', 'Anonymous')
            age = user_profile.get('age', 'N/A')
            gender = user_profile.get('gender', 'N/A')
            occupation = user_profile.get('occupation', 'N/A')
            marital_status = user_profile.get('marital_status', 'N/A')
            risk_propensity = user_profile.get('risk_propensity', 'N/A')
            trustfulness = user_profile.get('trustfulness', 'N/A')
            attitude_to_innovation = user_profile.get('attitude_to_innovation', 'N/A')

            card_html = f"""
            <div class="review-card" onclick="toggleReview({idx})">
                <div class="card-header">
                    <h3>{name}</h3>
                    <div class="scores">
                        <span class="score clarity">Clarity: {clarity_score}/100</span>
                        <span class="score ux">UX: {ux_score}/100</span>
                        <span class="score value">Value: {value_score}/100</span>
                    </div>
                </div>
                <div class="card-preview">
                    <p class="review-preview">"{review_text[:150]}{'...' if len(review_text) > 150 else ''}"</p>
                </div>
                <div class="card-details" id="details-{idx}" style="display: none;">
                    <div class="user-profile">
                        <h4>User Profile</h4>
                        <div class="profile-grid">
                            <div class="profile-item"><strong>Age:</strong> {age}</div>
                            <div class="profile-item"><strong>Gender:</strong> {gender}</div>
                            <div class="profile-item"><strong>Occupation:</strong> {occupation}</div>
                            <div class="profile-item"><strong>Marital Status:</strong> {marital_status}</div>
                            <div class="profile-item"><strong>Risk Tolerance:</strong> {risk_propensity}/10</div>
                            <div class="profile-item"><strong>Trustfulness:</strong> {trustfulness}/10</div>
                            <div class="profile-item"><strong>Innovation Attitude:</strong> {attitude_to_innovation}</div>
                        </div>
                    </div>
                    <div class="full-review">
                        <h4>Full Review</h4>
                        <p>"{review_text}"</p>
                    </div>
                </div>
            </div>
            """
            review_cards.append(card_html)

        reviews_grid = '\n'.join(review_cards)

        html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Review Analysis Dashboard</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background-color: #f5f7fa;
            color: #333;
            line-height: 1.6;
        }}

        .container {{
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }}

        header {{
            text-align: center;
            margin-bottom: 30px;
        }}

        h1 {{
            color: #2c3e50;
            margin-bottom: 10px;
            font-size: 2.5em;
        }}

        .summary {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 25px;
            border-radius: 12px;
            margin-bottom: 30px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        }}

        .summary h2 {{
            margin-bottom: 15px;
            font-size: 1.5em;
        }}

        .summary p {{
            margin: 5px 0;
            font-size: 1.1em;
        }}

        .filters {{
            background: white;
            padding: 20px;
            border-radius: 12px;
            margin-bottom: 30px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            display: flex;
            gap: 15px;
            flex-wrap: wrap;
            align-items: center;
        }}

        .filter-group {{
            display: flex;
            align-items: center;
            gap: 10px;
        }}

        .filter-group label {{
            font-weight: 600;
            color: #555;
        }}

        .filter-group select {{
            padding: 8px 12px;
            border: 2px solid #e1e8ed;
            border-radius: 6px;
            background: white;
            font-size: 14px;
        }}

        .reviews-section h2 {{
            color: #2c3e50;
            margin-bottom: 20px;
            font-size: 2em;
        }}

        .reviews-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(400px, 1fr));
            gap: 20px;
            margin-bottom: 40px;
        }}

        .review-card {{
            background: white;
            border-radius: 12px;
            box-shadow: 0 3px 15px rgba(0,0,0,0.1);
            overflow: hidden;
            transition: all 0.3s ease;
            cursor: pointer;
            border: 2px solid transparent;
        }}

        .review-card:hover {{
            transform: translateY(-5px);
            box-shadow: 0 8px 25px rgba(0,0,0,0.15);
        }}

        .review-card.expanded {{
            border-color: #667eea;
        }}

        .card-header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
        }}

        .card-header h3 {{
            margin-bottom: 10px;
            font-size: 1.4em;
        }}

        .scores {{
            display: flex;
            gap: 15px;
            flex-wrap: wrap;
        }}

        .score {{
            background: rgba(255,255,255,0.2);
            padding: 5px 10px;
            border-radius: 20px;
            font-size: 0.9em;
            font-weight: 600;
        }}

        .card-preview {{
            padding: 20px;
        }}

        .review-preview {{
            font-style: italic;
            color: #555;
            margin: 0;
            line-height: 1.5;
        }}

        .card-details {{
            background: #f8f9fa;
            border-top: 1px solid #e1e8ed;
            padding: 20px;
        }}

        .user-profile {{
            margin-bottom: 20px;
        }}

        .user-profile h4 {{
            color: #2c3e50;
            margin-bottom: 15px;
            font-size: 1.2em;
        }}

        .profile-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 10px;
        }}

        .profile-item {{
            background: white;
            padding: 10px 15px;
            border-radius: 8px;
            border-left: 4px solid #667eea;
            font-size: 0.9em;
        }}

        .profile-item strong {{
            color: #2c3e50;
        }}

        .full-review {{
            background: white;
            padding: 15px;
            border-radius: 8px;
        }}

        .full-review h4 {{
            color: #2c3e50;
            margin-bottom: 10px;
            font-size: 1.2em;
        }}

        .full-review p {{
            font-style: italic;
            color: #444;
            line-height: 1.6;
        }}

        .stats-section {{
            background: white;
            padding: 25px;
            border-radius: 12px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            margin-bottom: 30px;
        }}

        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-top: 20px;
        }}

        .stat-card {{
            background: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
            border-left: 4px solid #667eea;
        }}

        .stat-card h3 {{
            color: #2c3e50;
            margin-bottom: 10px;
        }}

        .stat-card .value {{
            font-size: 2em;
            font-weight: bold;
            color: #667eea;
        }}

        .no-results {{
            text-align: center;
            padding: 40px;
            color: #666;
            font-style: italic;
        }}

        @media (max-width: 768px) {{
            .reviews-grid {{
                grid-template-columns: 1fr;
            }}

            .filters {{
                flex-direction: column;
                align-items: stretch;
            }}

            .filter-group {{
                justify-content: space-between;
            }}

            h1 {{
                font-size: 2em;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>📊 Startup Review Analysis Dashboard</h1>
        </header>

        <div class="summary">
            <h2>📈 Summary Statistics</h2>
            <p><strong>Total Reviews:</strong> {len(self.reviews_df)}</p>
            {f"<p><strong>Average Clarity Score:</strong> {self.reviews_df['clarity_score'].mean():.1f}/100</p>" if 'clarity_score' in self.reviews_df.columns else ""}
            {f"<p><strong>Average UX Score:</strong> {self.reviews_df['ux_design_score'].mean():.1f}/100</p>" if 'ux_design_score' in self.reviews_df.columns else ""}
            {f"<p><strong>Average Value Score:</strong> {self.reviews_df['value_proposition_score'].mean():.1f}/100</p>" if 'value_proposition_score' in self.reviews_df.columns else ""}
        </div>

        <div class="filters">
            <div class="filter-group">
                <label for="sort-select">Sort by:</label>
                <select id="sort-select" onchange="sortReviews()">
                    <option value="name">Name</option>
                    <option value="clarity_score">Clarity Score</option>
                    <option value="ux_score">UX Score</option>
                    <option value="value_score">Value Score</option>
                </select>
            </div>
            <div class="filter-group">
                <label for="occupation-filter">Occupation:</label>
                <select id="occupation-filter" onchange="filterReviews()">
                    <option value="all">All Occupations</option>
                    {"".join([f'<option value="{occ}">{occ}</option>' for occ in sorted(occupations)])}
                </select>
            </div>
            <div class="filter-group">
                <label for="gender-filter">Gender:</label>
                <select id="gender-filter" onchange="filterReviews()">
                    <option value="all">All Genders</option>
                    {"".join([f'<option value="{gen}">{gen.title()}</option>' for gen in sorted(genders)])}
                </select>
            </div>
        </div>

        <section class="reviews-section">
            <h2>💬 User Reviews</h2>
            <div class="reviews-grid" id="reviews-container">
                {reviews_grid}
            </div>
        </section>
    </div>

    <script>
        let currentSort = 'name';
        let currentOccupationFilter = 'all';
        let currentGenderFilter = 'all';

        function toggleReview(index) {{
            const details = document.getElementById(`details-${{index}}`);
            const card = details.closest('.review-card');

            if (details.style.display === 'none' || details.style.display === '') {{
                details.style.display = 'block';
                card.classList.add('expanded');
            }} else {{
                details.style.display = 'none';
                card.classList.remove('expanded');
            }}
        }}

        function sortReviews() {{
            const sortBy = document.getElementById('sort-select').value;
            currentSort = sortBy;

            const container = document.getElementById('reviews-container');
            const cards = Array.from(container.children);

            cards.sort((a, b) => {{
                let aVal, bVal;

                switch(sortBy) {{
                    case 'name':
                        aVal = a.querySelector('h3').textContent.toLowerCase();
                        bVal = b.querySelector('h3').textContent.toLowerCase();
                        return aVal.localeCompare(bVal);
                    case 'clarity_score':
                        aVal = parseFloat(a.querySelector('.score.clarity').textContent.split(':')[1].split('/')[0]);
                        bVal = parseFloat(b.querySelector('.score.clarity').textContent.split(':')[1].split('/')[0]);
                        return bVal - aVal;
                    case 'ux_score':
                        aVal = parseFloat(a.querySelector('.score.ux').textContent.split(':')[1].split('/')[0]);
                        bVal = parseFloat(b.querySelector('.score.ux').textContent.split(':')[1].split('/')[0]);
                        return bVal - aVal;
                    case 'value_score':
                        aVal = parseFloat(a.querySelector('.score.value').textContent.split(':')[1].split('/')[0]);
                        bVal = parseFloat(b.querySelector('.score.value').textContent.split(':')[1].split('/')[0]);
                        return bVal - aVal;
                    default:
                        return 0;
                }}
            }});

            cards.forEach(card => container.appendChild(card));
        }}

        function filterReviews() {{
            currentOccupationFilter = document.getElementById('occupation-filter').value;
            currentGenderFilter = document.getElementById('gender-filter').value;

            const container = document.getElementById('reviews-container');
            const cards = Array.from(container.children);

            cards.forEach(card => {{
                const profileItems = card.querySelectorAll('.profile-item');
                let occupation = '';
                let gender = '';

                profileItems.forEach(item => {{
                    const text = item.textContent;
                    if (text.includes('Occupation:')) {{
                        occupation = text.split(':')[1].trim().toLowerCase();
                    }}
                    if (text.includes('Gender:')) {{
                        gender = text.split(':')[1].trim().toLowerCase();
                    }}
                }});

                const occupationMatch = currentOccupationFilter === 'all' || occupation.includes(currentOccupationFilter.toLowerCase());
                const genderMatch = currentGenderFilter === 'all' || gender.includes(currentGenderFilter.toLowerCase());

                if (occupationMatch && genderMatch) {{
                    card.style.display = 'block';
                }} else {{
                    card.style.display = 'none';
                }}
            }});
        }}

        // Initialize
        document.addEventListener('DOMContentLoaded', function() {{
            sortReviews(); // Initial sort
        }});
    </script>
</body>
</html>"""

        with open('review_dashboard.html', 'w', encoding='utf-8') as f:
            f.write(html_content)

        print("✅ Interactive review dashboard saved as 'review_dashboard.html'")
        print(f"📊 Dashboard includes {len(self.reviews_df)} review cards with clickable details")
