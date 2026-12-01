import uvicorn

from app.config.settings import settings

if __name__ == "__main__":
    uvicorn.run("app.app:app", host=settings.host, port=settings.port, reload=settings.debug)
