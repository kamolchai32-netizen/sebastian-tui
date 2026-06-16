import os
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

app = FastAPI()

BASE = os.path.abspath(r"C:\\Users\\Kamolchai\\Desktop\\SebastianHub-Dashboard")

# Mount static folder under /dashboard
app.mount("/dashboard", StaticFiles(directory=BASE), name="dashboard")

@app.get("/", include_in_schema=False)
async def root():
    return FileResponse(os.path.join(BASE, "index.html"))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("static_server:app", host="0.0.0.0", port=8788, reload=True)
