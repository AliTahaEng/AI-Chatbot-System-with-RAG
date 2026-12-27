from src.models.conversation import now, to_iso
from src.models.db import db


class Document(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255), nullable=False)
    original_filename = db.Column(db.String(255), nullable=False)
    file_type = db.Column(db.String(50), nullable=False)  # 'pdf', 'docx', 'txt', 'image'
    file_size = db.Column(db.Integer, nullable=False)  # in bytes
    file_path = db.Column(db.String(500), nullable=False)
    content_text = db.Column(db.Text)  # extracted text content
    upload_date = db.Column(db.DateTime, default=now)
    processed = db.Column(db.Boolean, default=False)
    embedding_ids = db.Column(db.Text)  # JSON string of ChromaDB IDs for this document
    
    def __repr__(self):
        return f'<Document {self.id}: {self.original_filename}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'filename': self.filename,
            'original_filename': self.original_filename,
            'file_type': self.file_type,
            'file_size': self.file_size,
            'upload_date': to_iso(self.upload_date),
            'processed': self.processed,
            'content_preview': self.content_text[:200] + '...' if self.content_text and len(self.content_text) > 200 else self.content_text
        }

