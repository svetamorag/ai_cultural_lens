import os
from config import config
from werkzeug.utils import secure_filename

def save_upload_file(file_obj) -> str:
    """
    Saves an uploaded file to the local filesystem.
    Expects a Flask FileStorage object.
    """
    if not os.path.exists(config.UPLOAD_DIR):
        os.makedirs(config.UPLOAD_DIR)
        
    filename = secure_filename(file_obj.filename)
    file_path = os.path.join(config.UPLOAD_DIR, filename)
    
    file_obj.save(file_path)
        
    return file_path
