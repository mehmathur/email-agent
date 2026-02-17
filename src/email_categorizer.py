"""Email categorizer for classifying emails into categories."""

from typing import Dict, Any, Literal
import re


class EmailCategorizer:
    """Categorizes emails based on subject and body content."""
    
    CATEGORIES = {
        'Case Studies': [
            'case study', 'product analysis', 'teardown', 'how it works',
            'product strategy', 'product launch', 'product design',
            'user interview', 'customer interview', 'product roadmap',
            'feature analysis', 'competitive analysis', 'market analysis'
        ],
        'AI Learning': [
            'ai', 'machine learning', 'llm', 'gpt', 'chatgpt', 'claude',
            'deep learning', 'neural network', 'transformer', 'bert',
            'nlp', 'natural language', 'generative ai', 'prompt',
            'data science', 'ai tools', 'ai tutorial', 'ml model',
            'artificial intelligence', 'algorithm', 'training'
        ]
    }
    
    JOB_KEYWORDS = [
        'job', 'hiring', 'recruitment', 'career', 'position',
        'opening', 'vacancy', 'we\'re hiring', 'join us', 'apply now',
        'salary', 'compensation', 'benefits', 'role available'
    ]

    CAREER_KEYWORDS = [
        'career', 'resume', 'cv', 'cover letter', 'interview tips',
        'how to land', 'career advice', 'career growth', 'job interview'
    ]

    TRANSACTION_KEYWORDS = [
        'receipt', 'payment', 'invoice', 'order', 'subscription', 'charged',
        'payment received', 'transaction id', 'order id', 'invoice number', 'paid'
    ]
    
    @staticmethod
    def is_job_posting(email: Dict[str, Any]) -> bool:
        """
        Check if email is a job posting.
        
        Args:
            email: Email dictionary with subject and body
        
        Returns:
            True if email appears to be a job posting
        """
        subject = (email.get('subject', '')).lower()
        body = (email.get('body', '')).lower()
        text = subject + ' ' + body

        # Count distinct job keywords present
        found = set()
        for kw in EmailCategorizer.JOB_KEYWORDS:
            if kw in text:
                found.add(kw)

        # Action words that suggest this is an actual job posting
        action_words = ['apply', 'apply now', 'submit', 'responsibilities', 'requirements', 'qualifications', 'location', 'salary', 'compensation', 'role']
        has_action = any(a in text for a in action_words)

        # Heuristic: consider it a job posting only when several job terms appear
        # or when subject explicitly mentions hiring/position and body contains action words
        if len(found) >= 3:
            return True
        if any(w in subject for w in ['job', 'hiring', 'vacancy', 'opening', 'position']) and has_action:
            return True

        return False
    
    @staticmethod
    def categorize(email: Dict[str, Any]) -> str:
        """
        Categorize an email based on its content.
        
        Args:
            email: Email dictionary with subject and body
        
        Returns:
            Category name: 'Product Case Studies', 'AI Learning', or 'Others'
        """
        subject = (email.get('subject', '')).lower()
        body = (email.get('body', '')).lower()
        text = subject + ' ' + body

        # First priority: Case Studies, AI Learning, Career
        priority = ['Case Studies', 'AI Learning']
        # Compute scores for priority categories
        for category in priority:
            keywords = EmailCategorizer.CATEGORIES.get(category, [])
            score = 0
            for keyword in keywords:
                pattern = r'\b' + re.escape(keyword) + r'\b'
                score += len(re.findall(pattern, text))
            if score > 0:
                return category

        # Next: Career (separate keywords)
        for ck in EmailCategorizer.CAREER_KEYWORDS:
            if re.search(r'\b' + re.escape(ck) + r'\b', text):
                return 'Career'

        # Next: Transactions (pure transactional emails)
        for tk in EmailCategorizer.TRANSACTION_KEYWORDS:
            if tk in text:
                return 'Transactions'

        # Next: Job Posting only when it's clearly a job posting (checked separately)
        if EmailCategorizer.is_job_posting(email):
            return 'Job Posting'

        return 'Others'
    
    @staticmethod
    def process_email(email: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process an email: check if job posting and categorize if not.
        
        Args:
            email: Email dictionary
        
        Returns:
            Email dict with 'category' and 'is_job_posting' fields added
        """
        email['is_job_posting'] = EmailCategorizer.is_job_posting(email)
        email['category'] = EmailCategorizer.categorize(email)
        # Ensure job posting category is respected when heuristic detects it
        if email['is_job_posting']:
            email['category'] = 'Job Posting'
        return email
