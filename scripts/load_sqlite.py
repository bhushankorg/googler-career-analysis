"""
SQLite Data Loading for Google Career Analysis
Loads processed data into SQLite database for querying and dashboard
"""

import sqlite3
import pandas as pd
import os
import json
from datetime import datetime

class SQLiteLoader:
    def __init__(self, db_path="../data/processed/googler_analytics.db"):
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.conn = sqlite3.connect(db_path)
        self.create_tables()

    def create_tables(self):
        """Create database tables"""
        print("Creating database tables...")

        # Profiles table
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS profiles (
                profile_id INTEGER PRIMARY KEY,
                name TEXT,
                current_company TEXT,
                current_role TEXT,
                location TEXT,
                total_years INTEGER,
                years_at_google INTEGER,
                scraped_at TEXT
            )
        """)

        # Education table
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS education (
                profile_id INTEGER,
                college TEXT,
                college_type TEXT,
                college_tier TEXT,
                degree TEXT,
                graduation_year INTEGER,
                FOREIGN KEY (profile_id) REFERENCES profiles (profile_id)
            )
        """)

        # Experience table
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS experience (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                profile_id INTEGER,
                company TEXT,
                role TEXT,
                years_at_company INTEGER,
                start_year INTEGER,
                end_year INTEGER,
                company_category TEXT,
                FOREIGN KEY (profile_id) REFERENCES profiles (profile_id)
            )
        """)

        # Analytics summary tables
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS college_stats (
                college_type TEXT PRIMARY KEY,
                count INTEGER,
                percentage REAL
            )
        """)

        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS feeder_companies (
                company_category TEXT PRIMARY KEY,
                unique_profiles INTEGER
            )
        """)

        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS role_experience (
                current_role TEXT PRIMARY KEY,
                avg_years_experience REAL,
                avg_years_at_google REAL,
                count INTEGER
            )
        """)

        self.conn.commit()
        print("Database tables created successfully!")

    def load_from_csv(self, csv_path, table_name):
        """Load data from CSV file into SQLite table"""
        if os.path.exists(csv_path):
            df = pd.read_csv(csv_path)
            df.to_sql(table_name, self.conn, if_exists='replace', index=False)
            print(f"Loaded {len(df)} records into {table_name}")
            return len(df)
        else:
            print(f"CSV file not found: {csv_path}")
            return 0

    def load_from_json(self, json_path="../data/raw"):
        """Load raw JSON data and insert into normalized tables"""
        print(f"Loading JSON data from {json_path}")

        # Find all JSON files
        json_files = []
        for root, dirs, files in os.walk(json_path):
            for file in files:
                if file.endswith('.json'):
                    json_files.append(os.path.join(root, file))

        profiles_data = []
        education_data = []
        experience_data = []

        for json_file in json_files:
            with open(json_file, 'r') as f:
                data = json.load(f)
                if isinstance(data, list):
                    profiles = data
                else:
                    profiles = [data]

                for profile in profiles:
                    # Extract profile data
                    profile_row = {
                        'profile_id': profile['profile_id'],
                        'name': profile['name'],
                        'current_company': profile['current_company'],
                        'current_role': profile['current_role'],
                        'location': profile['location'],
                        'total_years': profile['experience']['total_years'],
                        'years_at_google': profile['experience']['years_at_google'],
                        'scraped_at': profile['scraped_at']
                    }
                    profiles_data.append(profile_row)

                    # Extract education data
                    edu = profile['education']
                    college_tier = "Tier_1_IIT" if edu['college_type'] == "IIT" else \
                                  "Tier_2_NIT" if edu['college_type'] == "NIT" else "Tier_3_Others"

                    education_row = {
                        'profile_id': profile['profile_id'],
                        'college': edu['college'],
                        'college_type': edu['college_type'],
                        'college_tier': college_tier,
                        'degree': edu['degree'],
                        'graduation_year': edu['graduation_year']
                    }
                    education_data.append(education_row)

                    # Extract experience data
                    for exp in profile['experience']['previous_companies']:
                        # Categorize company
                        company = exp['company']
                        if company in ["Microsoft", "Amazon", "Facebook", "Adobe", "Oracle", "Salesforce"]:
                            category = "Big_Tech"
                        elif company in ["Flipkart", "Swiggy", "Zomato", "Paytm", "Ola", "Uber"]:
                            category = "Indian_Unicorns"
                        elif company in ["TCS", "Infosys", "Wipro", "Accenture", "Cognizant", "HCL", "Tech Mahindra"]:
                            category = "Service_Companies"
                        elif company in ["Goldman Sachs", "Morgan Stanley"]:
                            category = "Finance"
                        elif company == "Startups":
                            category = "Startups"
                        else:
                            category = "Others"

                        experience_row = {
                            'profile_id': profile['profile_id'],
                            'company': company,
                            'role': exp['role'],
                            'years_at_company': exp['years'],
                            'start_year': exp['start_year'],
                            'end_year': exp['end_year'],
                            'company_category': category
                        }
                        experience_data.append(experience_row)

        # Insert data into tables
        if profiles_data:
            pd.DataFrame(profiles_data).to_sql('profiles', self.conn, if_exists='replace', index=False)
            print(f"Loaded {len(profiles_data)} profiles")

        if education_data:
            pd.DataFrame(education_data).to_sql('education', self.conn, if_exists='replace', index=False)
            print(f"Loaded {len(education_data)} education records")

        if experience_data:
            pd.DataFrame(experience_data).to_sql('experience', self.conn, if_exists='replace', index=False)
            print(f"Loaded {len(experience_data)} experience records")

        self.conn.commit()

    def generate_analytics(self):
        """Generate and store analytics summaries"""
        print("Generating analytics...")

        # College distribution
        college_stats = pd.read_sql_query("""
            SELECT college_type, 
                   COUNT(*) as count,
                   ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM education), 2) as percentage
            FROM education 
            GROUP BY college_type
        """, self.conn)
        college_stats.to_sql('college_stats', self.conn, if_exists='replace', index=False)

        # Feeder companies
        feeder_stats = pd.read_sql_query("""
            SELECT company_category, 
                   COUNT(DISTINCT profile_id) as unique_profiles
            FROM experience 
            GROUP BY company_category
            ORDER BY unique_profiles DESC
        """, self.conn)
        feeder_stats.to_sql('feeder_companies', self.conn, if_exists='replace', index=False)

        # Role experience
        role_stats = pd.read_sql_query("""
            SELECT current_role,
                   ROUND(AVG(total_years), 2) as avg_years_experience,
                   ROUND(AVG(years_at_google), 2) as avg_years_at_google,
                   COUNT(*) as count
            FROM profiles
            GROUP BY current_role
        """, self.conn)
        role_stats.to_sql('role_experience', self.conn, if_exists='replace', index=False)

        self.conn.commit()
        print("Analytics generated and stored!")

    def load_processed_data(self, processed_path="../data/processed"):
        """Load processed CSV data from Spark transformation"""
        print(f"Loading processed data from {processed_path}")

        csv_files = {
            'college_distribution': 'college_stats',
            'feeder_companies': 'feeder_companies',
            'experience_by_role': 'role_experience'
        }

        for csv_name, table_name in csv_files.items():
            csv_path = os.path.join(processed_path, f"{csv_name}.csv")
            if os.path.exists(csv_path):
                # For Spark CSV output (which creates a directory), find the actual CSV file
                if os.path.isdir(csv_path):
                    for file in os.listdir(csv_path):
                        if file.endswith('.csv'):
                            csv_path = os.path.join(csv_path, file)
                            break

                if os.path.isfile(csv_path):
                    self.load_from_csv(csv_path, table_name)

    def create_views(self):
        """Create useful views for dashboard"""
        print("Creating database views...")

        # Career journey view
        self.conn.execute("""
            CREATE VIEW IF NOT EXISTS career_journey AS
            SELECT 
                p.profile_id,
                p.name,
                p.current_role,
                p.location,
                p.total_years,
                p.years_at_google,
                e.college,
                e.college_type,
                e.college_tier
            FROM profiles p
            JOIN education e ON p.profile_id = e.profile_id
        """)

        # Company transition view
        self.conn.execute("""
            CREATE VIEW IF NOT EXISTS company_transitions AS
            SELECT 
                p.profile_id,
                p.current_role,
                ex.company as previous_company,
                ex.company_category,
                ex.years_at_company,
                e.college_type
            FROM profiles p
            JOIN experience ex ON p.profile_id = ex.profile_id
            JOIN education e ON p.profile_id = e.profile_id
        """)

        self.conn.commit()
        print("Database views created!")

    def display_summary(self):
        """Display database summary"""
        print("\n--- Database Summary ---")

        # Table counts
        tables = ['profiles', 'education', 'experience']
        for table in tables:
            count = pd.read_sql_query(f"SELECT COUNT(*) as count FROM {table}", self.conn)
            print(f"{table}: {count['count'].iloc[0]} records")

        # Sample analytics
        print("\nCollege Distribution:")
        college_stats = pd.read_sql_query("SELECT * FROM college_stats", self.conn)
        print(college_stats)

        print("\nTop Feeder Companies:")
        feeder_stats = pd.read_sql_query("SELECT * FROM feeder_companies ORDER BY unique_profiles DESC LIMIT 5", self.conn)
        print(feeder_stats)

    def close(self):
        """Close database connection"""
        self.conn.close()

if __name__ == "__main__":
    loader = SQLiteLoader()

    try:
        # Load raw JSON data
        loader.load_from_json()

        # Try to load processed data if available
        loader.load_processed_data()

        # Generate analytics
        loader.generate_analytics()

        # Create views
        loader.create_views()

        # Display summary
        loader.display_summary()

        print("\nSQLite database loading completed!")
        print(f"Database saved at: {loader.db_path}")

    except Exception as e:
        print(f"Error loading data: {str(e)}")

    finally:
        loader.close()
