"""
Streaming Data Simulation for Google Career Analysis
Simulates real-time profile data ingestion using Kafka-like streaming
"""

import json
import time
import random
from datetime import datetime
import os
from scrape_profiles import ProfileScraper

class StreamSimulator:
    def __init__(self, output_dir="../data/raw/stream"):
        self.output_dir = output_dir
        self.scraper = ProfileScraper()
        os.makedirs(output_dir, exist_ok=True)

    def simulate_streaming_ingestion(self, duration_minutes=5, profiles_per_batch=10, interval_seconds=30):
        """
        Simulate streaming data ingestion

        Args:
            duration_minutes: How long to run the simulation
            profiles_per_batch: Number of profiles per batch
            interval_seconds: Time between batches
        """
        print(f"Starting streaming simulation for {duration_minutes} minutes...")
        print(f"Generating {profiles_per_batch} profiles every {interval_seconds} seconds")

        start_time = datetime.now()
        batch_number = 1
        total_profiles = 0

        while (datetime.now() - start_time).total_seconds() < (duration_minutes * 60):
            # Generate batch of profiles
            batch_profiles = []
            base_id = (batch_number - 1) * profiles_per_batch

            for i in range(profiles_per_batch):
                profile = self.scraper.generate_profile(base_id + i + 1)
                # Add streaming metadata
                profile['stream_metadata'] = {
                    'batch_id': batch_number,
                    'ingestion_timestamp': datetime.now().isoformat(),
                    'source': 'linkedin_api_simulation'
                }
                batch_profiles.append(profile)

            # Save batch to file
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            batch_filename = f"batch_{batch_number:04d}_{timestamp}.json"
            batch_filepath = os.path.join(self.output_dir, batch_filename)

            with open(batch_filepath, 'w') as f:
                json.dump(batch_profiles, f, indent=2)

            total_profiles += len(batch_profiles)
            print(f"Batch {batch_number}: Saved {len(batch_profiles)} profiles to {batch_filename}")

            batch_number += 1

            # Wait for next batch
            time.sleep(interval_seconds)

        print(f"Streaming simulation completed!")
        print(f"Total batches: {batch_number - 1}")
        print(f"Total profiles: {total_profiles}")

        return batch_number - 1, total_profiles

    def simulate_kafka_like_streaming(self, num_messages=100, delay_range=(1, 5)):
        """
        Simulate Kafka-like message streaming with variable delays
        """
        print(f"Simulating Kafka-like streaming with {num_messages} messages...")

        messages_dir = os.path.join(self.output_dir, "kafka_simulation")
        os.makedirs(messages_dir, exist_ok=True)

        for i in range(1, num_messages + 1):
            # Generate single profile as message
            profile = self.scraper.generate_profile(i)

            # Add Kafka-like metadata
            message = {
                'key': f'profile_{i}',
                'value': profile,
                'timestamp': datetime.now().isoformat(),
                'partition': random.randint(0, 3),
                'offset': i,
                'topic': 'googler_profiles'
            }

            # Save individual message
            message_file = os.path.join(messages_dir, f"message_{i:05d}.json")
            with open(message_file, 'w') as f:
                json.dump(message, f, indent=2)

            if i % 10 == 0:
                print(f"Processed {i} messages...")

            # Variable delay to simulate real streaming
            delay = random.uniform(*delay_range)
            time.sleep(delay)

        print(f"Kafka simulation completed! {num_messages} messages generated.")

if __name__ == "__main__":
    simulator = StreamSimulator()

    print("Choose simulation mode:")
    print("1. Batch streaming (5 minutes)")
    print("2. Kafka-like messaging (100 messages)")
    print("3. Both")

    choice = input("Enter choice (1-3): ").strip()

    if choice == "1" or choice == "3":
        print("\n--- Starting Batch Streaming Simulation ---")
        simulator.simulate_streaming_ingestion()

    if choice == "2" or choice == "3":
        print("\n--- Starting Kafka-like Streaming Simulation ---")
        simulator.simulate_kafka_like_streaming()

    print("\nStreaming simulation completed!")
