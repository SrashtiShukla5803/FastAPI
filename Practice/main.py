from fastapi import FastAPI,File,UploadFile
import os

app = FastAPI()#start

UPLOAD_DIR='uploads'#defining the name of the folder
os.makedirs(UPLOAD_DIR,exist_ok=True)#exist_ok is important

@app.post('/upload')
async def upload_file(file:UploadFile=File(...)):
    file_path = os.path.join(UPLOAD_DIR,file.filename)

    with open(file_path,'wb')as f:
        content = await file.read()
        f.write(content) # file ka data disk me likh diya

    return {
        'filename':file.filename,
        'content.type':file.content_type,
        'message':'File Uploaded Successfully'
    }



