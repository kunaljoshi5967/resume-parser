"""
Streamlit UI for Resume Parser.
"""
import streamlit as st
import requests
from typing import Optional, Dict, Any
import json

# Configuration
API_BASE_URL = "http://localhost:8000"

# Page configuration
st.set_page_config(
    page_title="Resume Parser",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: 700;
        text-align: center;
        color: #1f77b4;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        text-align: center;
        color: #666;
        margin-bottom: 2rem;
    }
    .section-header {
        font-size: 1.5rem;
        font-weight: 600;
        color: #333;
        margin-top: 1.5rem;
        margin-bottom: 0.5rem;
        border-bottom: 2px solid #1f77b4;
        padding-bottom: 0.5rem;
    }
    .info-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
    }
    .success-message {
        padding: 1rem;
        background-color: #d4edda;
        border-left: 4px solid #28a745;
        border-radius: 0.25rem;
        margin: 1rem 0;
    }
    .error-message {
        padding: 1rem;
        background-color: #f8d7da;
        border-left: 4px solid #dc3545;
        border-radius: 0.25rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)


def display_contact_info(contact_info: Dict[str, Any]):
    """Display contact information in a card."""
    st.markdown('<div class="section-header">📞 Contact Information</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        if contact_info.get("name"):
            st.write(f"**Name:** {contact_info['name']}")
        if contact_info.get("email"):
            st.write(f"**Email:** {contact_info['email']}")
        if contact_info.get("phone"):
            st.write(f"**Phone:** {contact_info['phone']}")
        if contact_info.get("location"):
            st.write(f"**Location:** {contact_info['location']}")
    
    with col2:
        if contact_info.get("linkedin"):
            st.write(f"**LinkedIn:** [{contact_info['linkedin']}]({contact_info['linkedin']})")
        if contact_info.get("github"):
            st.write(f"**GitHub:** [{contact_info['github']}]({contact_info['github']})")
        if contact_info.get("website"):
            st.write(f"**Website:** [{contact_info['website']}]({contact_info['website']})")


def display_professional_summary(summary: str):
    """Display professional summary."""
    if summary:
        st.markdown('<div class="section-header">📝 Professional Summary</div>', unsafe_allow_html=True)
        st.info(summary)


def display_work_experience(work_experience: list):
    """Display work experience."""
    if work_experience:
        st.markdown('<div class="section-header">💼 Work Experience</div>', unsafe_allow_html=True)
        
        for i, job in enumerate(work_experience, 1):
            with st.expander(f"**{job.get('role', 'Role')}** at {job.get('company', 'Company')}", expanded=i==1):
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    if job.get("duration"):
                        st.write(f"**Duration:** {job['duration']}")
                    elif job.get("start_date") or job.get("end_date"):
                        st.write(f"**Period:** {job.get('start_date', 'N/A')} - {job.get('end_date', 'N/A')}")
                
                with col2:
                    if job.get("location"):
                        st.write(f"**Location:** {job['location']}")
                
                if job.get("responsibilities"):
                    st.write("**Responsibilities:**")
                    for resp in job["responsibilities"]:
                        st.write(f"• {resp}")


def display_education(education: list):
    """Display education."""
    if education:
        st.markdown('<div class="section-header">🎓 Education</div>', unsafe_allow_html=True)
        
        for edu in education:
            with st.expander(f"**{edu.get('degree', 'Degree')}** - {edu.get('institution', 'Institution')}", expanded=True):
                if edu.get("field_of_study"):
                    st.write(f"**Field of Study:** {edu['field_of_study']}")
                if edu.get("year"):
                    st.write(f"**Year:** {edu['year']}")
                if edu.get("gpa"):
                    st.write(f"**GPA:** {edu['gpa']}")
                if edu.get("location"):
                    st.write(f"**Location:** {edu['location']}")


def display_skills(skills: Dict[str, list]):
    """Display skills in organized sections."""
    if any(skills.values()):
        st.markdown('<div class="section-header">🛠️ Skills</div>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            if skills.get("technical"):
                st.write("**Technical Skills:**")
                st.write(", ".join(skills["technical"]))
            
            if skills.get("languages"):
                st.write("**Programming Languages:**")
                st.write(", ".join(skills["languages"]))
            
            if skills.get("frameworks"):
                st.write("**Frameworks:**")
                st.write(", ".join(skills["frameworks"]))
        
        with col2:
            if skills.get("tools"):
                st.write("**Tools:**")
                st.write(", ".join(skills["tools"]))
            
            if skills.get("soft"):
                st.write("**Soft Skills:**")
                st.write(", ".join(skills["soft"]))
            
            if skills.get("other"):
                st.write("**Other Skills:**")
                st.write(", ".join(skills["other"]))


def display_certifications(certifications: list):
    """Display certifications."""
    if certifications:
        st.markdown('<div class="section-header">🏆 Certifications</div>', unsafe_allow_html=True)
        
        for cert in certifications:
            cert_text = f"**{cert.get('name', 'Certification')}**"
            if cert.get("issuer"):
                cert_text += f" - {cert['issuer']}"
            if cert.get("date"):
                cert_text += f" ({cert['date']})"
            
            st.write(cert_text)
            
            if cert.get("credential_id"):
                st.write(f"  *Credential ID: {cert['credential_id']}*")


def display_projects(projects: list):
    """Display projects."""
    if projects:
        st.markdown('<div class="section-header">🚀 Projects</div>', unsafe_allow_html=True)
        
        for project in projects:
            with st.expander(f"**{project.get('name', 'Project')}**"):
                if project.get("description"):
                    st.write(project['description'])
                if project.get("technologies"):
                    st.write(f"**Technologies:** {', '.join(project['technologies'])}")
                if project.get("url"):
                    st.write(f"**URL:** [{project['url']}]({project['url']})")


def display_additional_info(awards: list, languages_spoken: list):
    """Display awards and languages."""
    col1, col2 = st.columns(2)
    
    with col1:
        if awards:
            st.markdown('<div class="section-header">🏅 Awards & Honors</div>', unsafe_allow_html=True)
            for award in awards:
                st.write(f"• {award}")
    
    with col2:
        if languages_spoken:
            st.markdown('<div class="section-header">🌍 Languages</div>', unsafe_allow_html=True)
            st.write(", ".join(languages_spoken))


def upload_resume(file) -> Optional[Dict[str, Any]]:
    """Upload resume to API."""
    try:
        files = {"file": (file.name, file, file.type)}
        response = requests.post(f"{API_BASE_URL}/api/upload", files=files, timeout=120)
        
        if response.status_code == 200:
            return response.json()
        else:
            error_detail = response.json().get("detail", "Unknown error")
            st.error(f"Error: {error_detail}")
            return None
    except requests.exceptions.ConnectionError:
        st.error("⚠️ Could not connect to the API server. Please make sure the FastAPI backend is running on http://localhost:8000")
        return None
    except requests.exceptions.Timeout:
        st.error("⚠️ Request timed out. The file might be too large or the processing is taking too long.")
        return None
    except Exception as e:
        st.error(f"⚠️ An error occurred: {str(e)}")
        return None


def main():
    """Main Streamlit application."""
    
    # Header
    st.markdown('<div class="main-header">📄 Resume Parser</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Extract structured information from resumes using AI</div>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.header("ℹ️ About")
        st.write("""
        This application uses Large Language Models (LLM) to extract structured information from resumes.
        
        **Supported formats:**
        - PDF (.pdf)
        - Word Documents (.docx, .doc)
        
        **Extracted information:**
        - Contact Information
        - Professional Summary
        - Work Experience
        - Education
        - Skills
        - Certifications
        - Projects
        - Awards & Honors
        """)
        
        st.header("🔧 API Status")
        try:
            response = requests.get(f"{API_BASE_URL}/", timeout=5)
            if response.status_code == 200:
                st.success("✅ API Connected")
            else:
                st.error("❌ API Error")
        except:
            st.error("❌ API Offline")
    
    # Main content
    tab1, tab2 = st.tabs(["📤 Upload Resume", "🔍 View Existing"])
    
    with tab1:
        st.write("### Upload a Resume")
        st.write("Upload a resume file (PDF or DOCX) to extract structured information.")
        
        uploaded_file = st.file_uploader(
            "Choose a resume file",
            type=["pdf", "docx", "doc"],
            help="Upload a PDF or DOCX file (max 10MB)"
        )
        
        if uploaded_file is not None:
            col1, col2, col3 = st.columns([1, 2, 1])
            
            with col2:
                if st.button("🚀 Extract Information", type="primary", use_container_width=True):
                    with st.spinner("Processing resume... This may take a minute."):
                        result = upload_resume(uploaded_file)
                    
                    if result:
                        st.session_state["last_result"] = result
                        st.success(f"✅ Resume processed successfully! Document ID: `{result['document_id']}`")
        
        # Display results
        if "last_result" in st.session_state:
            result = st.session_state["last_result"]
            extracted_data = result.get("extracted_data", {})
            
            st.markdown("---")
            st.write("## 📊 Extracted Information")
            
            # Display all sections
            if extracted_data.get("contact_info"):
                display_contact_info(extracted_data["contact_info"])
            
            if extracted_data.get("professional_summary"):
                display_professional_summary(extracted_data["professional_summary"])
            
            if extracted_data.get("work_experience"):
                display_work_experience(extracted_data["work_experience"])
            
            if extracted_data.get("education"):
                display_education(extracted_data["education"])
            
            if extracted_data.get("skills"):
                display_skills(extracted_data["skills"])
            
            if extracted_data.get("certifications"):
                display_certifications(extracted_data["certifications"])
            
            if extracted_data.get("projects"):
                display_projects(extracted_data["projects"])
            
            if extracted_data.get("awards") or extracted_data.get("languages_spoken"):
                display_additional_info(
                    extracted_data.get("awards", []),
                    extracted_data.get("languages_spoken", [])
                )
            
            # Download JSON
            st.markdown("---")
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                json_str = json.dumps(extracted_data, indent=2)
                st.download_button(
                    label="⬇️ Download as JSON",
                    data=json_str,
                    file_name=f"resume_{result['document_id']}.json",
                    mime="application/json",
                    use_container_width=True
                )
    
    with tab2:
        st.write("### Retrieve Existing Resume")
        st.write("Enter a document ID to retrieve previously extracted resume data.")
        
        document_id = st.text_input(
            "Document ID",
            placeholder="e.g., 123e4567-e89b-12d3-a456-426614174000"
        )
        
        if st.button("🔍 Retrieve", type="primary"):
            if document_id:
                try:
                    response = requests.get(f"{API_BASE_URL}/api/resume/{document_id}", timeout=30)
                    
                    if response.status_code == 200:
                        result = response.json()
                        st.success(f"✅ Found resume: {result['filename']}")
                        
                        extracted_data = result.get("extracted_data", {})
                        
                        # Display all sections (same as above)
                        if extracted_data.get("contact_info"):
                            display_contact_info(extracted_data["contact_info"])
                        
                        if extracted_data.get("professional_summary"):
                            display_professional_summary(extracted_data["professional_summary"])
                        
                        if extracted_data.get("work_experience"):
                            display_work_experience(extracted_data["work_experience"])
                        
                        if extracted_data.get("education"):
                            display_education(extracted_data["education"])
                        
                        if extracted_data.get("skills"):
                            display_skills(extracted_data["skills"])
                        
                        if extracted_data.get("certifications"):
                            display_certifications(extracted_data["certifications"])
                        
                        if extracted_data.get("projects"):
                            display_projects(extracted_data["projects"])
                        
                        if extracted_data.get("awards") or extracted_data.get("languages_spoken"):
                            display_additional_info(
                                extracted_data.get("awards", []),
                                extracted_data.get("languages_spoken", [])
                            )
                    
                    elif response.status_code == 404:
                        st.error("❌ Document not found. Please check the document ID.")
                    else:
                        st.error(f"❌ Error: {response.json().get('detail', 'Unknown error')}")
                
                except requests.exceptions.ConnectionError:
                    st.error("⚠️ Could not connect to the API server.")
                except Exception as e:
                    st.error(f"⚠️ An error occurred: {str(e)}")
            else:
                st.warning("⚠️ Please enter a document ID.")


if __name__ == "__main__":
    main()
