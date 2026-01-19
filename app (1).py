import streamlit as st
import sqlite3
import pandas as pd
import json
from datetime import datetime, date
import uuid
import hashlib
import os

# Configure Streamlit page
st.set_page_config(
    page_title="Hammond PD Detective Case Management",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Database setup
def init_database():
    conn = sqlite3.connect('detective_cases.db')
    cursor = conn.cursor()
    
    # Create cases table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS cases (
            id TEXT PRIMARY KEY,
            case_number TEXT UNIQUE NOT NULL,
            date_assigned DATE NOT NULL,
            crime_location TEXT NOT NULL,
            crime_type TEXT NOT NULL,
            felony_level TEXT NOT NULL,
            victim_info TEXT,
            suspect_info TEXT,
            witness_info TEXT,
            reporting_officer TEXT NOT NULL,
            status TEXT DEFAULT 'Open',
            notes TEXT,
            evidence_log TEXT,
            investigation_plan TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create investigation_steps table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS investigation_steps (
            id TEXT PRIMARY KEY,
            case_id TEXT,
            step_description TEXT NOT NULL,
            priority TEXT NOT NULL,
            status TEXT DEFAULT 'Pending',
            assigned_date DATE,
            due_date DATE,
            completed_date DATE,
            notes TEXT,
            FOREIGN KEY (case_id) REFERENCES cases (id)
        )
    ''')
    
    conn.commit()
    conn.close()

# Indiana Crime Categories (Level 6 felonies and higher, excluding specified types)
INDIANA_CRIMES = {
    "Level 6 Felonies": [
        "Auto Theft (non-vehicle related)",
        "Residential Entry", 
        "Criminal Confinement (basic)",
        "Battery (against disabled person)",
        "Criminal Mischief (over $750)",
        "Arson (property damage $250-$5000)",
        "Theft (over $750)"
    ],
    "Level 5 Felonies": [
        "Involuntary Manslaughter",
        "Battery with Deadly Weapon",
        "Criminal Confinement (with weapon)",
        "Kidnapping",
        "Robbery (basic)",
        "Arson (causing bodily injury)",
        "Aggravated Battery"
    ],
    "Level 4 Felonies": [
        "Arson (causing bodily injury)",
        "Child Solicitation",
        "Criminal Confinement (moderate bodily injury)",
        "Robbery (with pharmacy)",
        "Rape (without aggravating factors)",
        "Sexual Battery"
    ],
    "Level 3 Felonies": [
        "Aggravated Battery",
        "Rape (without force)",
        "Robbery (with deadly weapon)",
        "Criminal Confinement (serious bodily injury)",
        "Kidnapping (with weapon)",
        "Arson (serious bodily injury)"
    ],
    "Level 2 Felonies": [
        "Voluntary Manslaughter",
        "Robbery (serious bodily injury)",
        "Criminal Confinement (as hostage)",
        "Rape (with aggravating factors)",
        "Kidnapping (serious injury)",
        "Arson (Level 2)"
    ],
    "Level 1 Felonies": [
        "Murder (certain cases)",
        "Child Molestation (aggravated)",
        "Rape (most serious)",
        "Kidnapping (Level 1)",
        "Robbery (Level 1)"
    ],
    "Murder": [
        "Intentional Homicide",
        "Murder (first degree)"
    ]
}

# Investigation guidance based on crime type
INVESTIGATION_GUIDANCE = {
    "Homicide/Murder": {
        "immediate_steps": [
            "Secure crime scene perimeter",
            "Call for CSI and coroner",
            "Identify and separate witnesses",
            "Establish timeline of events",
            "Canvas neighborhood for additional witnesses/cameras"
        ],
        "evidence_priorities": [
            "Preserve body position and scene",
            "Collect physical evidence (weapons, blood, DNA)",
            "Document scene with photos/video",
            "Collect surveillance footage",
            "Secure victim's personal effects"
        ],
        "interview_strategy": [
            "Interview witnesses separately",
            "Conduct formal interviews at station",
            "Focus on victim's last known activities",
            "Identify potential suspects and motives",
            "Check victim's social media and communications"
        ]
    },
    "Robbery": {
        "immediate_steps": [
            "Get medical attention for victims",
            "Broadcast suspect description",
            "Secure surveillance footage",
            "Canvas area for witnesses",
            "Check for similar recent crimes"
        ],
        "evidence_priorities": [
            "Collect surveillance video",
            "Process for fingerprints",
            "Document stolen items",
            "Collect DNA evidence if available",
            "Check for weapon evidence"
        ],
        "interview_strategy": [
            "Interview victims about suspect details",
            "Get detailed description of events",
            "Ask about any unusual behavior before crime",
            "Check if victim knew suspect",
            "Review victim's routine and patterns"
        ]
    },
    "Assault/Battery": {
        "immediate_steps": [
            "Ensure victim receives medical care",
            "Photograph injuries",
            "Separate involved parties",
            "Identify relationship between parties",
            "Check for weapons used"
        ],
        "evidence_priorities": [
            "Document all injuries with photos",
            "Collect any weapons used",
            "Preserve clothing with blood/DNA",
            "Get medical records",
            "Check for surveillance footage"
        ],
        "interview_strategy": [
            "Interview victim about relationship to suspect",
            "Get detailed account of incident",
            "Ask about prior incidents",
            "Interview witnesses separately",
            "Check for history of domestic violence"
        ]
    },
    "Sexual Assault": {
        "immediate_steps": [
            "Ensure victim safety and medical care",
            "Contact SANE nurse",
            "Preserve crime scene",
            "Collect victim's clothing",
            "Document injuries"
        ],
        "evidence_priorities": [
            "Sexual assault kit collection",
            "Preserve all clothing",
            "Document injuries with photos",
            "Collect DNA evidence",
            "Secure location of assault"
        ],
        "interview_strategy": [
            "Use trauma-informed interviewing",
            "Allow victim to tell story in own words",
            "Ask about suspect details",
            "Document exact quotes",
            "Follow up with additional interviews as needed"
        ]
    },
    "Arson": {
        "immediate_steps": [
            "Ensure fire is completely extinguished",
            "Secure scene from contamination",
            "Call fire investigator",
            "Interview fire department personnel",
            "Look for accelerant evidence"
        ],
        "evidence_priorities": [
            "Collect accelerant samples",
            "Document burn patterns",
            "Look for ignition sources",
            "Collect debris samples",
            "Check for surveillance footage"
        ],
        "interview_strategy": [
            "Interview property owner",
            "Ask about recent conflicts",
            "Check financial situation",
            "Interview neighbors about suspicious activity",
            "Review insurance policies"
        ]
    }
}

def get_investigation_plan(crime_type):
    """Generate investigation plan based on crime type"""
    # Find the most relevant guidance
    guidance_key = None
    for key in INVESTIGATION_GUIDANCE.keys():
        if any(word in crime_type.lower() for word in key.lower().split('/')):
            guidance_key = key
            break
    
    if not guidance_key:
        # Default guidance for other crimes
        return {
            "immediate_steps": [
                "Secure crime scene",
                "Interview victims and witnesses",
                "Collect physical evidence",
                "Document scene thoroughly",
                "Check for surveillance footage"
            ],
            "evidence_priorities": [
                "Photograph scene and evidence",
                "Collect physical evidence",
                "Document witness statements",
                "Preserve digital evidence",
                "Maintain chain of custody"
            ],
            "interview_strategy": [
                "Interview victims first",
                "Separate witnesses for individual interviews",
                "Ask open-ended questions",
                "Document all statements",
                "Follow up with additional questions"
            ]
        }
    
    return INVESTIGATION_GUIDANCE[guidance_key]

def add_case():
    st.header("🆕 Add New Case")
    
    with st.form("new_case_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            case_number = st.text_input("Case Number*", placeholder="2026-001234")
            date_assigned = st.date_input("Date Assigned*", value=date.today())
            crime_location = st.text_input("Crime Location*", placeholder="123 Main St, Hammond, IN")
            reporting_officer = st.text_input("Reporting Officer*", placeholder="Officer Smith, Badge #123")
        
        with col2:
            # Crime type selection
            felony_level = st.selectbox("Felony Level*", list(INDIANA_CRIMES.keys()))
            crime_type = st.selectbox("Specific Crime Type*", INDIANA_CRIMES[felony_level])
            status = st.selectbox("Case Status", ["Open", "Under Investigation", "Pending", "Closed"])
        
        st.subheader("👥 People Involved")
        col3, col4, col5 = st.columns(3)
        
        with col3:
            victim_info = st.text_area("Victim Information", 
                placeholder="Name: John Doe\nAge: 35\nAddress: 456 Oak St\nPhone: (219) 555-0123\nRelationship: N/A")
        
        with col4:
            suspect_info = st.text_area("Suspect Information", 
                placeholder="Name: Unknown\nDescription: Male, 6'0\", brown hair\nLast seen: Main St area\nVehicle: Blue sedan\nKnown associates: None")
        
        with col5:
            witness_info = st.text_area("Witness Information", 
                placeholder="Name: Jane Smith\nAddress: 789 Pine St\nPhone: (219) 555-0456\nWhat they saw: Heard shouting")
        
        notes = st.text_area("Initial Notes", 
            placeholder="Initial observations, preliminary findings, important details...")
        
        submitted = st.form_submit_button("Create Case", type="primary")
        
        if submitted:
            if case_number and date_assigned and crime_location and crime_type and reporting_officer:
                case_id = str(uuid.uuid4())
                
                conn = sqlite3.connect('detective_cases.db')
                cursor = conn.cursor()
                
                try:
                    cursor.execute('''
                        INSERT INTO cases (id, case_number, date_assigned, crime_location, crime_type, 
                                         felony_level, victim_info, suspect_info, witness_info, 
                                         reporting_officer, status, notes)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (case_id, case_number, date_assigned, crime_location, crime_type, 
                          felony_level, victim_info, suspect_info, witness_info, 
                          reporting_officer, status, notes))
                    
                    # Generate initial investigation plan
                    plan = get_investigation_plan(crime_type)
                    
                    # Add investigation steps
                    for i, step in enumerate(plan["immediate_steps"]):
                        step_id = str(uuid.uuid4())
                        cursor.execute('''
                            INSERT INTO investigation_steps (id, case_id, step_description, priority, assigned_date)
                            VALUES (?, ?, ?, ?, ?)
                        ''', (step_id, case_id, step, "High", date.today()))
                    
                    for i, step in enumerate(plan["evidence_priorities"]):
                        step_id = str(uuid.uuid4())
                        cursor.execute('''
                            INSERT INTO investigation_steps (id, case_id, step_description, priority, assigned_date)
                            VALUES (?, ?, ?, ?, ?)
                        ''', (step_id, case_id, step, "Medium", date.today()))
                    
                    conn.commit()
                    st.success(f"✅ Case {case_number} created successfully!")
                    st.rerun()
                    
                except sqlite3.IntegrityError:
                    st.error("❌ Case number already exists. Please use a unique case number.")
                finally:
                    conn.close()
            else:
                st.error("❌ Please fill in all required fields marked with *")

