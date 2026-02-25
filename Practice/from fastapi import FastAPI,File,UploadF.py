from fastapi import FastAPI,File,UploadFile
import os

app = FastAPI()

UPLOAD_DIR = 'uploads'
os.makedirs(UPLOAD_DIR,exist_ok=True)

@app.post('/upload')
async def upload_file(file:UploadFile=File(...)):
    file_path = os.path.join(UPLOAD_DIR,file.filename)

    with upen(file_path,'wb')as f:
        content = await file.read()

        f.write(content)

    return {
        'filename':file.filename,
        'content.type':file.content_type,
        'message':'File uploaded successfully'
    }





