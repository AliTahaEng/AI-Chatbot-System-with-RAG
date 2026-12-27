import logging
import os
from typing import Any, Dict, List

from docx import Document as DocxDocument
from PIL import Image
from pypdf import PdfReader

logger = logging.getLogger(__name__)

class UnreadableText(ValueError):
    """A text file in an encoding that cannot be told; the message is for the user."""


class DocumentProcessor:
    def __init__(self, gemini_client: Any, model: str):
        """
        Initialize document processor with a Gemini client for image analysis
        
        Args:
            gemini_client: google.genai.Client
            model: Name of a Gemini model that reads images
        """
        self.gemini_client = gemini_client
        self.model = model
        logger.info("Document Processor initialized successfully")
    
    def extract_text_from_pdf(self, file_path: str) -> str:
        """
        Extract text from PDF file
        
        Args:
            file_path: Path to PDF file
            
        Returns:
            Extracted text content
        """
        try:
            text = ""
            with open(file_path, 'rb') as file:
                pdf_reader = PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
            
            logger.info(f"Extracted text from PDF: {len(text)} characters")
            return text.strip()
            
        except Exception as e:
            logger.error(f"Error extracting text from PDF: {str(e)}")
            raise
    
    def extract_text_from_docx(self, file_path: str) -> str:
        """
        Extract text from DOCX file
        
        Args:
            file_path: Path to DOCX file
            
        Returns:
            Extracted text content
        """
        try:
            doc = DocxDocument(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            
            logger.info(f"Extracted text from DOCX: {len(text)} characters")
            return text.strip()
            
        except Exception as e:
            logger.error(f"Error extracting text from DOCX: {str(e)}")
            raise
    
    def extract_text_from_txt(self, file_path: str) -> str:
        """
        Extract text from TXT file
        
        Args:
            file_path: Path to TXT file
            
        Returns:
            File content
        """
        try:
            # Notepad marks the start of a file; without the mark it is taken for UTF-8
            with open(file_path, 'rb') as file:
                raw = file.read()
            text = raw.decode('utf-16' if raw[:2] in (b'\xff\xfe', b'\xfe\xff') else 'utf-8-sig')
            
            logger.info(f"Extracted text from TXT: {len(text)} characters")
            return text.strip()
            
        except UnicodeDecodeError:
            raise UnreadableText('This text file is not saved as UTF-8. Save it again as UTF-8 and upload it')
        except Exception as e:
            logger.error(f"Error extracting text from TXT: {str(e)}")
            raise
    
    def analyze_image_with_gemini(self, file_path: str) -> str:
        """
        Analyze image using Gemini Vision API
        
        Args:
            file_path: Path to image file
            
        Returns:
            Image description and extracted text
        """
        try:
            # Open and prepare image
            image = Image.open(file_path)
            
            # Create prompt for image analysis
            prompt = """Please analyze this image and provide:
1. A detailed description of what you see
2. Any text content that appears in the image (OCR)
3. Key information or data that might be relevant for document search

Format your response as:
DESCRIPTION: [detailed description]
TEXT_CONTENT: [any text found in the image]
KEY_INFO: [important information or data]"""
            
            # Generate content using Gemini Vision
            response = self.gemini_client.models.generate_content(model=self.model, contents=[prompt, image])
            
            logger.info(f"Analyzed image with Gemini: {len(response.text)} characters")
            return response.text
            
        except Exception as e:
            logger.error(f"Error analyzing image with Gemini: {str(e)}")
            raise
    
    def process_document(self, file_path: str, file_type: str, original_filename: str) -> Dict[str, Any]:
        """
        Process document and extract text content
        
        Args:
            file_path: Path to the uploaded file
            file_type: Type of file (pdf, docx, txt, image)
            original_filename: Original filename
            
        Returns:
            Dictionary with extracted content and metadata
        """
        try:
            content_text = ""
            
            # Extract text based on file type
            if file_type.lower() == 'pdf':
                content_text = self.extract_text_from_pdf(file_path)
            elif file_type.lower() == 'docx':
                content_text = self.extract_text_from_docx(file_path)
            elif file_type.lower() == 'txt':
                content_text = self.extract_text_from_txt(file_path)
            elif file_type.lower() in ['jpg', 'jpeg', 'png', 'gif', 'bmp', 'webp']:
                content_text = self.analyze_image_with_gemini(file_path)
            else:
                raise ValueError(f"Unsupported file type: {file_type}")
            
            # Get file size
            file_size = os.path.getsize(file_path)
            
            result = {
                'content_text': content_text,
                'file_size': file_size,
                'processed': True,
                'metadata': {
                    'original_filename': original_filename,
                    'file_type': file_type,
                    'content_length': len(content_text)
                }
            }
            
            logger.info(f"Successfully processed document: {original_filename}")
            return result
            
        except Exception as e:
            logger.error(f"Error processing document {original_filename}: {str(e)}")
            raise
    
    def chunk_text(self, text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
        """
        Split text into overlapping chunks for better embedding
        
        Args:
            text: Text to chunk
            chunk_size: Size of each chunk
            overlap: Overlap between chunks
            
        Returns:
            List of text chunks
        """
        try:
            if len(text) <= chunk_size:
                return [text]
            
            chunks = []
            start = 0
            
            while start < len(text):
                end = start + chunk_size
                
                # Try to break at sentence boundary
                if end < len(text):
                    # Look for sentence endings
                    for i in range(end, max(start + chunk_size - 100, start), -1):
                        if text[i] in '.!?':
                            end = i + 1
                            break
                
                chunk = text[start:end].strip()
                if chunk:
                    chunks.append(chunk)
                
                if end >= len(text):
                    break
                start = end - overlap
            
            logger.info(f"Split text into {len(chunks)} chunks")
            return chunks
            
        except Exception as e:
            logger.error(f"Error chunking text: {str(e)}")
            return [text]  # Return original text if chunking fails
    
    def prepare_documents_for_embedding(self, content_text: str, metadata: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Prepare document content for embedding by chunking and adding metadata
        
        Args:
            content_text: Extracted text content
            metadata: Document metadata
            
        Returns:
            List of document chunks ready for embedding
        """
        try:
            # Chunk the text
            chunks = self.chunk_text(content_text)
            
            # Prepare documents for embedding
            documents = []
            for i, chunk in enumerate(chunks):
                doc_metadata = metadata.copy()
                doc_metadata.update({
                    'chunk_index': i,
                    'total_chunks': len(chunks),
                    'chunk_id': f"{metadata.get('original_filename', 'unknown')}_{i}"
                })
                
                documents.append({
                    'text': chunk,
                    'metadata': doc_metadata
                })
            
            logger.info(f"Prepared {len(documents)} document chunks for embedding")
            return documents
            
        except Exception as e:
            logger.error(f"Error preparing documents for embedding: {str(e)}")
            raise

