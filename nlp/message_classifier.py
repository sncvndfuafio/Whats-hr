import re

class MessageClassifier:
    QUESTION_WORDS = [
        '?', 'kitne', 'kya', 'kaun', 'kyun', 'kaise', 'kab', 'kitna', 'kitni',
        'what', 'where', 'who', 'why', 'how', 'which', 'when', 'how many',
        'کتنے', 'کیا', 'کون', 'کیوں', 'کیسے', 'کب', 'کتنا', 'کتنی'
    ]
    DATA_WORDS = [
        'register', 'add', 'insert', 'save', 'store', 'submit', 'enter',
        'name', 'field', 'student', 'candidate', 'member', 'person',
        'web', 'developer', 'graphic', 'designer', 'data', 'scientist', 'engineer',
        'joining', 'date', 'salary', 'commission'
    ]
    FIELDS = [  # include your full list of fields
        'web developer', 'frontend developer', 'backend developer', 'full stack developer',
        'mobile app developer', 'android developer', 'ios developer', 'software engineer',
        'game developer', 'game designer', 'graphic designer', 'ui/ux designer',
        'web designer', 'motion graphics designer', 'video editor', 'vfx artist',
        'content writer', 'copywriter', 'technical writer', 'blogger', 'script writer',
        'seo content writer', 'data analyst', 'data scientist', 'machine learning engineer',
        'ai engineer', 'deep learning engineer', 'data engineer', 'business analyst',
        'seo expert', 'digital marketer', 'social media manager', 'affiliate marketer',
        'email marketing specialist', 'cybersecurity analyst', 'ethical hacker',
        'network engineer', 'system administrator', 'it support specialist', 'cloud engineer',
        'devops engineer', 'site reliability engineer', 'blockchain developer', 'ar/vr developer',
        'robotics engineer', 'iot developer', 'embedded systems engineer', 'computer operator',
        'data entry operator', 'office automation specialist', 'microsoft office expert',
        'computer teacher', 'coding instructor', 'tech support trainer', 'computer hardware engineer',
        'it technician', 'laptop repair expert', 'mobile repair expert', 'qa engineer',
        'software tester', 'automation tester', 'product manager', 'project manager',
        'it manager', 'tech lead', 'engineering manager', 'creative director', 'art director',
        'content manager', 'marketing manager', 'cloud architect', 'security manager',
        'devops manager', 'data science manager', 'ai lead', 'game development lead'
    ]

    @staticmethod
    def classify_message(message: str) -> str:
        if not message:
            return 'query'
        msg_lower = message.lower().strip()
        
        # Strong data signal: contains a name-like word (capitalised) and a known field
        has_name = bool(re.search(r'\b[A-Z][a-z]+\b', message))
        has_field = any(field in msg_lower for field in MessageClassifier.FIELDS)
        if has_name and has_field:
            return 'data'
        
        # If it contains data words (salary, joining date) and a name, it's data
        has_data_word = any(word in msg_lower for word in MessageClassifier.DATA_WORDS)
        if has_name and has_data_word:
            return 'data'
        
        # Check for question indicators (highest priority for query)
        if any(qw in msg_lower for qw in MessageClassifier.QUESTION_WORDS):
            return 'query'
        
        # If it has a field but no name, treat as query (e.g., "Web developer ka supervisor?")
        if has_field and not has_name:
            return 'query'
        
        # Fallback: treat as data (to avoid losing short field entries like "web developer")
        return 'data'