def view_cases():
    st.header("📋 Case Management")
    
    conn = sqlite3.connect('detective_cases.db')
    
    # Get all cases
    cases_df = pd.read_sql_query("SELECT * FROM cases ORDER BY date_assigned DESC", conn)
    
    if cases_df.empty:
        st.info("No cases found. Add your first case using the 'Add New Case' section.")
        conn.close()
        return
    
    # Filters
    col1, col2, col3 = st.columns(3)
    with col1:
        status_filter = st.selectbox("Filter by Status", ["All"] + list(cases_df['status'].unique()))
    with col2:
        felony_filter = st.selectbox("Filter by Felony Level", ["All"] + list(cases_df['felony_level'].unique()))
    with col3:
        search_term = st.text_input("Search Cases", placeholder="Case number, location, crime type...")
    
    # Apply filters
    filtered_df = cases_df.copy()
    if status_filter != "All":
        filtered_df = filtered_df[filtered_df['status'] == status_filter]
    if felony_filter != "All":
        filtered_df = filtered_df[filtered_df['felony_level'] == felony_filter]
    if search_term:
        mask = (
            filtered_df['case_number'].str.contains(search_term, case=False, na=False) |
            filtered_df['crime_location'].str.contains(search_term, case=False, na=False) |
            filtered_df['crime_type'].str.contains(search_term, case=False, na=False)
        )
        filtered_df = filtered_df[mask]
    
    # Display cases
    st.subheader(f"📊 Cases ({len(filtered_df)} found)")
    
    for _, case in filtered_df.iterrows():
        with st.expander(f"🔍 {case['case_number']} - {case['crime_type']} ({case['status']})"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.write(f"**Date Assigned:** {case['date_assigned']}")
                st.write(f"**Location:** {case['crime_location']}")
                st.write(f"**Crime Type:** {case['crime_type']}")
                st.write(f"**Felony Level:** {case['felony_level']}")
                st.write(f"**Reporting Officer:** {case['reporting_officer']}")
                st.write(f"**Status:** {case['status']}")
            
            with col2:
                if case['victim_info']:
                    st.write("**Victim Info:**")
                    st.text(case['victim_info'])
                if case['suspect_info']:
                    st.write("**Suspect Info:**")
                    st.text(case['suspect_info'])
                if case['witness_info']:
                    st.write("**Witness Info:**")
                    st.text(case['witness_info'])
            
            if case['notes']:
                st.write("**Notes:**")
                st.text(case['notes'])
            
            # Investigation steps
            steps_df = pd.read_sql_query(
                "SELECT * FROM investigation_steps WHERE case_id = ? ORDER BY assigned_date",
                conn, params=(case['id'],)
            )
            
            if not steps_df.empty:
                st.write("**Investigation Steps:**")
                for _, step in steps_df.iterrows():
                    status_emoji = "✅" if step['status'] == "Completed" else "⏳" if step['status'] == "In Progress" else "📋"
                    priority_color = "🔴" if step['priority'] == "High" else "🟡" if step['priority'] == "Medium" else "🟢"
                    st.write(f"{status_emoji} {priority_color} {step['step_description']} ({step['status']})")
            
            # Action buttons
            col_a, col_b, col_c = st.columns(3)
            with col_a:
                if st.button(f"Edit Case", key=f"edit_{case['id']}"):
                    st.session_state.edit_case_id = case['id']
            with col_b:
                if st.button(f"Investigation Plan", key=f"plan_{case['id']}"):
                    st.session_state.plan_case_id = case['id']
            with col_c:
                if st.button(f"Update Status", key=f"status_{case['id']}"):
                    st.session_state.status_case_id = case['id']
    
    conn.close()

def smart_assistant():
    st.header("🤖 Smart Investigation Assistant")
    
    st.markdown("""
    Welcome to your AI-powered investigation assistant! This tool provides guidance based on:
    - **Crime type analysis** - Tailored advice for specific felony categories
    - **Best practices** - Evidence-based investigation procedures
    - **Indiana law** - Compliance with state criminal codes
    - **Case management** - Workflow optimization and prioritization
    """)
    
    # Crime type selection for guidance
    st.subheader("🎯 Get Investigation Guidance")
    
    col1, col2 = st.columns(2)
    with col1:
        selected_level = st.selectbox("Select Felony Level", list(INDIANA_CRIMES.keys()))
    with col2:
        selected_crime = st.selectbox("Select Crime Type", INDIANA_CRIMES[selected_level])
    
    if st.button("Get Investigation Plan", type="primary"):
        plan = get_investigation_plan(selected_crime)
        
        st.subheader(f"📋 Investigation Plan for {selected_crime}")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("### 🚨 Immediate Steps")
            for i, step in enumerate(plan["immediate_steps"], 1):
                st.markdown(f"{i}. {step}")
        
        with col2:
            st.markdown("### 🔍 Evidence Priorities")
            for i, priority in enumerate(plan["evidence_priorities"], 1):
                st.markdown(f"{i}. {priority}")
        
        with col3:
            st.markdown("### 💬 Interview Strategy")
            for i, strategy in enumerate(plan["interview_strategy"], 1):
                st.markdown(f"{i}. {strategy}")
    
    # General investigation tips
    st.subheader("💡 General Investigation Tips")
    
    tips_col1, tips_col2 = st.columns(2)
    
    with tips_col1:
        st.markdown("""
        **🔍 Evidence Collection Best Practices:**
        - Always wear gloves and use proper evidence bags
        - Photograph everything before moving or collecting
        - Maintain detailed chain of custody logs
        - Label evidence immediately with case number, date, time
        - Store evidence in appropriate conditions
        - Document exact location where evidence was found
        """)
        
        st.markdown("""
        **👥 Interview Techniques:**
        - Start with open-ended questions
        - Listen more than you speak
        - Take detailed notes or record (with permission)
        - Ask for clarification on vague statements
        - Follow up on inconsistencies
        - Be patient and empathetic with victims
        """)
    
    with tips_col2:
        st.markdown("""
        **📋 Case Management:**
        - Update case files daily
        - Set realistic timelines for investigation steps
        - Prioritize based on evidence availability and urgency
        - Coordinate with other departments as needed
        - Keep supervisors informed of major developments
        - Document all decisions and reasoning
        """)
        
        st.markdown("""
        **⚖️ Legal Considerations:**
        - Ensure all searches are legal and warranted
        - Read Miranda rights when appropriate
        - Respect constitutional rights of all parties
        - Consult with prosecutors on complex cases
        - Follow Indiana criminal procedure codes
        - Document any rights violations or concerns
        """)
    
    # Case analysis tool
    st.subheader("📊 Case Analysis Tool")
    
    analysis_text = st.text_area(
        "Describe your case details for analysis:",
        placeholder="Enter case details, evidence found, witness statements, etc.",
        height=150
    )
    
    if st.button("Analyze Case") and analysis_text:
        # Simple keyword-based analysis
        keywords = {
            "weapon": "🔫 Weapon involved - Prioritize ballistics and weapon recovery",
            "witness": "👁️ Witnesses available - Conduct separate interviews immediately",
            "surveillance": "📹 Check for surveillance footage in the area",
            "domestic": "🏠 Domestic situation - Consider victim safety and history",
            "gang": "👥 Possible gang involvement - Coordinate with gang unit",
            "drug": "💊 Drug-related - Note: This may fall under excluded categories",
            "financial": "💰 Financial aspect - Note: This may fall under excluded categories",
            "vehicle": "🚗 Vehicle involved - Note: This may fall under excluded categories"
        }
        
        st.markdown("### 🎯 Analysis Results:")
        found_keywords = []
        for keyword, advice in keywords.items():
            if keyword.lower() in analysis_text.lower():
                st.markdown(f"- {advice}")
                found_keywords.append(keyword)
        
        if not found_keywords:
            st.markdown("- Follow standard investigation procedures")
            st.markdown("- Secure scene and collect evidence systematically")
            st.markdown("- Interview all available witnesses")

def dashboard():
    st.header("📊 Investigation Dashboard")
    
    conn = sqlite3.connect('detective_cases.db')
    
    # Get case statistics
    cases_df = pd.read_sql_query("SELECT * FROM cases", conn)
    
    if cases_df.empty:
        st.info("No cases to display. Add cases to see dashboard statistics.")
        conn.close()
        return
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_cases = len(cases_df)
        st.metric("Total Cases", total_cases)
    
    with col2:
        open_cases = len(cases_df[cases_df['status'] == 'Open'])
        st.metric("Open Cases", open_cases)
    
    with col3:
        closed_cases = len(cases_df[cases_df['status'] == 'Closed'])
        closure_rate = (closed_cases / total_cases * 100) if total_cases > 0 else 0
        st.metric("Closure Rate", f"{closure_rate:.1f}%")
    
    with col4:
        recent_cases = len(cases_df[pd.to_datetime(cases_df['date_assigned']) >= pd.Timestamp.now() - pd.Timedelta(days=30)])
        st.metric("Cases (Last 30 Days)", recent_cases)
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Cases by Status")
        status_counts = cases_df['status'].value_counts()
        st.bar_chart(status_counts)
    
    with col2:
        st.subheader("Cases by Felony Level")
        felony_counts = cases_df['felony_level'].value_counts()
        st.bar_chart(felony_counts)
    
    # Recent activity
    st.subheader("Recent Cases")
    recent_df = cases_df.sort_values('date_assigned', ascending=False).head(5)
    
    for _, case in recent_df.iterrows():
        with st.container():
            col1, col2, col3, col4 = st.columns([2, 2, 2, 1])
            with col1:
                st.write(f"**{case['case_number']}**")
            with col2:
                st.write(case['crime_type'])
            with col3:
                st.write(case['date_assigned'])
            with col4:
                status_color = "🟢" if case['status'] == "Closed" else "🟡" if case['status'] == "Under Investigation" else "🔴"
                st.write(f"{status_color} {case['status']}")
    
    conn.close()

def main():
    # Initialize database
    init_database()
    
    # Sidebar navigation
    st.sidebar.title("🔍 Hammond PD Detective Case Management")
    st.sidebar.markdown("---")
    
    page = st.sidebar.selectbox(
        "Navigate to:",
        ["Dashboard", "View Cases", "Add New Case", "Smart Assistant"]
    )
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("""
    **📋 Quick Stats:**
    """)
    
    # Quick stats in sidebar
    conn = sqlite3.connect('detective_cases.db')
    try:
        total_cases = pd.read_sql_query("SELECT COUNT(*) as count FROM cases", conn).iloc[0]['count']
        open_cases = pd.read_sql_query("SELECT COUNT(*) as count FROM cases WHERE status = 'Open'", conn).iloc[0]['count']
        st.sidebar.metric("Total Cases", total_cases)
        st.sidebar.metric("Open Cases", open_cases)
    except:
        st.sidebar.metric("Total Cases", 0)
        st.sidebar.metric("Open Cases", 0)
    finally:
        conn.close()
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("""
    **🚨 Indiana Felony Levels:**
    - **Murder**: 45-65 years
    - **Level 1**: 20-40 years  
    - **Level 2**: 10-30 years
    - **Level 3**: 3-16 years
    - **Level 4**: 2-12 years
    - **Level 5**: 1-6 years
    - **Level 6**: 6 months-2.5 years
    """)
    
    # Main content based on navigation
    if page == "Dashboard":
        dashboard()
    elif page == "View Cases":
        view_cases()
    elif page == "Add New Case":
        add_case()
    elif page == "Smart Assistant":
        smart_assistant()

if __name__ == "__main__":
    main()