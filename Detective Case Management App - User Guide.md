
# Detective Case Management App - User Guide

## 🎯 Quick Start Guide

### First Time Setup
1. **Launch the App**: Run `streamlit run app.py` or access via your deployed URL
2. **Familiarize with Interface**: The app has 4 main sections accessible via the sidebar
3. **Add Your First Case**: Start with the "Add New Case" section
4. **Explore Features**: Try the Smart Assistant for investigation guidance

### Daily Workflow
1. **Check Dashboard**: Review open cases and recent activity
2. **Update Cases**: Add notes, evidence, or status changes
3. **Use Smart Assistant**: Get guidance for new investigations
4. **Sync Data**: Ensure cloud sync is working for cross-device access

## 📋 Detailed Feature Guide

### Dashboard
**Purpose**: Overview of your caseload and key metrics

**Key Metrics Displayed**:
- Total Cases: All cases in your system
- Open Cases: Cases requiring active investigation
- Closure Rate: Percentage of solved cases
- Recent Cases: Cases added in the last 30 days

**Charts Available**:
- Cases by Status (Open, Under Investigation, Pending, Closed)
- Cases by Felony Level (Level 6 through Murder)

**Recent Activity**: Shows your 5 most recent cases with quick status indicators

### Add New Case
**Purpose**: Create new case entries with all required information

**Required Fields** (marked with *):
- **Case Number**: Use your department's numbering system (e.g., 2026-001234)
- **Date Assigned**: When you received the case
- **Crime Location**: Full address including Hammond, IN
- **Felony Level**: Select from Indiana criminal code levels
- **Specific Crime Type**: Choose from level-appropriate crimes
- **Reporting Officer**: Officer who completed the initial report

**Optional Fields**:
- **Victim Information**: Name, age, address, phone, relationship details
- **Suspect Information**: Description, last known location, vehicle, associates
- **Witness Information**: Contact details and what they observed
- **Initial Notes**: Preliminary observations and important details

**Smart Features**:
- Crime types automatically filter based on selected felony level
- Investigation plan automatically generates based on crime type
- Case status defaults to "Open" but can be changed

### View Cases
**Purpose**: Manage and review all your cases

**Filtering Options**:
- **Status Filter**: Show only Open, Under Investigation, Pending, or Closed cases
- **Felony Level Filter**: Focus on specific felony levels
- **Search**: Find cases by case number, location, or crime type

**Case Display**:
- Each case shows in an expandable format
- Key details visible at a glance
- Full case information available when expanded
- Investigation steps listed with completion status

**Action Buttons**:
- **Edit Case**: Modify case details (feature can be extended)
- **Investigation Plan**: View tailored investigation guidance
- **Update Status**: Change case status and add progress notes

### Smart Assistant
**Purpose**: Provide AI-powered investigation guidance

**Investigation Guidance**:
1. **Select Crime Type**: Choose felony level and specific crime
2. **Get Investigation Plan**: Receive tailored guidance including:
   - **Immediate Steps**: Priority actions to take first
   - **Evidence Priorities**: What evidence to collect and preserve
   - **Interview Strategy**: How to approach victim, witness, and suspect interviews

**General Tips Sections**:
- **Evidence Collection**: Best practices for handling physical evidence
- **Interview Techniques**: Proven methods for effective questioning
- **Case Management**: Organization and documentation strategies
- **Legal Considerations**: Constitutional rights and procedure compliance

**Case Analysis Tool**:
- Enter case details for keyword-based analysis
- Receive specific recommendations based on case elements
- Get alerts for special considerations (weapons, witnesses, etc.)

## 🔍 Investigation Guidance Examples

### Homicide/Murder Cases
**Immediate Steps**:
1. Secure crime scene perimeter
2. Call for CSI and coroner
3. Identify and separate witnesses
4. Establish timeline of events
5. Canvas neighborhood for additional witnesses/cameras

**Evidence Priorities**:
1. Preserve body position and scene
2. Collect physical evidence (weapons, blood, DNA)
3. Document scene with photos/video
4. Collect surveillance footage
5. Secure victim's personal effects

### Robbery Cases
**Immediate Steps**:
1. Get medical attention for victims
2. Broadcast suspect description
3. Secure surveillance footage
4. Canvas area for witnesses
5. Check for similar recent crimes

**Evidence Priorities**:
1. Collect surveillance video
2. Process for fingerprints
3. Document stolen items
4. Collect DNA evidence if available
5. Check for weapon evidence

### Assault/Battery Cases
**Immediate Steps**:
1. Ensure victim receives medical care
2. Photograph injuries
3. Separate involved parties
4. Identify relationship between parties
5. Check for weapons used

