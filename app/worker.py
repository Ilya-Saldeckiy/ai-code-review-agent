import asyncio, json, os
import aio_pika
import asyncpg
from litellm import acompletion
from app.core import review

async def complete(messages):
    result = await acompletion(model=os.environ['LLM_MODEL'], messages=messages, response_format={'type':'json_object'}, timeout=90)
    return result.choices[0].message.content

async def main():
    pool = await asyncpg.create_pool(os.environ['DATABASE_URL'])
    async with pool:
        await pool.execute('CREATE TABLE IF NOT EXISTS reviews (id UUID PRIMARY KEY, report JSONB NOT NULL)')
        async with await aio_pika.connect_robust(os.environ['AMQP_URL']) as conn:
            channel = await conn.channel()
            await channel.set_qos(prefetch_count=1)
            queue = await channel.declare_queue('reviews', durable=True)
            async with queue.iterator() as messages:
                async for message in messages:
                    async with message.process(requeue=False):
                        job = json.loads(message.body)
                        report = await review(job['diff'], complete)
                        await pool.execute('INSERT INTO reviews VALUES ($1,$2) ON CONFLICT (id) DO NOTHING', __import__("uuid").UUID(job["id"]), json.dumps(report))

if __name__ == '__main__':
    asyncio.run(main())
