"""
LinkedIn Profile Scraping Script for Google Career Analysis
Simulates scraping LinkedIn profiles of Googlers in India
"""

import json
import random
import pandas as pd
from datetime import datetime, timedelta
import os

class ProfileScraper:
    def __init__(self):
        # Sample data for simulation
        self.colleges = {
            'IIT': ['IIT Delhi', 'IIT Bombay', 'IIT Madras', 'IIT Kanpur', 'IIT Kharagpur', 'IIT Roorkee'],
            'NIT': ['NIT Trichy', 'NIT Surathkal', 'NIT Warangal', 'NIT Calicut', 'NIT Durgapur'],
            'Other': ['Delhi University', 'Mumbai University', 'BITS Pilani', 'VIT Vellore', 'SRM University',
                     'Pune University', 'Anna University', 'Manipal University', 'PSG Tech', 'SSN College']
        }

        self.feeder_companies = [
            'Microsoft', 'Amazon', 'Flipkart', 'Swiggy', 'Zomato', 'Paytm', 'Ola', 'Uber',
            'TCS', 'Infosys', 'Wipro', 'Accenture', 'Cognizant', 'HCL', 'Tech Mahindra',
            'Facebook', 'Adobe', 'Oracle', 'Salesforce', 'Goldman Sachs', 'Morgan Stanley',
            'Startups', 'Consulting', 'Banking', 'Other Tech'
        ]

        self.roles = ['Software Engineer', 'Data Engineer', 'Data Scientist', 'Product Manager',
                     'DevOps Engineer', 'Frontend Engineer', 'Backend Engineer', 'Full Stack Engineer']

        self.cities = ['Bangalore', 'Hyderabad', 'Mumbai', 'Gurgaon', 'Pune', 'Chennai']

    def generate_profile(self, profile_id):
        """Generate a single profile"""
        college_type = random.choices(['IIT', 'NIT', 'Other'], weights=[0.35, 0.25, 0.40])[0]
        college = random.choice(self.colleges[college_type])

        # Years of experience before Google (2-15 years)
        years_exp = random.randint(2, 15)

        # Number of companies before Google (1-4)
        num_companies = min(random.randint(1, 4), years_exp // 2 + 1)

        previous_companies = []
        current_year = 2024
        years_left = years_exp

        for i in range(num_companies):
            company = random.choice(self.feeder_companies)
            if i == num_companies - 1:  # Last company before Google
                years_at_company = years_left
            else:
                years_at_company = random.randint(1, min(4, years_left - (num_companies - i - 1)))

            previous_companies.append({
                'company': company,
                'role': random.choice(self.roles),
                'years': years_at_company,
                'start_year': current_year - years_left,
                'end_year': current_year - years_left + years_at_company
            })

            years_left -= years_at_company

        profile = {
            'profile_id': profile_id,
            'name': f'Googler_{profile_id}',
            'current_company': 'Google',
            'current_role': random.choice(self.roles),
            'location': random.choice(self.cities),
            'education': {
                'college': college,
                'college_type': college_type,
                'degree': random.choice(['B.Tech', 'B.E.', 'M.Tech', 'M.S.']),
                'graduation_year': current_year - years_exp - random.randint(0, 2)
            },
            'experience': {
                'total_years': years_exp,
                'years_at_google': random.randint(1, 5),
                'previous_companies': previous_companies
            },
            'scraped_at': datetime.now().isoformat()
        }

        return profile

    def scrape_profiles(self, num_profiles=1000):
        """Scrape/simulate multiple profiles"""
        profiles = []

        print(f"Generating {num_profiles} simulated profiles...")

        for i in range(1, num_profiles + 1):
            if i % 100 == 0:
                print(f"Generated {i} profiles...")

            profile = self.generate_profile(i)
            profiles.append(profile)

        return profiles

    def save_to_json(self, profiles, filename=None):
        """Save profiles to JSON file"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"googler_profiles_{timestamp}.json"

        filepath = os.path.join('../data/raw', filename)
        os.makedirs(os.path.dirname(filepath), exist_ok=True)

        with open(filepath, 'w') as f:
            json.dump(profiles, f, indent=2)

        print(f"Saved {len(profiles)} profiles to {filepath}")
        return filepath

if __name__ == "__main__":
    scraper = ProfileScraper()

    # Generate sample data
    profiles = scraper.scrape_profiles(num_profiles=500)

    # Save to raw data
    scraper.save_to_json(profiles)

    print("Profile scraping completed!")
