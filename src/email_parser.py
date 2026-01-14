"""
Email Parser Module
Extracts structured data from Gmail message objects.
"""

import base64
from typing import Optional, Dict, Any
from datetime import datetime


class EmailParser:
    """
    Parser for extracting email headers and body content.
    """
    
    @staticmethod
    def parse_email(message: Dict[str, Any]) -> Dict[str, str]:
        """
        Parse a Gmail message object into structured data.
        
        Args:
            message: Full Gmail message object from API.
        
        Returns:
            Dictionary with message_id, from, subject, date, body.
        """
        headers = message.get('payload', {}).get('headers', [])
        
        # Extract headers
        header_map = {h['name'].lower(): h['value'] for h in headers}
        
        message_id = message.get('id', '')
        sender = header_map.get('from', 'Unknown')
        subject = header_map.get('subject', '(No Subject)')
        date_raw = header_map.get('date', '')
        
        # Parse and format date
        date_formatted = EmailParser._format_date(date_raw)
        
        # Extract body
        body = EmailParser._extract_body(message.get('payload', {}))
        
        return {
            'message_id': message_id,
            'from': sender,
            'subject': subject,
            'date': date_formatted,
            'body': body
        }
    
    @staticmethod
    def _format_date(date_str: str) -> str:
        """
        Format email date string to a readable format.
        
        Args:
            date_str: Raw date string from email header.
        
        Returns:
            Formatted date string (YYYY-MM-DD HH:MM:SS).
        """
        if not date_str:
            return 'Unknown'
        
        # Common email date formats
        formats = [
            '%a, %d %b %Y %H:%M:%S %z',
            '%d %b %Y %H:%M:%S %z',
            '%a, %d %b %Y %H:%M:%S %Z',
        ]
        
        for fmt in formats:
            try:
                # Remove timezone name in parentheses if present
                clean_date = date_str.split('(')[0].strip()
                parsed = datetime.strptime(clean_date, fmt)
                return parsed.strftime('%Y-%m-%d %H:%M:%S')
            except ValueError:
                continue
        
        # Return original if parsing fails
        return date_str[:25] if len(date_str) > 25 else date_str
    
    @staticmethod
    def _extract_body(payload: Dict[str, Any]) -> str:
        """
        Extract email body, preferring plain text over HTML.
        
        Args:
            payload: Message payload from Gmail API.
        
        Returns:
            Decoded email body text.
        """
        body = ''
        
        # Check for simple body
        if 'body' in payload and payload['body'].get('data'):
            body = EmailParser._decode_body(payload['body']['data'])
            return body
        
        # Handle multipart messages
        parts = payload.get('parts', [])
        
        # First pass: look for text/plain
        for part in parts:
            mime_type = part.get('mimeType', '')
            
            if mime_type == 'text/plain':
                data = part.get('body', {}).get('data', '')
                if data:
                    return EmailParser._decode_body(data)
            
            # Recursively check nested parts
            if 'parts' in part:
                nested_body = EmailParser._extract_body(part)
                if nested_body:
                    return nested_body
        
        # Second pass: fall back to text/html
        for part in parts:
            mime_type = part.get('mimeType', '')
            
            if mime_type == 'text/html':
                data = part.get('body', {}).get('data', '')
                if data:
                    html_body = EmailParser._decode_body(data)
                    # Basic HTML tag removal
                    return EmailParser._strip_html(html_body)
        
        return '(No body content)'
    
    @staticmethod
    def _decode_body(data: str) -> str:
        """
        Decode base64url encoded email body.
        
        Args:
            data: Base64url encoded string.
        
        Returns:
            Decoded UTF-8 string.
        """
        try:
            decoded = base64.urlsafe_b64decode(data)
            return decoded.decode('utf-8', errors='replace')
        except Exception:
            return '(Failed to decode body)'
    
    @staticmethod
    def _strip_html(html: str) -> str:
        """
        Remove HTML tags for plain text extraction.
        
        Args:
            html: HTML content string.
        
        Returns:
            Text with HTML tags removed.
        """
        import re
        # Remove script and style elements
        clean = re.sub(r'<(script|style)[^>]*>.*?</\1>', '', html, flags=re.DOTALL | re.IGNORECASE)
        # Remove HTML tags
        clean = re.sub(r'<[^>]+>', ' ', clean)
        # Clean up whitespace
        clean = re.sub(r'\s+', ' ', clean).strip()
        # Truncate if too long (for sheet readability)
        if len(clean) > 5000:
            clean = clean[:5000] + '... [truncated]'
        return clean