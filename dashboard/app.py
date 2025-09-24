"""
Streamlit Dashboard for Google Career Path Analytics
Interactive visualization of Googler career journeys and insights
"""

import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os

class CareerAnalyticsDashboard:
    def __init__(self, db_path="../data/processed/googler_analytics.db"):
        self.db_path = db_path
        self.setup_page_config()

    def setup_page_config(self):
        """Configure Streamlit page"""
        st.set_page_config(
            page_title="Google Career Path Analytics",
            page_icon="🏢",
            layout="wide",
            initial_sidebar_state="expanded"
        )

    def get_database_connection(self):
        """Get database connection"""
        if not os.path.exists(self.db_path):
            st.error(f"Database not found at {self.db_path}")
            st.info("Please run the data pipeline first to generate the database.")
            return None
        return sqlite3.connect(self.db_path)

    def load_data(self):
        """Load data from SQLite database"""
        conn = self.get_database_connection()
        if conn is None:
            return None

        try:
            # Load main datasets
            data = {}

            # College statistics
            data['college_stats'] = pd.read_sql_query(
                "SELECT * FROM college_stats ORDER BY percentage DESC", conn
            )

            # Feeder companies
            data['feeder_companies'] = pd.read_sql_query(
                "SELECT * FROM feeder_companies ORDER BY unique_profiles DESC", conn
            )

            # Role experience
            data['role_experience'] = pd.read_sql_query(
                "SELECT * FROM role_experience ORDER BY avg_years_experience DESC", conn
            )

            # Career journey data
            data['career_journey'] = pd.read_sql_query(
                "SELECT * FROM career_journey", conn
            )

            # Company transitions
            data['company_transitions'] = pd.read_sql_query(
                "SELECT * FROM company_transitions", conn
            )

            # Location distribution
            data['location_stats'] = pd.read_sql_query("""
                SELECT location, COUNT(*) as count 
                FROM profiles 
                GROUP BY location 
                ORDER BY count DESC
            """, conn)

            return data

        except Exception as e:
            st.error(f"Error loading data: {str(e)}")
            return None
        finally:
            conn.close()

    def render_header(self):
        """Render dashboard header"""
        st.title("📊 Google Career Path Analytics")
        st.markdown("""
        **Analyzing the career journeys of Googlers in India**
        
        This dashboard provides insights into:
        - Educational backgrounds (IIT/NIT vs Others)
        - Feeder companies before Google
        - Experience patterns by role
        - Career transition pathways
        """)
        st.divider()

    def render_key_metrics(self, data):
        """Render key metrics row"""
        if data is None:
            return

        st.subheader("🎯 Key Insights")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            total_profiles = len(data['career_journey'])
            st.metric("Total Profiles", f"{total_profiles:,}")

        with col2:
            iit_percentage = data['college_stats'][data['college_stats']['college_type'] == 'IIT']['percentage'].iloc[0] if not data['college_stats'][data['college_stats']['college_type'] == 'IIT'].empty else 0
            st.metric("IIT Graduates", f"{iit_percentage:.1f}%")

        with col3:
            avg_experience = data['role_experience']['avg_years_experience'].mean()
            st.metric("Avg. Experience", f"{avg_experience:.1f} years")

        with col4:
            top_feeder = data['feeder_companies'].iloc[0]['company_category'] if not data['feeder_companies'].empty else "N/A"
            st.metric("Top Feeder Category", top_feeder)

    def render_college_analysis(self, data):
        """Render college background analysis"""
        st.subheader("🎓 Educational Background Analysis")

        col1, col2 = st.columns(2)

        with col1:
            # College type distribution pie chart
            fig_pie = px.pie(
                data['college_stats'],
                values='count',
                names='college_type',
                title="Distribution by College Type",
                color_discrete_map={
                    'IIT': '#ff7f0e',
                    'NIT': '#2ca02c',
                    'Other': '#1f77b4'
                }
            )
            fig_pie.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(fig_pie, use_container_width=True)

        with col2:
            # College type bar chart
            fig_bar = px.bar(
                data['college_stats'],
                x='college_type',
                y='percentage',
                title="Percentage by College Type",
                text='percentage',
                color='college_type',
                color_discrete_map={
                    'IIT': '#ff7f0e',
                    'NIT': '#2ca02c',
                    'Other': '#1f77b4'
                }
            )
            fig_bar.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
            fig_bar.update_layout(showlegend=False)
            st.plotly_chart(fig_bar, use_container_width=True)

        # Detailed breakdown
        st.markdown("### 📋 Detailed Breakdown")
        st.dataframe(data['college_stats'], use_container_width=True)

    def render_feeder_analysis(self, data):
        """Render feeder company analysis"""
        st.subheader("🏢 Feeder Company Analysis")

        col1, col2 = st.columns(2)

        with col1:
            # Top feeder categories
            fig_feeder = px.bar(
                data['feeder_companies'].head(8),
                x='unique_profiles',
                y='company_category',
                orientation='h',
                title="Top Feeder Company Categories",
                text='unique_profiles'
            )
            fig_feeder.update_traces(textposition='outside')
            fig_feeder.update_layout(yaxis={'categoryorder': 'total ascending'})
            st.plotly_chart(fig_feeder, use_container_width=True)

        with col2:
            # Experience vs College Type
            college_feeder = pd.merge(
                data['company_transitions'],
                data['career_journey'][['profile_id', 'college_type']],
                on='profile_id'
            )

            college_company_stats = college_feeder.groupby(['college_type', 'company_category']).size().reset_index(name='count')

            fig_heatmap = px.density_heatmap(
                college_company_stats,
                x='company_category',
                y='college_type',
                z='count',
                title="College Type vs Feeder Companies Heatmap",
                text_auto=True
            )
            st.plotly_chart(fig_heatmap, use_container_width=True)

        # Detailed table
        st.markdown("### 📊 Company Category Statistics")
        st.dataframe(data['feeder_companies'], use_container_width=True)

    def render_experience_analysis(self, data):
        """Render experience pattern analysis"""
        st.subheader("⏱️ Experience Pattern Analysis")

        col1, col2 = st.columns(2)

        with col1:
            # Experience by role
            fig_exp = px.scatter(
                data['role_experience'],
                x='avg_years_experience',
                y='avg_years_at_google',
                size='count',
                color='current_role',
                title="Experience Patterns by Role",
                labels={
                    'avg_years_experience': 'Avg Years Before Google',
                    'avg_years_at_google': 'Avg Years at Google'
                }
            )
            st.plotly_chart(fig_exp, use_container_width=True)

        with col2:
            # Role distribution
            fig_role = px.bar(
                data['role_experience'].sort_values('count', ascending=True),
                x='count',
                y='current_role',
                orientation='h',
                title="Number of Profiles by Role",
                text='count'
            )
            fig_role.update_traces(textposition='outside')
            st.plotly_chart(fig_role, use_container_width=True)

        # Experience breakdown table
        st.markdown("### 📈 Experience Breakdown by Role")
        exp_display = data['role_experience'].copy()
        exp_display['avg_years_experience'] = exp_display['avg_years_experience'].round(1)
        exp_display['avg_years_at_google'] = exp_display['avg_years_at_google'].round(1)
        st.dataframe(exp_display, use_container_width=True)

    def render_location_analysis(self, data):
        """Render location analysis"""
        st.subheader("📍 Geographic Distribution")

        col1, col2 = st.columns(2)

        with col1:
            # Location pie chart
            fig_location = px.pie(
                data['location_stats'],
                values='count',
                names='location',
                title="Googlers by City"
            )
            st.plotly_chart(fig_location, use_container_width=True)

        with col2:
            # Location bar chart
            fig_location_bar = px.bar(
                data['location_stats'],
                x='location',
                y='count',
                title="City-wise Distribution",
                text='count'
            )
            fig_location_bar.update_traces(textposition='outside')
            fig_location_bar.update_xaxes(tickangle=45)
            st.plotly_chart(fig_location_bar, use_container_width=True)

    def render_filters_sidebar(self, data):
        """Render sidebar filters"""
        st.sidebar.header("🔍 Filters")

        # Role filter
        all_roles = ['All'] + list(data['career_journey']['current_role'].unique())
        selected_role = st.sidebar.selectbox("Filter by Role", all_roles)

        # College type filter
        all_college_types = ['All'] + list(data['career_journey']['college_type'].unique())
        selected_college = st.sidebar.selectbox("Filter by College Type", all_college_types)

        # Experience range
        min_exp, max_exp = st.sidebar.slider(
            "Years of Experience Range",
            min_value=int(data['career_journey']['total_years'].min()),
            max_value=int(data['career_journey']['total_years'].max()),
            value=(int(data['career_journey']['total_years'].min()),
                   int(data['career_journey']['total_years'].max()))
        )

        return {
            'role': selected_role,
            'college_type': selected_college,
            'experience_range': (min_exp, max_exp)
        }

    def apply_filters(self, data, filters):
        """Apply filters to data"""
        filtered_data = data['career_journey'].copy()

        if filters['role'] != 'All':
            filtered_data = filtered_data[filtered_data['current_role'] == filters['role']]

        if filters['college_type'] != 'All':
            filtered_data = filtered_data[filtered_data['college_type'] == filters['college_type']]

        filtered_data = filtered_data[
            (filtered_data['total_years'] >= filters['experience_range'][0]) &
            (filtered_data['total_years'] <= filters['experience_range'][1])
        ]

        return filtered_data

    def render_insights(self, data):
        """Render key insights section"""
        st.subheader("💡 Key Insights")

        insights = []

        # IIT/NIT insights
        iit_pct = data['college_stats'][data['college_stats']['college_type'] == 'IIT']['percentage'].iloc[0] if not data['college_stats'][data['college_stats']['college_type'] == 'IIT'].empty else 0
        nit_pct = data['college_stats'][data['college_stats']['college_type'] == 'NIT']['percentage'].iloc[0] if not data['college_stats'][data['college_stats']['college_type'] == 'NIT'].empty else 0
        other_pct = 100 - iit_pct - nit_pct

        insights.append(f"🎓 **Education**: {iit_pct:.1f}% IIT, {nit_pct:.1f}% NIT, {other_pct:.1f}% Other colleges")

        # Top feeder company
        if not data['feeder_companies'].empty:
            top_feeder = data['feeder_companies'].iloc[0]
            insights.append(f"🏢 **Top Feeder**: {top_feeder['company_category']} ({top_feeder['unique_profiles']} profiles)")

        # Average experience
        avg_exp = data['role_experience']['avg_years_experience'].mean()
        insights.append(f"⏱️ **Experience**: Average {avg_exp:.1f} years before joining Google")

        # Most common role
        if not data['role_experience'].empty:
            top_role = data['role_experience'].loc[data['role_experience']['count'].idxmax()]
            insights.append(f"👨‍💻 **Popular Role**: {top_role['current_role']} ({top_role['count']} profiles)")

        for insight in insights:
            st.markdown(insight)

    def run(self):
        """Run the dashboard"""
        self.render_header()

        # Load data
        data = self.load_data()
        if data is None:
            st.stop()

        # Render sidebar filters
        filters = self.render_filters_sidebar(data)

        # Apply filters (for future use in detailed views)
        filtered_data = self.apply_filters(data, filters)

        # Show filter summary
        if filters['role'] != 'All' or filters['college_type'] != 'All':
            st.info(f"Showing filtered data: {len(filtered_data)} profiles")

        # Render main content
        self.render_key_metrics(data)
        self.render_insights(data)

        st.divider()

        # Render analysis sections
        self.render_college_analysis(data)
        st.divider()

        self.render_feeder_analysis(data)
        st.divider()

        self.render_experience_analysis(data)
        st.divider()

        self.render_location_analysis(data)

        # Footer
        st.markdown("---")
        st.markdown("📊 **Google Career Path Analytics** | Built with Streamlit & SQLite")

if __name__ == "__main__":
    dashboard = CareerAnalyticsDashboard()
    dashboard.run()
