from fastapi import FastAPI
import uvicorn


app = FastAPI(
    title='Marketplace Store',
    version='0.0.1'
)


@app.get('/health', tags=['Health'])
def request_health() -> dict[str, int]:
    return {'status': 200}


if __name__ == "__main__":
    uvicorn.run(app, host='0.0.0.0', port=8000)
