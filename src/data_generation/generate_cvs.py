"""
CV Generation Script using OpenAI
Generates 25-30 realistic fake CVs in PDF format with AI-generated content
"""

import json
from pathlib import Path
from typing import Dict
import random
from io import BytesIO
import requests

from openai import OpenAI
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER

# Import centralized config
import sys
sys.path.append(str(Path(__file__).parent.parent.parent))
from src.config.settings import (
    OPENAI_API_KEY,
    CV_DIR as OUTPUT_DIR,
    JOB_ROLES,
    UNIVERSITIES,
    NUM_CVS_TO_GENERATE,
    NAMES,
    LANGUAGES_NATIVE,
    LANGUAGES_FLUENT
)

# Initialize OpenAI client
client = OpenAI(api_key=OPENAI_API_KEY)
SELECTED_NAMES = []

def generate_cv_content(role: str, candidate_number: int) -> Dict:
    """Generate CV content using OpenAI GPT-3.5-turbo"""
    
    # Select a random name from the list [name, gender] not already selected
    while True:
        selected_name_data = random.choice(NAMES)
        if selected_name_data not in SELECTED_NAMES:
            SELECTED_NAMES.append(selected_name_data)
            selected_name, selected_gender = selected_name_data
            break
    
    prompt = f"""Generate a realistic CV/resume for a {role} candidate. 
    Include the following sections in JSON format:
    
    {{
        "name": "Name from the list",
        "email": "email@example.com",
        "phone": "+1-XXX-XXX-XXXX",
        "location": "City, Country",
        "summary": "Professional summary (10-11 sentences)",
        "experience": [
            {{
                "title": "Job Title",
                "company": "Company Name",
                "duration": "Jan 2020 - Present",
                "responsibilities": ["responsibility 1", "responsibility 2", "responsibility 3"]
            }}
        ],
        "education": [
            {{
                "degree": "Degree Name",
                "university": "University Name",
                "year": "2015-2019"
            }}
        ],
        "skills": ["skill1", "skill2", "skill3", "skill4", "skill5", "skill6"],
        "languages": ["English (Native)", "Spanish (Fluent)"]
    }}
    
    Make it realistic and diverse. Include 4-5 work experiences and 4-5 education entries.
    Use one of these universities: {random.choice(UNIVERSITIES)}
    Use this name: {selected_name}
    Use random native language and fluent language: {random.choice(LANGUAGES_NATIVE)} and {random.choice(LANGUAGES_FLUENT)}
    Use a random phone number
    """
    
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a professional CV writer. Generate realistic CVs in valid JSON format only."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3, # Lower temperature for more structured output
            max_tokens=1000
        )
        
        content = response.choices[0].message.content.strip()
        
        # Extract JSON from markdown code blocks if present
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
        
        cv_data = json.loads(content)
        cv_data["role"] = role
        cv_data["gender"] = selected_gender  # Store gender for avatar generation
        cv_data["name_data"] = selected_name_data  # Store full name data [name, gender]
        return cv_data
        
    except Exception as e:
        print(f"Error generating CV content: {e}")
        # Return a fallback CV
        return {
            "name": f"{random.choice(NAMES)}",
            "email": f"candidate{candidate_number}@example.com",
            "phone": f"+1-555-{random.randint(1000, 9999)}",
            "location": "Barcelona, Spain",
            "role": role,
            "gender": "person",
            "name_data": [f"{random.choice(NAMES)[0]}", "person"],
            "summary": "Experienced professional with a strong background. for technology and innovation.",
            "experience": [
                {
                    "title": role,
                    "company": "Tech Company Inc.",
                    "duration": "2020 - Present",
                    "responsibilities": ["Developed software", "Collaborated with teams", "Delivered projects"]
                }
            ],
            "education": [
                {
                    "degree": "Bachelor of Computer Science",
                    "university": random.choice(UNIVERSITIES),
                    "year": "2015-2019"
                }
            ],
            "skills": ["Python", "JavaScript", "SQL", "Git", "Agile", "Problem Solving"],
            "languages": ["English (Fluent)", "Spanish (Native)"]
        }


def generate_avatar_with_dalle(name_data) -> BytesIO:
    """Generate avatar using DALL-E 2 (cheapest option)
    
    Args:
        name_data: Can be either a list [name, gender] or just a string (name)
    """
    
    # Handle both formats: list [name, gender] or just string
    if isinstance(name_data, list):
        name = name_data[0]
        gender = name_data[1]
    else:
        name = name_data
        gender = "person"  # Fallback if no gender specified
    
    try:
        print(f"  Generating AI avatar for {name} ({gender})...")

        response = client.images.generate(
            model="dall-e-2",  
            prompt=f"Professional headshot photo of a {gender}, business attire, neutral background, corporate style, high quality, realistic",
            size="256x256",
            n=1,
        )

        image_url = response.data[0].url
        image_response = requests.get(image_url)

        if image_response.status_code == 200:
            print(f"  ✓ AI avatar generated successfully")
            return BytesIO(image_response.content)
        else:
            print(f"  ✗ Failed to download avatar")
            return None
        
    except Exception as e:
        print(f"  ✗ Error generating AI avatar: {e}")
        return None



