import json
import logging
import os
import uuid

from flask import Blueprint, abort, current_app, jsonify, request
from werkzeug.exceptions import HTTPException

from src.models.conversation import Conversation, Message, now
from src.models.db import db
from src.models.document import Document
from src.services.document_processor import UnreadableText

MAX_MESSAGE_LENGTH = 10_000

logger = logging.getLogger(__name__)

chat_bp = Blueprint('chat', __name__)


def text_field(name, max_length):
    """A text of the JSON body, or '' when it is missing. Anything else is refused."""
    body = request.get_json(silent=True)
    value = body.get(name, '') if isinstance(body, dict) else None
    if not isinstance(value, str) or len(value) > max_length:
        abort(400, f"'{name}' must be a text of at most {max_length} characters")
    return value.strip()


@chat_bp.route('/conversations', methods=['GET'])
def get_conversations():
    """Get all conversations"""
    try:
        conversations = Conversation.query.order_by(Conversation.updated_at.desc()).all()
        return jsonify([conv.to_dict() for conv in conversations])
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting conversations: {str(e)}")
        return jsonify({'error': 'Failed to get conversations'}), 500

@chat_bp.route('/conversations', methods=['POST'])
def create_conversation():
    """Create a new conversation"""
    try:
        title = text_field('title', 200) or 'New Conversation'
        
        conversation = Conversation(title=title)
        db.session.add(conversation)
        db.session.commit()
        
        return jsonify(conversation.to_dict()), 201
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating conversation: {str(e)}")
        return jsonify({'error': 'Failed to create conversation'}), 500

@chat_bp.route('/conversations/<int:conversation_id>', methods=['GET'])
def get_conversation(conversation_id):
    """Get a specific conversation with messages"""
    try:
        conversation = db.get_or_404(Conversation, conversation_id)
        messages = Message.query.filter_by(conversation_id=conversation_id).order_by(Message.timestamp).all()
        
        result = conversation.to_dict()
        result['messages'] = [msg.to_dict() for msg in messages]
        
        return jsonify(result)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting conversation {conversation_id}: {str(e)}")
        return jsonify({'error': 'Failed to get conversation'}), 500

@chat_bp.route('/conversations/<int:conversation_id>', methods=['DELETE'])
def delete_conversation(conversation_id):
    """Delete a conversation and all its messages"""
    try:
        conversation = db.get_or_404(Conversation, conversation_id)
        db.session.delete(conversation)
        db.session.commit()
        
        return '', 204
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting conversation {conversation_id}: {str(e)}")
        return jsonify({'error': 'Failed to delete conversation'}), 500

@chat_bp.route('/conversations/<int:conversation_id>/messages', methods=['POST'])
def send_message(conversation_id):
    """Send a message and get AI response"""
    try:
        rag_service = current_app.extensions['rag_service']
        if not rag_service:
            return jsonify({'error': 'GEMINI_API_KEY is not set'}), 503
            
        user_message = text_field('message', MAX_MESSAGE_LENGTH)
        
        if not user_message:
            return jsonify({'error': 'Message cannot be empty'}), 400
        
        # Get conversation
        conversation = db.get_or_404(Conversation, conversation_id)
        
        # Get conversation history, before the new message joins it
        messages = Message.query.filter_by(conversation_id=conversation_id).order_by(Message.timestamp).all()
        conversation_history = [{'role': msg.role, 'content': msg.content} for msg in messages]
        
        # Save user message
        user_msg = Message(
            conversation_id=conversation_id,
            role='user',
            content=user_message
        )
        db.session.add(user_msg)
        
        # Process query with RAG
        rag_result = rag_service.process_query(user_message, conversation_history)
        ai_response = rag_result['response']
        
        # Save AI response
        ai_msg = Message(
            conversation_id=conversation_id,
            role='assistant',
            content=ai_response
        )
        db.session.add(ai_msg)
        
        # Update conversation timestamp
        conversation.updated_at = now()
        
        db.session.commit()
        
        return jsonify({
            'user_message': user_msg.to_dict(),
            'ai_response': ai_msg.to_dict(),
            'relevant_documents': rag_result.get('relevant_documents', [])
        })
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error sending message: {str(e)}")
        db.session.rollback()
        return jsonify({'error': 'Failed to process message'}), 500

@chat_bp.route('/documents', methods=['GET'])
def get_documents():
    """Get all uploaded documents"""
    try:
        documents = Document.query.order_by(Document.upload_date.desc()).all()
        return jsonify([doc.to_dict() for doc in documents])
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting documents: {str(e)}")
        return jsonify({'error': 'Failed to get documents'}), 500

