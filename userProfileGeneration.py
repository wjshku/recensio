import random
import json
from typing import Dict, List, Any
from dataclasses import dataclass, asdict

@dataclass
class UserProfile:
    name: str
    age: int
    gender: str
    occupation: str
    marital_status: str
    life_views: str
    risk_propensity: int  # 1-10
    trustfulness: int  # 1-10
    attitude_to_innovation: str

class UserProfileGenerator:
    def __init__(self):
        # Diverse name pools
        self.first_names = {
            'male': ['James', 'Michael', 'David', 'John', 'Robert', 'William', 'Richard', 'Joseph', 'Thomas', 'Christopher',
                    'Daniel', 'Matthew', 'Anthony', 'Mark', 'Donald', 'Steven', 'Paul', 'Andrew', 'Joshua', 'Kenneth'],
            'female': ['Mary', 'Patricia', 'Jennifer', 'Linda', 'Elizabeth', 'Barbara', 'Susan', 'Margaret', 'Dorothy', 'Lisa',
                      'Nancy', 'Karen', 'Betty', 'Helen', 'Sandra', 'Donna', 'Carol', 'Ruth', 'Sharon', 'Michelle'],
            'non_binary': ['Alex', 'Jordan', 'Taylor', 'Riley', 'Morgan', 'Casey', 'Jamie', 'Pat', 'Robin', 'Lee']
        }

        self.last_names = ['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 'Davis', 'Rodriguez', 'Martinez',
                          'Hernandez', 'Lopez', 'Gonzalez', 'Wilson', 'Anderson', 'Thomas', 'Taylor', 'Moore', 'Jackson', 'Martin']

        self.occupations = [
            # Technology & Business
            'Software Engineer', 'Product Manager', 'Data Scientist', 'UX Designer', 'Marketing Manager',
            'Sales Representative', 'Business Analyst', 'Consultant', 'Entrepreneur', 'Startup Founder',

            # Healthcare & Education
            'Doctor', 'Nurse', 'Teacher', 'Professor', 'Researcher', 'Healthcare Administrator',

            # Creative & Media
            'Graphic Designer', 'Content Creator', 'Journalist', 'Photographer', 'Artist',

            # Trades & Services
            'Electrician', 'Plumber', 'Mechanic', 'Chef', 'Retail Worker',

            # Finance & Legal
            'Accountant', 'Financial Advisor', 'Lawyer', 'Bank Teller',

            # Other
            'Student', 'Retired', 'Freelancer', 'Project Manager', 'Customer Service Rep'
        ]

        self.life_views = [
            'optimistic and forward-thinking',
            'cautious and practical',
            'adventurous and risk-taking',
            'traditional and conservative',
            'progressive and innovative',
            'balanced and pragmatic',
            'idealistic and visionary',
            'skeptical and analytical',
            'community-focused and collaborative',
            'independent and self-reliant'
        ]

        self.innovation_attitudes = [
            'enthusiastic about cutting-edge technology',
            'prefer proven and established solutions',
            'open to innovation but need evidence of reliability',
            'skeptical of unproven new approaches',
            'excited by disruptive innovations',
            'value incremental improvements over radical changes',
            'see technology as a tool for solving real problems',
            'concerned about technology replacing human jobs',
            'believe innovation should serve societal good',
            'focus on user experience over technical novelty'
        ]

    def generate_profile(self) -> UserProfile:
        """Generate a single random user profile"""

        # Generate basic demographics
        gender_options = ['male', 'female', 'non_binary']
        gender_weights = [0.45, 0.45, 0.1]  # Slightly more male/female for realism
        gender = random.choices(gender_options, weights=gender_weights)[0]

        first_name = random.choice(self.first_names[gender])
        last_name = random.choice(self.last_names)
        name = f"{first_name} {last_name}"

        # Age distribution (weighted towards working adults)
        age_ranges = [(18, 25), (26, 35), (36, 50), (51, 65), (66, 80)]
        age_weights = [0.15, 0.35, 0.30, 0.15, 0.05]
        age_range = random.choices(age_ranges, weights=age_weights)[0]
        age = random.randint(age_range[0], age_range[1])

        # Marital status based on age
        if age < 25:
            marital_options = ['single', 'in a relationship']
            marital_weights = [0.7, 0.3]
        elif age < 35:
            marital_options = ['single', 'in a relationship', 'married']
            marital_weights = [0.4, 0.3, 0.3]
        else:
            marital_options = ['married', 'divorced', 'single', 'widowed']
            marital_weights = [0.5, 0.2, 0.2, 0.1]
        marital_status = random.choices(marital_options, weights=marital_weights)[0]

        # Personality traits (1-10 scales)
        risk_propensity = random.randint(1, 10)
        trustfulness = random.randint(1, 10)

        # Occupation
        occupation = random.choice(self.occupations)

        # Life views and innovation attitude
        life_views = random.choice(self.life_views)
        attitude_to_innovation = random.choice(self.innovation_attitudes)

        return UserProfile(
            name=name,
            age=age,
            gender=gender,
            occupation=occupation,
            marital_status=marital_status,
            life_views=life_views,
            risk_propensity=risk_propensity,
            trustfulness=trustfulness,
            attitude_to_innovation=attitude_to_innovation
        )

    def generate_multiple_profiles(self, count: int) -> List[UserProfile]:
        """Generate multiple user profiles"""
        return [self.generate_profile() for _ in range(count)]

    def save_profiles_to_json(self, profiles: List[UserProfile], filename: str = 'user_profiles.json'):
        """Save profiles to JSON file"""
        profiles_data = [asdict(profile) for profile in profiles]
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(profiles_data, f, indent=2, ensure_ascii=False)

    def load_profiles_from_json(self, filename: str = 'user_profiles.json') -> List[UserProfile]:
        """Load profiles from JSON file"""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                profiles_data = json.load(f)
            return [UserProfile(**data) for data in profiles_data]
        except FileNotFoundError:
            return []

# Convenience function for quick profile generation
def generate_user_profiles(count: int = 1) -> List[UserProfile]:
    """Quick function to generate user profiles"""
    generator = UserProfileGenerator()
    return generator.generate_multiple_profiles(count)

if __name__ == "__main__":
    # Example usage
    generator = UserProfileGenerator()
    profiles = generator.generate_multiple_profiles(5)

    print("Generated User Profiles:")
    print("=" * 50)
    for i, profile in enumerate(profiles, 1):
        print(f"\nProfile {i}:")
        print(f"Name: {profile.name}")
        print(f"Age: {profile.age}, Gender: {profile.gender}")
        print(f"Occupation: {profile.occupation}")
        print(f"Marital Status: {profile.marital_status}")
        print(f"Life Views: {profile.life_views}")
        print(f"Risk Tolerance: {profile.risk_propensity}/10")
        print(f"Trustfulness: {profile.trustfulness}/10")
        print(f"Innovation Attitude: {profile.attitude_to_innovation}")

    # Save to file
    generator.save_profiles_to_json(profiles)
    print(f"\nSaved {len(profiles)} profiles to user_profiles.json")