def create_pdf_cv(cv_data: Dict, output_path: Path):
    """Create a PDF CV from the generated data"""
    
    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        rightMargin=0.75*inch,
        leftMargin=0.75*inch,
        topMargin=0.75*inch,
        bottomMargin=0.75*inch
    )
    
    # Container for the 'Flowable' objects
    elements = []
    
    # Define styles
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#2C3E50'),
        spaceAfter=6,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    subtitle_style = ParagraphStyle(
        'CustomSubtitle',
        parent=styles['Normal'],
        fontSize=11,
        textColor=colors.HexColor('#7F8C8D'),
        spaceAfter=12,
        alignment=TA_CENTER
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#2C3E50'),
        spaceAfter=6,
        spaceBefore=12,
        fontName='Helvetica-Bold',
        borderWidth=0,
        borderColor=colors.HexColor('#3498DB'),
        borderPadding=5,
        leftIndent=0
    )
    
    body_style = ParagraphStyle(
        'CustomBody',
        parent=styles['Normal'],
        fontSize=10,
        spaceAfter=6,
        leftIndent=0
    )
    
    # Add avatar (AI-generated)
    try:
        # Use name_data if available (includes gender), otherwise just name
        name_data = cv_data.get('name_data', cv_data['name'])
        avatar_buffer = generate_avatar_with_dalle(name_data)
        
        if avatar_buffer:
            avatar = Image(avatar_buffer, width=1*inch, height=1*inch)
            elements.append(avatar)
            elements.append(Spacer(1, 0.2*inch))
        else:
            print(f"   Skipping avatar (generation failed)")
    except Exception as e:
        print(f"  Could not add avatar: {e}")
    
    # Name
    elements.append(Paragraph(cv_data['name'], title_style))
    
    # Contact info
    contact_info = f"{cv_data.get('email', '')} | {cv_data.get('phone', '')} | {cv_data.get('location', '')}"
    elements.append(Paragraph(contact_info, subtitle_style))
    
    # Role
    if 'role' in cv_data:
        elements.append(Paragraph(f"<b>{cv_data['role']}</b>", subtitle_style))
    
    elements.append(Spacer(1, 0.2*inch))
    
    # Professional Summary
    if 'summary' in cv_data:
        elements.append(Paragraph("PROFESSIONAL SUMMARY", heading_style))
        elements.append(Paragraph(cv_data['summary'], body_style))
        elements.append(Spacer(1, 0.1*inch))
    
    # Work Experience
    if 'experience' in cv_data:
        elements.append(Paragraph("WORK EXPERIENCE", heading_style))
        for exp in cv_data['experience']:
            job_title = f"<b>{exp.get('title', '')}</b> at {exp.get('company', '')}"
            elements.append(Paragraph(job_title, body_style))
            elements.append(Paragraph(f"<i>{exp.get('duration', '')}</i>", body_style))
            
            if 'responsibilities' in exp:
                for resp in exp['responsibilities']:
                    elements.append(Paragraph(f"• {resp}", body_style))
            
            elements.append(Spacer(1, 0.1*inch))
    
    # Education
    if 'education' in cv_data:
        elements.append(Paragraph("EDUCATION", heading_style))
        for edu in cv_data['education']:
            degree = f"<b>{edu.get('degree', '')}</b>"
            elements.append(Paragraph(degree, body_style))
            university = f"{edu.get('university', '')} | {edu.get('year', '')}"
            elements.append(Paragraph(university, body_style))
            elements.append(Spacer(1, 0.1*inch))
    
    # Skills
    if 'skills' in cv_data:
        elements.append(Paragraph("SKILLS", heading_style))
        skills_text = " • ".join(cv_data['skills'])
        elements.append(Paragraph(skills_text, body_style))
        elements.append(Spacer(1, 0.1*inch))
    
    # Languages
    if 'languages' in cv_data:
        elements.append(Paragraph("LANGUAGES", heading_style))
        languages_text = " • ".join(cv_data['languages'])
        elements.append(Paragraph(languages_text, body_style))
    
    # Build PDF
    doc.build(elements)
    print(f"✓ Created CV: {output_path.name}")


def main():
    """Main function to generate all CVs"""
    
    print("=" * 60)
    print("AI-Powered CV Generator")
    print("=" * 60)
    print(f"Generating {NUM_CVS_TO_GENERATE} CVs using OpenAI GPT-3.5-turbo...")
    print(f"Output directory: {OUTPUT_DIR}")
    print("=" * 60)
    
    num_cvs = NUM_CVS_TO_GENERATE
    
    for i in range(1, num_cvs + 1):
        print(f"\n[{i}/{num_cvs}] Generating CV...")
        
        # Select a random role
        role = random.choice(JOB_ROLES)
        
        # Generate CV content
        cv_data = generate_cv_content(role, i)
        
        # Create PDF
        output_path = OUTPUT_DIR / f"cv_{i:02d}_{cv_data['name'].replace(' ', '_')}.pdf"
        create_pdf_cv(cv_data, output_path)
        
        # Save JSON metadata
        json_path = OUTPUT_DIR / "metadata" / f"cv_{i:02d}_{cv_data['name'].replace(' ', '_')}.json"
        with open(json_path, 'w') as f:
            json.dump(cv_data, f, indent=2)
    
    print("\n" + "=" * 60)
    print(f"✓ Successfully generated {num_cvs} CVs!")
    print(f"✓ Files saved to: {OUTPUT_DIR}")
    print("=" * 60)


if __name__ == "__main__":
    main()