@chat_bp.route('/documents', methods=['POST'])
def upload_document():
    """Upload and process a document"""
    file_path = None
    embedding_ids = []
    try:
        document_processor = current_app.extensions['document_processor']
        rag_service = current_app.extensions['rag_service']
        if not document_processor or not rag_service:
            return jsonify({'error': 'GEMINI_API_KEY is not set'}), 503
            
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Validate file type
        allowed_extensions = {'pdf', 'docx', 'txt', 'jpg', 'jpeg', 'png', 'gif', 'bmp', 'webp'}
        file_extension = file.filename.rsplit('.', 1)[1].lower() if '.' in file.filename else ''
        
        if file_extension not in allowed_extensions:
            return jsonify({'error': f'File type not supported. Allowed: {", ".join(allowed_extensions)}'}), 400
        
        # Create uploads directory
        upload_dir = current_app.config['UPLOAD_DIR']
        os.makedirs(upload_dir, exist_ok=True)
        
        # Save file
        filename = os.path.basename(file.filename)  # shown to people, never used as a path
        unique_filename = f"{uuid.uuid4()}.{file_extension}"
        file_path = os.path.join(upload_dir, unique_filename)
        file.save(file_path)
        
        # Process document
        processing_result = document_processor.process_document(
            file_path, file_extension, filename
        )
        
        if not processing_result['content_text']:
            os.remove(file_path)
            return jsonify({'error': 'No text was found in this file'}), 422

        # Prepare documents for embedding
        documents_for_embedding = document_processor.prepare_documents_for_embedding(
            processing_result['content_text'],
            {
                'filename': unique_filename,
                'original_filename': filename,
                'file_type': file_extension
            }
        )

        # Add to vector database. This takes a while, so the SQL database is not touched before it is done
        embedding_ids = rag_service.add_documents(documents_for_embedding)

        # Save document record
        document = Document(
            filename=unique_filename,
            original_filename=filename,
            file_type=file_extension,
            file_size=processing_result['file_size'],
            file_path=file_path,
            content_text=processing_result['content_text'],
            processed=processing_result['processed'],
            embedding_ids=json.dumps(embedding_ids)
        )
        db.session.add(document)
        db.session.commit()

        return jsonify({
            'document': document.to_dict(),
            'chunks_created': len(embedding_ids),
            'message': 'Document uploaded and processed successfully'
        }), 201
        
    except HTTPException:
        raise
    except UnreadableText as e:
        os.remove(file_path)
        return jsonify({'error': str(e)}), 422
    except Exception as e:
        logger.error(f"Error uploading document: {str(e)}")
        db.session.rollback()
        if embedding_ids:
            rag_service.delete_documents(embedding_ids)
        if file_path and os.path.exists(file_path):
            os.remove(file_path)
        return jsonify({'error': 'Failed to upload document'}), 500

@chat_bp.route('/documents/<int:document_id>', methods=['DELETE'])
def delete_document(document_id):
    """Delete a document and its embeddings"""
    try:
        rag_service = current_app.extensions['rag_service']
        if not rag_service:
            return jsonify({'error': 'GEMINI_API_KEY is not set'}), 503

        document = db.get_or_404(Document, document_id)
        
        # Delete embeddings from vector database
        if document.embedding_ids:
            embedding_ids = json.loads(document.embedding_ids)
            rag_service.delete_documents(embedding_ids)
        
        # Delete file
        if os.path.exists(document.file_path):
            os.remove(document.file_path)
        
        # Delete database record
        db.session.delete(document)
        db.session.commit()
        
        return '', 204
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting document {document_id}: {str(e)}")
        return jsonify({'error': 'Failed to delete document'}), 500

@chat_bp.route('/stats', methods=['GET'])
def get_stats():
    """Get system statistics"""
    try:
        conversation_count = Conversation.query.count()
        message_count = Message.query.count()
        document_count = Document.query.count()
        
        vector_stats = {}
        rag_service = current_app.extensions['rag_service']
        if rag_service:
            vector_stats = rag_service.get_collection_stats()
        
        return jsonify({
            'conversations': conversation_count,
            'messages': message_count,
            'documents': document_count,
            'vector_database': vector_stats
        })
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting stats: {str(e)}")
        return jsonify({'error': 'Failed to get statistics'}), 500