**Evidence Priorities**:
1. Document all injuries with photos
2. Collect any weapons used
3. Preserve clothing with blood/DNA
4. Get medical records
5. Check for surveillance footage

## 💡 Best Practices

### Case Documentation
- **Be Thorough**: Include all relevant details, even if they seem minor
- **Use Exact Quotes**: When recording statements, use quotation marks
- **Time Stamps**: Always include dates and times for all activities
- **Chain of Custody**: Document every person who handles evidence
- **Regular Updates**: Add notes daily while details are fresh

### Evidence Management
- **Photograph First**: Always photograph evidence before collecting
- **Proper Packaging**: Use appropriate evidence bags and labels
- **Detailed Labels**: Include case number, date, time, location, collector
- **Storage Conditions**: Follow department guidelines for evidence storage
- **Documentation**: Maintain detailed evidence logs

### Interview Strategies
- **Preparation**: Review case details before interviews
- **Environment**: Choose appropriate, comfortable interview locations
- **Open Questions**: Start with "Tell me what happened" type questions
- **Active Listening**: Pay attention to both verbal and non-verbal cues
- **Documentation**: Take detailed notes or record (with permission)
- **Follow-up**: Schedule additional interviews if needed

### Case Management
- **Prioritization**: Focus on cases with time-sensitive evidence
- **Organization**: Keep all case materials organized and accessible
- **Communication**: Keep supervisors informed of major developments
- **Deadlines**: Set realistic timelines for investigation milestones
- **Collaboration**: Coordinate with other departments as needed

## 🌐 Cloud Sync Features

### Automatic Synchronization
- **Real-time Sync**: Changes sync automatically when internet is available
- **Conflict Resolution**: System handles conflicts when multiple devices are used
- **Offline Mode**: App works offline, syncs when connection is restored
- **Backup Creation**: Automatic local backups for data protection

### Multi-Device Access
- **Desktop**: Full-featured access from office computers
- **Laptop**: Complete functionality for field work
- **Tablet**: Touch-friendly interface for crime scene use
- **Mobile**: Basic access for quick updates and reference

### Data Security
- **Encryption**: All data encrypted during transmission
- **Authentication**: Secure login (can be configured)
- **Access Control**: Role-based permissions (can be extended)
- **Audit Trail**: Complete log of all data access and changes

## 🔧 Troubleshooting

### Common Issues and Solutions

**"Case number already exists" error**:
- Each case number must be unique
- Check existing cases to avoid duplicates
- Use your department's standard numbering format

**App running slowly**:
- Close other browser tabs
- Clear browser cache
- Restart the Streamlit application
- Check available disk space

**Cloud sync not working**:
- Check internet connection
- Verify API endpoint configuration
- Review sync log for error messages
- Try manual sync from settings

**Database errors**:
- Restart the application
- Check file permissions
- Contact IT support if errors persist

**Missing investigation steps**:
- Steps generate automatically based on crime type
- Refresh the page if steps don't appear
- Check that crime type is properly selected

### Getting Help
1. **Check this user guide** for common questions
2. **Review error messages** for specific guidance
3. **Contact IT support** for technical issues
4. **Consult supervisor** for policy questions

## 📊 Reporting and Analytics

### Built-in Reports
- **Case Summary**: Overview of all cases with key statistics
- **Status Report**: Cases organized by current status
- **Felony Level Analysis**: Distribution of cases by severity
- **Timeline View**: Cases organized by date assigned

### Export Options
- **Case Data**: Export case information to spreadsheet
- **Investigation Steps**: Export task lists for external tracking
- **Evidence Log**: Export evidence information for court
- **Summary Reports**: Generate reports for supervisors

### Performance Metrics
- **Closure Rate**: Percentage of cases successfully closed
- **Average Case Duration**: Time from assignment to closure
- **Case Load**: Number of active cases per detective
- **Evidence Collection**: Tracking of evidence processing

## 🎓 Training Recommendations

### New User Training
1. **System Overview**: 30-minute introduction to all features
2. **Case Entry Practice**: Create sample cases using training data
3. **Smart Assistant Tutorial**: Learn to use investigation guidance
4. **Cloud Sync Setup**: Configure multi-device access

### Ongoing Training
- **Monthly Reviews**: Check for new features and updates
- **Best Practices Sharing**: Learn from other detectives' experiences
- **Policy Updates**: Stay current with department procedures
- **Technical Support**: Regular check-ins with IT support

### Advanced Features
- **Custom Reports**: Learn to create specialized reports
- **Data Analysis**: Use built-in analytics for case patterns
- **Integration**: Connect with other department systems
- **Automation**: Set up automated workflows and notifications

---

**Remember**: This app is a tool to assist your detective work, not replace your professional judgment and training. Always follow department policies and procedures.
