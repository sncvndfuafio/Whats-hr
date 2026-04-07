"""
Supervisor Assigner: Maps a candidate's field to a supervisor.
Uses case‑insensitive matching and falls back to partial match if exact not found.
"""
import logging

logger = logging.getLogger(__name__)

# Full mapping from field name to supervisor (as provided)
SUPERVISOR_MAPPING = {
    "Web Developer": "Ali",
    "Frontend Developer": "Sara",
    "Backend Developer": "Bilal",
    "Full Stack Developer": "Asma",
    "Mobile App Developer": "Ahmed",
    "Android Developer": "Ayesha",
    "iOS Developer": "Hassan",
    "Software Engineer": "Fatima",
    "Game Developer": "Usman",
    "Game Designer": "Zainab",
    "Graphic Designer": "Hamza",
    "UI/UX Designer": "Hira",
    "Web Designer": "Zain",
    "Motion Graphics Designer": "Mahnoor",
    "Video Editor": "Ayan",
    "VFX Artist": "Iqra",
    "Content Writer": "Saad",
    "Copywriter": "Sana",
    "Copy Writer": "Sana",
    "Technical Writer": "Fahad",
    "Blogger": "Laiba",
    "Script Writer": "Imran",
    "SEO Content Writer": "Kinza",
    "Data Analyst": "Amna",
    "Data Scientist": "Mehwish",
    "Machine Learning Engineer": "Rizwan",
    "Machine Learner Engineer": "Rizwan",
    "Machine Learning": "Rizwan",
    "AI Engineer": "Noman",
    "Deep Learning Engineer": "Talha",
    "Data Engineer": "Bushra",
    "Business Analyst": "Alina",
    "SEO Expert": "Haris",
    "Digital Marketer": "Ali",
    "Social Media Manager": "Sara",
    "Affiliate Marketer": "Bilal",
    "Email Marketing Specialist": "Asma",
    "Cybersecurity Analyst": "Ahmed",
    "Ethical Hacker": "Ayesha",
    "Network Engineer": "Hassan",
    "System Administrator": "Fatima",
    "IT Support Specialist": "Usman",
    "Cloud Engineer": "Zainab",
    "DevOps Engineer": "Hamza",
    "Site Reliability Engineer": "Hira",
    "Blockchain Developer": "Zain",
    "AR/VR Developer": "Mahnoor",
    "Robotics Engineer": "Ayan",
    "IoT Developer": "Iqra",
    "Embedded Systems Engineer": "Saad",
    "Computer Operator": "Sana",
    "Data Entry Operator": "Fahad",
    "Office Automation Specialist": "Laiba",
    "Microsoft Office Expert": "Imran",
    "Computer Teacher": "Kinza",
    "Coding Instructor": "Amna",
    "Tech Support Trainer": "Mehwish",
    "Computer Hardware Engineer": "Rizwan",
    "IT Technician": "Noman",
    "Laptop Repair Expert": "Talha",
    "Mobile Repair Expert": "Bushra",
    "QA Engineer": "Alina",
    "Software Tester": "Haris",
    "Automation Tester": "Ali",
    "Product Manager": "Sara",
    "Project Manager": "Bilal",
    "IT Manager": "Asma",
    "Tech Lead": "Ahmed",
    "Engineering Manager": "Ayesha",
    "Creative Director": "Hassan",
    "Art Director": "Fatima",
    "Content Manager": "Usman",
    "Marketing Manager": "Zainab",
    "Cloud Architect": "Hamza",
    "Security Manager": "Hira",
    "DevOps Manager": "Zain",
    "Data Science Manager": "Mahnoor",
    "AI Lead": "Ayan",
    "Game Development Lead": "Iqra",
}

def assign_supervisor(field: str) -> str:
    """
    Assign a supervisor based on the candidate's field.
    Returns "Unassigned" if no match is found.
    """
    if not field:
        return "Unassigned"

    field_clean = field.strip().lower()
    # First, exact match (case‑insensitive)
    for key, sup in SUPERVISOR_MAPPING.items():
        if key.lower() == field_clean:
            logger.debug(f"Exact match: '{field}' -> {sup}")
            return sup

    # Second, partial match (if the field contains a known key or vice versa)
    for key, sup in SUPERVISOR_MAPPING.items():
        key_lower = key.lower()
        if key_lower in field_clean or field_clean in key_lower:
            logger.debug(f"Partial match: '{field}' -> {sup} (matched with '{key}')")
            return sup

    logger.warning(f"No supervisor mapping for field: {field}")
    return "Unassigned"