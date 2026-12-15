import os
import json
import uuid
import aio_pika
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field
from hmac import compare_digest

app = FastAPI(title='AI Code Review Agent')
class Request(BaseModel):
    diff: str = Field(min_length=1, max_length=60000)

@app.post('/reviews', status_code=202)
async def submit(body: Request, x_api_key: str = Header(default='')):
    secret = os.environ.get('REVIEW_API_KEY', '')
    if not secret or not compare_digest(secret, x_api_key):
        raise HTTPException(401, 'Unauthorized')
    job = str(uuid.uuid4())
    async with await aio_pika.connect_robust(os.environ['AMQP_URL']) as connection:
        channel = await connection.channel()
        await channel.declare_queue('reviews', durable=True)
        await channel.default_exchange.publish(aio_pika.Message(json.dumps({'id':job, 'diff':body.diff}).encode(), delivery_mode=aio_pika.DeliveryMode.PERSISTENT), routing_key='reviews')
    return {'id':job, 'status':'queued'}

@app.get('/reviews/{job_id}')
async def get_review(job_id: uuid.UUID, x_api_key: str = Header(default='')):
    import asyncpg
    secret = os.environ.get('REVIEW_API_KEY', '')
    if not secret or not compare_digest(secret, x_api_key):
        raise HTTPException(401, 'Unauthorized')
    conn = await asyncpg.connect(os.environ['DATABASE_URL'])
    try:
        value = await conn.fetchval('SELECT report FROM reviews WHERE id=$1', job_id)
    except asyncpg.UndefinedTableError:
        value = None
    finally:
        await conn.close()
    if value is None:
        raise HTTPException(404, 'Result not available')
    return json.loads(value)
