from fastapi import FastAPI

app = FastAPI()

@app.get('/') #endpoint
def hello():
    return {'message':'Hello world'}

@app.get('/about')
def about():
    return {'message':'Srashti is a Software Developer.'}