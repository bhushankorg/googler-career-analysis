# 📊 Google Career Path Analytics

A comprehensive data engineering project analyzing the career journeys of Googlers in India to uncover insights about educational backgrounds, feeder companies, and career progression patterns.

## 🎯 Project Goals

Answer key questions about Google career paths:
- Do most Googlers come from IIT/NIT or other colleges?
- What are the common feeder companies before Google?
- How many years of experience does it usually take to get into Google?
- What are the career paths for Data Engineers vs Software Engineers vs other roles?

## 🏗️ Architecture

This project implements a complete end-to-end data engineering pipeline:

```
Data Collection → Stream Ingestion → Storage → Transformation → Analytics → Visualization
     ↓               ↓                ↓           ↓              ↓            ↓
LinkedIn-like    Python/Kafka    File System   PySpark      SQLite     Streamlit
  Scraping       Simulation      Raw Data      ETL Jobs    Analytics   Dashboard
```

## 📁 Project Structure

```
googler-career-analysis/
├── data/
│   ├── raw/                    # Raw scraped/simulated data
│   └── processed/              # Cleaned and transformed data
├── scripts/
│   ├── scrape_profiles.py      # Data collection simulation
│   ├── simulate_stream.py      # Streaming data ingestion
│   ├── transform_spark.py      # PySpark transformation jobs
│   └── load_sqlite.py         # Database loading and analytics
├── dashboard/
│   └── app.py                 # Streamlit visualization dashboard
├── README.md
├── requirements.txt
└── docker-compose.yml         # Optional: Kafka + DataHub setup
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Java 8+ (for PySpark)
- Git

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/googler-career-analysis.git
   cd googler-career-analysis
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the data pipeline**
   ```bash
   # Step 1: Generate sample data
   cd scripts
   python scrape_profiles.py
   
   # Step 2: Simulate streaming (optional)
   python simulate_stream.py
   
   # Step 3: Transform data with PySpark
   python transform_spark.py
   
   # Step 4: Load into SQLite
   python load_sqlite.py
   ```

4. **Launch the dashboard**
   ```bash
   cd ../dashboard
   streamlit run app.py
   ```

## 📊 Dashboard Features

The Streamlit dashboard provides interactive visualizations:

- **Educational Background Analysis**: IIT/NIT vs Other colleges distribution
- **Feeder Company Insights**: Top companies that lead to Google careers
- **Experience Patterns**: Years of experience by role and background
- **Geographic Distribution**: City-wise analysis of Googlers
- **Career Journey Mapping**: Transition pathways and patterns

## 🔧 Pipeline Components

### 1. Data Collection (`scrape_profiles.py`)
- Simulates LinkedIn profile scraping
- Generates realistic career data for 500+ profiles
- Includes education, experience, and company history

### 2. Stream Processing (`simulate_stream.py`)
- Mimics real-time data ingestion
- Supports batch and Kafka-like streaming modes
- Generates timestamped data batches

### 3. Data Transformation (`transform_spark.py`)
- PySpark-based ETL processing
- Data cleaning and normalization
- Feature engineering for analytics
- Generates analytical datasets

### 4. Data Storage (`load_sqlite.py`)
- Loads data into SQLite database
- Creates normalized table structure
- Generates pre-computed analytics
- Provides database views for querying

### 5. Visualization (`dashboard/app.py`)
- Interactive Streamlit dashboard
- Real-time filtering and exploration
- Multiple chart types and insights
- Export capabilities

## 📈 Key Insights Generated

- **College Distribution**: Percentage breakdown of IIT/NIT/Other graduates
- **Feeder Analysis**: Top company categories feeding into Google
- **Experience Metrics**: Average years of experience by role
- **Career Pathways**: Common transition patterns to Google
- **Geographic Trends**: Location-based hiring patterns

## 🛠️ Technical Stack

- **Data Processing**: PySpark, Pandas
- **Database**: SQLite, SQL
- **Streaming**: Python (Kafka simulation)
- **Visualization**: Streamlit, Plotly
- **Infrastructure**: Docker (optional)
- **Languages**: Python, SQL

## 📋 Data Schema

### Profiles Table
- `profile_id`, `name`, `current_company`, `current_role`
- `location`, `total_years`, `years_at_google`

### Education Table
- `profile_id`, `college`, `college_type`, `degree`
- `graduation_year`, `college_tier`

### Experience Table
- `profile_id`, `company`, `role`, `years_at_company`
- `start_year`, `end_year`, `company_category`

## 🚀 Advanced Features

### Optional: Kafka & DataHub Setup
```bash
# Start Kafka and DataHub with Docker
docker-compose up -d

# Register data lineage with DataHub
python scripts/register_metadata.py
```

### Batch Processing
- Scheduled data updates
- Incremental data loading
- Data quality monitoring

### Real-time Analytics
- Streaming analytics with Kafka
- Real-time dashboard updates
- Event-driven processing

## 📊 Sample Analytics

**College Distribution:**
- IIT: 35%
- NIT: 25% 
- Others: 40%

**Top Feeder Companies:**
1. Big Tech (Microsoft, Amazon, etc.)
2. Indian Unicorns (Flipkart, Swiggy, etc.)
3. Service Companies (TCS, Infosys, etc.)

**Average Experience:**
- Software Engineers: 6.2 years
- Data Engineers: 5.8 years
- Data Scientists: 7.1 years

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests and documentation
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Data simulation inspired by real LinkedIn patterns
- Built for educational and portfolio purposes
- Not affiliated with Google Inc.

## 📧 Contact

For questions or collaborations:
- **Email**: your.email@example.com
- **LinkedIn**: linkedin.com/in/yourprofile
- **GitHub**: github.com/yourusername

---

**⭐ Star this repository if you found it helpful!**
