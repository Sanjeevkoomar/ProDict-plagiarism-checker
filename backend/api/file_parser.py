import os
import pdfplumber
from docx import Document
from io import BytesIO


class FileParser:
    """Parse different file types and extract text content"""
    
    SUPPORTED_EXTENSIONS = ['.pdf', '.docx', '.doc', '.txt']
    
    @classmethod
    def get_supported_types(cls):
        return cls.SUPPORTED_EXTENSIONS
    
    @classmethod
    def is_supported(cls, filename):
        ext = os.path.splitext(filename)[1].lower()
        return ext in cls.SUPPORTED_EXTENSIONS
    
    def parse_file(self, file_obj, filename):
        """
        Parse file and extract text content
        
        Args:
            file_obj: File-like object
            filename: Original filename with extension
            
        Returns:
            dict with 'text', 'pages', 'word_count', 'char_count'
        """
        ext = os.path.splitext(filename)[1].lower()
        
        parsers = {
            '.pdf': self._parse_pdf,
            '.docx': self._parse_docx,
            '.doc': self._parse_docx,  # Try docx parser for .doc
            '.txt': self._parse_txt,
        }
        
        parser = parsers.get(ext)
        if not parser:
            raise ValueError(f"Unsupported file type: {ext}")
        
        return parser(file_obj)
    
    def parse_file_by_pages(self, file_obj, filename):
        """
        Parse file and extract text content page by page.
        
        Args:
            file_obj: File-like object
            filename: Original filename with extension
            
        Returns:
            dict with 'pages_content' (list of page texts), 'total_pages', 
            'word_count', 'char_count', 'full_text'
        """
        ext = os.path.splitext(filename)[1].lower()
        
        if ext == '.pdf':
            return self._parse_pdf_by_pages(file_obj)
        elif ext in ['.docx', '.doc']:
            return self._parse_docx_by_pages(file_obj)
        elif ext == '.txt':
            return self._parse_txt_by_pages(file_obj)
        else:
            raise ValueError(f"Unsupported file type: {ext}")
    
    def _parse_pdf_by_pages(self, file_obj):
        """Extract text from PDF file page by page"""
        pages_content = []
        
        try:
            with pdfplumber.open(file_obj) as pdf:
                for page_num, page in enumerate(pdf.pages, 1):
                    page_text = page.extract_text() or ""
                    pages_content.append({
                        'page_number': page_num,
                        'text': page_text,
                        'word_count': len(page_text.split()),
                        'char_count': len(page_text)
                    })
        except Exception as e:
            raise ValueError(f"Error parsing PDF: {str(e)}")
        
        full_text = '\n\n'.join([p['text'] for p in pages_content])
        
        return {
            'pages_content': pages_content,
            'total_pages': len(pages_content),
            'word_count': len(full_text.split()),
            'char_count': len(full_text),
            'full_text': full_text
        }
    
    def _parse_docx_by_pages(self, file_obj):
        """Extract text from DOCX file, estimating pages"""
        try:
            content = file_obj.read()
            file_obj.seek(0)
            doc = Document(BytesIO(content))
            
            paragraphs = []
            for para in doc.paragraphs:
                if para.text.strip():
                    paragraphs.append(para.text)
            
            full_text = '\n\n'.join(paragraphs)
            
            # Estimate pages (approximately 300 words per page)
            words_per_page = 300
            total_words = len(full_text.split())
            estimated_pages = max(1, (total_words + words_per_page - 1) // words_per_page)
            
            # Split content into estimated pages
            pages_content = []
            words = full_text.split()
            
            for page_num in range(estimated_pages):
                start_idx = page_num * words_per_page
                end_idx = min((page_num + 1) * words_per_page, len(words))
                page_words = words[start_idx:end_idx]
                page_text = ' '.join(page_words)
                
                pages_content.append({
                    'page_number': page_num + 1,
                    'text': page_text,
                    'word_count': len(page_words),
                    'char_count': len(page_text)
                })
            
            return {
                'pages_content': pages_content,
                'total_pages': len(pages_content),
                'word_count': total_words,
                'char_count': len(full_text),
                'full_text': full_text
            }
        except Exception as e:
            raise ValueError(f"Error parsing DOCX: {str(e)}")
    
    def _parse_txt_by_pages(self, file_obj):
        """Extract text from TXT file, estimating pages"""
        try:
            content = file_obj.read()
            if isinstance(content, bytes):
                for encoding in ['utf-8', 'latin-1', 'cp1252']:
                    try:
                        full_text = content.decode(encoding)
                        break
                    except UnicodeDecodeError:
                        continue
                else:
                    full_text = content.decode('utf-8', errors='ignore')
            else:
                full_text = content
            
            # Estimate pages (approximately 300 words per page)
            words_per_page = 300
            words = full_text.split()
            total_words = len(words)
            estimated_pages = max(1, (total_words + words_per_page - 1) // words_per_page)
            
            pages_content = []
            for page_num in range(estimated_pages):
                start_idx = page_num * words_per_page
                end_idx = min((page_num + 1) * words_per_page, len(words))
                page_words = words[start_idx:end_idx]
                page_text = ' '.join(page_words)
                
                pages_content.append({
                    'page_number': page_num + 1,
                    'text': page_text,
                    'word_count': len(page_words),
                    'char_count': len(page_text)
                })
            
            return {
                'pages_content': pages_content,
                'total_pages': len(pages_content),
                'word_count': total_words,
                'char_count': len(full_text),
                'full_text': full_text
            }
        except Exception as e:
            raise ValueError(f"Error parsing TXT: {str(e)}")
    
    def _parse_pdf(self, file_obj):
        """Extract text from PDF file"""
        text_content = []
        page_count = 0
        
        try:
            with pdfplumber.open(file_obj) as pdf:
                page_count = len(pdf.pages)
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text_content.append(page_text)
        except Exception as e:
            raise ValueError(f"Error parsing PDF: {str(e)}")
        
        full_text = '\n\n'.join(text_content)
        
        return {
            'text': full_text,
            'pages': page_count,
            'word_count': len(full_text.split()),
            'char_count': len(full_text)
        }
    
    def _parse_docx(self, file_obj):
        """Extract text from DOCX file"""
        try:
            # Read file content into BytesIO
            content = file_obj.read()
            file_obj.seek(0)  # Reset for potential re-read
            doc = Document(BytesIO(content))
            
            paragraphs = []
            for para in doc.paragraphs:
                if para.text.strip():
                    paragraphs.append(para.text)
            
            full_text = '\n\n'.join(paragraphs)
            
            return {
                'text': full_text,
                'pages': max(1, len(paragraphs) // 30),  # Estimate pages
                'word_count': len(full_text.split()),
                'char_count': len(full_text)
            }
        except Exception as e:
            raise ValueError(f"Error parsing DOCX: {str(e)}")
    
    def _parse_txt(self, file_obj):
        """Extract text from TXT file"""
        try:
            content = file_obj.read()
            if isinstance(content, bytes):
                # Try different encodings
                for encoding in ['utf-8', 'latin-1', 'cp1252']:
                    try:
                        full_text = content.decode(encoding)
                        break
                    except UnicodeDecodeError:
                        continue
                else:
                    full_text = content.decode('utf-8', errors='ignore')
            else:
                full_text = content
            
            return {
                'text': full_text,
                'pages': max(1, len(full_text) // 3000),  # Estimate pages
                'word_count': len(full_text.split()),
                'char_count': len(full_text)
            }
        except Exception as e:
            raise ValueError(f"Error parsing TXT: {str(e)}")
