"""
PySpark Data Transformation for Google Career Analysis
Processes raw profile data and creates analytical datasets
"""

import os
import json
from pyspark.sql import SparkSession
from pyspark.sql.functions import *
from pyspark.sql.types import *
import logging

class CareerDataTransformer:
    def __init__(self):
        self.spark = SparkSession.builder \
            .appName("GoogleCareerAnalysis") \
            .config("spark.driver.memory", "2g") \
            .config("spark.executor.memory", "2g") \
            .getOrCreate()

        self.spark.sparkContext.setLogLevel("WARN")

        # Define schema for profile data
        self.profile_schema = StructType([
            StructField("profile_id", IntegerType(), True),
            StructField("name", StringType(), True),
            StructField("current_company", StringType(), True),
            StructField("current_role", StringType(), True),
            StructField("location", StringType(), True),
            StructField("education", StructType([
                StructField("college", StringType(), True),
                StructField("college_type", StringType(), True),
                StructField("degree", StringType(), True),
                StructField("graduation_year", IntegerType(), True)
            ]), True),
            StructField("experience", StructType([
                StructField("total_years", IntegerType(), True),
                StructField("years_at_google", IntegerType(), True),
                StructField("previous_companies", ArrayType(StructType([
                    StructField("company", StringType(), True),
                    StructField("role", StringType(), True),
                    StructField("years", IntegerType(), True),
                    StructField("start_year", IntegerType(), True),
                    StructField("end_year", IntegerType(), True)
                ])), True)
            ]), True),
            StructField("scraped_at", StringType(), True)
        ])

    def load_raw_data(self, input_path="../data/raw"):
        """Load raw JSON data from multiple sources"""
        print(f"Loading raw data from {input_path}")

        # Read JSON files
        json_files = []
        for root, dirs, files in os.walk(input_path):
            for file in files:
                if file.endswith('.json'):
                    json_files.append(os.path.join(root, file))

        if not json_files:
            raise ValueError(f"No JSON files found in {input_path}")

        print(f"Found {len(json_files)} JSON files")

        # Load and combine all JSON data
        all_profiles = []
        for json_file in json_files:
            with open(json_file, 'r') as f:
                data = json.load(f)
                if isinstance(data, list):
                    all_profiles.extend(data)
                else:
                    all_profiles.append(data)

        print(f"Loaded {len(all_profiles)} total profiles")

        # Convert to Spark DataFrame
        df = self.spark.createDataFrame(all_profiles, schema=self.profile_schema)
        return df

    def transform_education_data(self, df):
        """Transform and analyze education data"""
        print("Transforming education data...")

        education_df = df.select(
            col("profile_id"),
            col("education.college").alias("college"),
            col("education.college_type").alias("college_type"),
            col("education.degree").alias("degree"),
            col("education.graduation_year").alias("graduation_year")
        )

        # Add college ranking categories
        education_df = education_df.withColumn(
            "college_tier",
            when(col("college_type") == "IIT", "Tier_1_IIT")
            .when(col("college_type") == "NIT", "Tier_2_NIT")
            .otherwise("Tier_3_Others")
        )

        return education_df

    def transform_experience_data(self, df):
        """Transform and analyze experience data"""
        print("Transforming experience data...")

        # Explode previous companies array
        experience_df = df.select(
            col("profile_id"),
            col("current_role"),
            col("location"),
            col("experience.total_years").alias("total_years"),
            col("experience.years_at_google").alias("years_at_google"),
            explode(col("experience.previous_companies")).alias("prev_company")
        )

        # Extract previous company details
        experience_df = experience_df.select(
            col("profile_id"),
            col("current_role"),
            col("location"),
            col("total_years"),
            col("years_at_google"),
            col("prev_company.company").alias("prev_company"),
            col("prev_company.role").alias("prev_role"),
            col("prev_company.years").alias("years_at_company"),
            col("prev_company.start_year").alias("start_year"),
            col("prev_company.end_year").alias("end_year")
        )

        # Categorize feeder companies
        experience_df = experience_df.withColumn(
            "company_category",
            when(col("prev_company").isin(["Microsoft", "Amazon", "Facebook", "Adobe", "Oracle", "Salesforce"]), "Big_Tech")
            .when(col("prev_company").isin(["Flipkart", "Swiggy", "Zomato", "Paytm", "Ola", "Uber"]), "Indian_Unicorns")
            .when(col("prev_company").isin(["TCS", "Infosys", "Wipro", "Accenture", "Cognizant", "HCL", "Tech Mahindra"]), "Service_Companies")
            .when(col("prev_company").isin(["Goldman Sachs", "Morgan Stanley"]), "Finance")
            .when(col("prev_company") == "Startups", "Startups")
            .otherwise("Others")
        )

        return experience_df

    def create_career_analytics(self, education_df, experience_df):
        """Create analytical datasets for career insights"""
        print("Creating career analytics...")

        # Join education and experience data
        career_df = education_df.join(experience_df, "profile_id", "inner")

        # Create summary statistics
        college_distribution = education_df.groupBy("college_type") \
            .agg(count("*").alias("count")) \
            .withColumn("percentage", round((col("count") * 100.0 / sum("count").over()), 2))

        feeder_companies = experience_df.groupBy("company_category") \
            .agg(countDistinct("profile_id").alias("unique_profiles")) \
            .orderBy(desc("unique_profiles"))

        experience_by_role = career_df.groupBy("current_role") \
            .agg(
                avg("total_years").alias("avg_years_experience"),
                avg("years_at_google").alias("avg_years_at_google"),
                count("*").alias("count")
            )

        location_distribution = career_df.groupBy("location") \
            .agg(count("*").alias("count")) \
            .orderBy(desc("count"))

        return {
            "career_summary": career_df,
            "college_distribution": college_distribution,
            "feeder_companies": feeder_companies,
            "experience_by_role": experience_by_role,
            "location_distribution": location_distribution
        }

    def save_processed_data(self, analytics_dict, output_path="../data/processed"):
        """Save processed data to files"""
        print(f"Saving processed data to {output_path}")
        os.makedirs(output_path, exist_ok=True)

        for name, df in analytics_dict.items():
            # Save as Parquet for efficient storage
            parquet_path = os.path.join(output_path, f"{name}.parquet")
            df.coalesce(1).write.mode("overwrite").parquet(parquet_path)

            # Also save as CSV for easy viewing
            csv_path = os.path.join(output_path, f"{name}.csv")
            df.coalesce(1).write.mode("overwrite").option("header", "true").csv(csv_path)

            print(f"Saved {name}: {df.count()} records")

    def run_transformation_pipeline(self):
        """Run the complete transformation pipeline"""
        print("Starting PySpark transformation pipeline...")

        try:
            # Load raw data
            raw_df = self.load_raw_data()

            # Transform data
            education_df = self.transform_education_data(raw_df)
            experience_df = self.transform_experience_data(raw_df)

            # Create analytics
            analytics = self.create_career_analytics(education_df, experience_df)

            # Save processed data
            self.save_processed_data(analytics)

            print("Transformation pipeline completed successfully!")

            # Display summary statistics
            print("\n--- Summary Statistics ---")
            print("College Distribution:")
            analytics["college_distribution"].show()

            print("Top Feeder Company Categories:")
            analytics["feeder_companies"].show()

            print("Experience by Role:")
            analytics["experience_by_role"].show()

        except Exception as e:
            print(f"Error in transformation pipeline: {str(e)}")
            raise

        finally:
            self.spark.stop()

if __name__ == "__main__":
    transformer = CareerDataTransformer()
    transformer.run_transformation_pipeline()
