"""Notion syncer for storing emails."""

from typing import List, Dict, Any
from notion_client import Client
from datetime import datetime
import re


class NotionSyncer:
    """Syncer for Notion database."""
    
    def __init__(self, token: str, database_id: str):
        """
        Initialize Notion syncer.
        
        Args:
            token: Notion API token
            database_id: Notion database ID
        """
        self.token = token
        self.database_id = database_id
        self.client = Client(auth=token)
    
    def sync_emails(self, emails: List[Dict[str, Any]]) -> bool:
        """
        Sync emails to Notion database.
        
        Args:
            emails: List of email dictionaries
        
        Returns:
            True if successful, False otherwise
        """
        try:
            # Get existing emails to avoid duplicates
            existing = self._get_existing_emails()
            existing_subjects = {page['properties']['Subject']['title'][0]['text']['content'] 
                               for page in existing if page['properties'].get('Subject', {}).get('title')}
            
            # Add new emails
            added_count = 0
            for email in emails:
                if email['subject'] not in existing_subjects:
                    self._add_email_to_notion(email)
                    added_count += 1
            
            if added_count > 0:
                print(f"Synced {added_count} emails to Notion")
            else:
                print("No new emails to sync to Notion")
            
            return True
        
        except Exception as e:
            print(f"Error syncing to Notion: {str(e)}")
            return False
    
    def _add_email_to_notion(self, email: Dict[str, Any]) -> bool:
        """
        Add a single email to Notion database.
        
        Args:
            email: Email dictionary
        
        Returns:
            True if successful, False otherwise
        """
        try:
            # Build properties for the database entry (omit large body)
            properties = {
                'Subject': {
                    'title': [
                        {'text': {'content': email['subject']}}
                    ]
                },
                'From': {
                    'rich_text': [
                        {'text': {'content': email['from']}}
                    ]
                },
                'Date': {
                    'date': {'start': email['date']}
                },
                'Synced At': {
                    'date': {'start': datetime.now().isoformat()}
                }
            }

            if 'category' in email and email['category']:
                properties['Category'] = {'select': {'name': email['category']}}

            # Create the page in the database without the body property
            page = self.client.pages.create(parent={'database_id': self.database_id}, properties=properties)

            # Append full email body as structured Notion blocks
            body_text = email.get('body', '') or ''
            max_chunk = 1900
            children = []

            def split_links_to_rich_text(text: str):
                """Return a list of Notion rich_text objects splitting out URLs."""
                parts = []
                url_re = re.compile(r"(https?://[^\s]+)")
                last = 0
                for m in url_re.finditer(text):
                    if m.start() > last:
                        parts.append({'type': 'text', 'text': {'content': text[last:m.start()]}})
                    parts.append({'type': 'text', 'text': {'content': m.group(0), 'link': {'url': m.group(0)}}})
                    last = m.end()
                if last < len(text):
                    parts.append({'type': 'text', 'text': {'content': text[last:]}})
                return parts or [{'type': 'text', 'text': {'content': text}}]

            if body_text:
                # Normalize line endings
                body_text = body_text.replace('\r\n', '\n').replace('\r', '\n')
                lines = body_text.split('\n')
                i = 0
                blocks = []
                code_mode = False
                code_lang = ''
                code_buffer = []

                while i < len(lines):
                    line = lines[i]
                    # Handle fenced code blocks
                    if line.strip().startswith('```'):
                        if not code_mode:
                            code_mode = True
                            code_lang = line.strip()[3:].strip() or 'plain text'
                            code_buffer = []
                            i += 1
                            continue
                        else:
                            # end of code block
                            blocks.append({'type': 'code', 'text': '\n'.join(code_buffer), 'language': code_lang})
                            code_mode = False
                            code_lang = ''
                            code_buffer = []
                            i += 1
                            continue
                    if code_mode:
                        code_buffer.append(line)
                        i += 1
                        continue

                    stripped = line.strip()
                    
                    # Detect pseudo-headings: ALL CAPS or lines ending with ':' (common in plain-text emails)
                    if stripped and (stripped.isupper() or (stripped.endswith(':') and len(stripped) > 2)):
                        blocks.append({'type': 'heading_3', 'text': stripped, 'is_bold': True})
                        i += 1
                        continue

                    # Blockquote
                    if re.match(r"^\s*>\s+", line):
                        q = [re.sub(r"^\s*>\s+", '', line)]
                        i += 1
                        while i < len(lines) and re.match(r"^\s*>\s+", lines[i]):
                            q.append(re.sub(r"^\s*>\s+", '', lines[i]))
                            i += 1
                        blocks.append({'type': 'quote', 'text': '\n'.join(q)})
                        continue

                    # Lists (numbered, bulleted, dashed, or indented)
                    if re.match(r"^\s*([-*•]|\d+\.)\s+", line) or (stripped and line.startswith('  ') and len(lines) > i+1):
                        list_items = []
                        while i < len(lines):
                            ln = lines[i]
                            ln_stripped = ln.strip()
                            if not ln_stripped:
                                i += 1
                                break
                            if re.match(r"^\s*\d+\.\s+", ln):
                                content = re.sub(r"^\s*\d+\.\s+", '', ln).strip()
                                list_items.append(('numbered', content))
                            elif re.match(r"^\s*([-*•])\s+", ln):
                                content = re.sub(r"^\s*([-*•])\s+", '', ln).strip()
                                list_items.append(('bulleted', content))
                            elif ln.startswith('  ') and ln_stripped:
                                list_items.append(('bulleted', ln_stripped))
                            else:
                                break
                            i += 1
                        for list_type, content in list_items:
                            blocks.append({'type': f'{list_type}_list_item', 'text': content})
                        continue

                    # Paragraph (collect until blank line)
                    if line.strip() == '':
                        i += 1
                        continue

                    para = [line]
                    i += 1
                    while i < len(lines) and lines[i].strip() != '':
                        para.append(lines[i])
                        i += 1
                    text = ' '.join(p.strip() for p in para)
                    blocks.append({'type': 'paragraph', 'text': text})

                # Convert blocks to Notion children
                # Prepend a header block
                children.append({'object': 'block', 'type': 'heading_1', 'heading_1': {'rich_text': [{'type': 'text', 'text': {'content': 'Email Content'}}]}})

                for b in blocks:
                    btype = b.get('type')
                    content = b.get('text', '')
                    is_bold = b.get('is_bold', False)
                    
                    if btype == 'code':
                        # Split code into safe chunks
                        for j in range(0, len(content), max_chunk):
                            chunk = content[j:j+max_chunk]
                            children.append({'object': 'block', 'type': 'code', 'code': {'rich_text': [{'type': 'text', 'text': {'content': chunk}}], 'language': b.get('language', 'plain text')}})
                        continue
                    
                    if btype.startswith('heading_'):
                        # Headings don't support bold styling, just plain text
                        children.append({'object': 'block', 'type': btype, btype: {'rich_text': [{'type': 'text', 'text': {'content': content}}]}})
                        continue
                    
                    if btype == 'quote':
                        # Split quotes into safe chunks
                        for j in range(0, len(content), max_chunk):
                            chunk = content[j:j+max_chunk]
                            parts = split_links_to_rich_text(chunk)
                            children.append({'object': 'block', 'type': 'quote', 'quote': {'rich_text': parts}})
                        continue
                    
                    if btype in ('bulleted_list_item', 'numbered_list_item'):
                        parts = split_links_to_rich_text(content)
                        children.append({'object': 'block', 'type': btype, btype: {'rich_text': parts}})
                        continue
                    
                    # paragraph - split into safe-sized chunks
                    for j in range(0, len(content), max_chunk):
                        chunk = content[j:j+max_chunk]
                        parts = split_links_to_rich_text(chunk)
                        children.append({'object': 'block', 'type': 'paragraph', 'paragraph': {'rich_text': parts}})

                try:
                    if children:
                        self.client.blocks.children.append(block_id=page['id'], children=children)
                except Exception as e:
                    print(f"Error appending body to page: {str(e)}")

            # Try to update a URL property in the database (if one exists)
            try:
                db = self.client.databases.retrieve(database_id=self.database_id)
                url_prop = None
                for prop_name, prop_schema in db.get('properties', {}).items():
                    if prop_schema.get('type') == 'url':
                        url_prop = prop_name
                        break

                if url_prop:
                    page_url = page.get('url')
                    if page_url:
                        update_props = {url_prop: {'url': page_url}}
                        self.client.pages.update(page_id=page['id'], properties=update_props)
                else:
                    # No URL property found — print the page URL so user can reference it
                    if page.get('url'):
                        print(f"Notion page created: {page.get('url')}")
            except Exception as e:
                print(f"Error updating page URL property: {str(e)}")

            return True
        
        except Exception as e:
            print(f"Error adding email to Notion: {str(e)}")
            return False
    
    def _get_existing_emails(self) -> List[Dict]:
        """Get all existing emails from Notion database."""
        try:
            response = self.client.databases.query(database_id=self.database_id)
            return response.get('results', [])
        
        except Exception as e:
            print(f"Error querying Notion database: {str(e)}")
            return []
    
    def get_all_emails(self) -> List[Dict[str, Any]]:
        """Get all emails from Notion database formatted as dictionaries."""
        try:
            pages = self._get_existing_emails()
            emails = []
            
            for page in pages:
                props = page.get('properties', {})
                email = {
                    'id': page['id'],
                    'subject': self._extract_text(props.get('Subject', {}), 'title'),
                    'from': self._extract_text(props.get('From', {}), 'rich_text'),
                    'date': self._extract_date(props.get('Date', {})),
                    'body': self._extract_text(props.get('Body', {}), 'rich_text'),
                }
                emails.append(email)
            
            return emails
        
        except Exception as e:
            print(f"Error retrieving emails from Notion: {str(e)}")
            return []
    
    @staticmethod
    def _extract_text(prop: Dict, field_type: str) -> str:
        """Extract text from Notion property."""
        try:
            items = prop.get(field_type, [])
            if items and len(items) > 0:
                if field_type == 'title':
                    return items[0].get('text', {}).get('content', '')
                else:  # rich_text
                    return items[0].get('text', {}).get('content', '')
            return ''
        except Exception:
            return ''
    
    @staticmethod
    def _extract_date(prop: Dict) -> str:
        """Extract date from Notion property."""
        try:
            date_obj = prop.get('date', {})
            if date_obj and date_obj.get('start'):
                return date_obj['start']
            return ''
        except Exception:
            return ''
