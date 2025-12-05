"""Knowledge Base Management Router"""
import os
import glob
from typing import List
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from fastapi.responses import FileResponse
from sqlmodel import Session
from ..db import get_session
from ..config import get_settings
from ..utils.logger import get_logger
from ..services.rag_service import load_index

logger = get_logger(__name__)
settings = get_settings()
router = APIRouter(prefix="/kb", tags=["kb"])


@router.get("/files")
def list_kb_files():
    """List all markdown files in the knowledge base"""
    kb_path = settings.kb_path
    if not os.path.exists(kb_path):
        return {"files": [], "path": kb_path}
    
    files = []
    for file_path in glob.glob(os.path.join(kb_path, "*.md")):
        filename = os.path.basename(file_path)
        stat = os.stat(file_path)
        files.append({
            "name": filename,
            "size": stat.st_size,
            "modified": stat.st_mtime,
        })
    
    return {"files": files, "path": kb_path}


@router.get("/files/{filename}")
def get_kb_file(filename: str):
    """Get content of a KB file"""
    kb_path = settings.kb_path
    file_path = os.path.join(kb_path, filename)
    
    # Security: prevent path traversal
    if not os.path.commonpath([kb_path, file_path]) == kb_path:
        raise HTTPException(status_code=400, detail="Invalid filename")
    
    if not os.path.exists(file_path) or not filename.endswith('.md'):
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(file_path, media_type="text/markdown")


@router.post("/upload")
async def upload_kb_file(file: UploadFile = File(...)):
    """Upload a new markdown file to the knowledge base"""
    if not file.filename.endswith('.md'):
        raise HTTPException(status_code=400, detail="Only .md files are allowed")
    
    kb_path = settings.kb_path
    os.makedirs(kb_path, exist_ok=True)
    
    file_path = os.path.join(kb_path, file.filename)
    
    # Security: prevent path traversal
    if not os.path.commonpath([kb_path, file_path]) == kb_path:
        raise HTTPException(status_code=400, detail="Invalid filename")
    
    try:
        content = await file.read()
        with open(file_path, "wb") as f:
            f.write(content)
        
        logger.info("Uploaded KB file: %s", file.filename)
        return {"message": "File uploaded successfully", "filename": file.filename}
    except Exception as e:
        logger.error("Failed to upload file: %s", e)
        raise HTTPException(status_code=500, detail=f"Failed to upload file: {str(e)}")


@router.delete("/files/{filename}")
def delete_kb_file(filename: str):
    """Delete a KB file"""
    kb_path = settings.kb_path
    file_path = os.path.join(kb_path, filename)
    
    # Security: prevent path traversal
    if not os.path.commonpath([kb_path, file_path]) == kb_path:
        raise HTTPException(status_code=400, detail="Invalid filename")
    
    if not os.path.exists(file_path) or not filename.endswith('.md'):
        raise HTTPException(status_code=404, detail="File not found")
    
    try:
        os.remove(file_path)
        logger.info("Deleted KB file: %s", filename)
        return {"message": "File deleted successfully", "filename": filename}
    except Exception as e:
        logger.error("Failed to delete file: %s", e)
        raise HTTPException(status_code=500, detail=f"Failed to delete file: {str(e)}")


@router.get("/status")
def get_kb_status():
    """Get KB index status"""
    index_path = settings.faiss_index_path
    docs_path = os.path.splitext(index_path)[0] + ".docs"
    
    index_exists = os.path.exists(index_path)
    docs_exists = os.path.exists(docs_path)
    
    index = load_index()
    
    # Get doc count from rag_service
    from ..services import rag_service
    doc_count = len(rag_service.DOCS) if rag_service.DOCS else 0
    
    return {
        "index_exists": index_exists,
        "docs_exists": docs_exists,
        "index_loaded": index is not None,
        "doc_count": doc_count,
        "kb_path": settings.kb_path,
        "index_path": settings.faiss_index_path,
    }


@router.post("/rebuild")
def rebuild_index():
    """Rebuild the FAISS index from KB files"""
    try:
        # Import build_index function directly
        import sys
        import importlib.util
        
        # Get project root (assuming we're in src/app/routers/kb.py)
        current_dir = os.path.dirname(__file__)
        project_root = os.path.abspath(os.path.join(current_dir, '../../..'))
        script_path = os.path.join(project_root, 'scripts', 'build_faiss_index.py')
        
        if not os.path.exists(script_path):
            raise FileNotFoundError(f"Script not found: {script_path}")
        
        # Add project root to path for imports
        if project_root not in sys.path:
            sys.path.insert(0, project_root)
        
        spec = importlib.util.spec_from_file_location("build_faiss_index", script_path)
        if spec is None or spec.loader is None:
            raise ImportError("Failed to load build_faiss_index module")
        
        build_module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(build_module)
        
        # Build the index
        build_module.build_index()
        
        # Reload index in rag_service
        from ..services import rag_service
        rag_service.INDEX = None
        rag_service.DOCS = []
        rag_service.load_index()
        
        logger.info("FAISS index rebuilt successfully")
        return {"message": "Index rebuilt successfully"}
    except Exception as e:
        logger.error("Failed to rebuild index: %s", e)
        import traceback
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Failed to rebuild index: {str(e)}")

