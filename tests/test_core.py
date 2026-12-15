import asyncio
from app.core import review

def test_valid_review():
    async def fake(messages):
        return '{"findings": []}'
    result = asyncio.run(review('diff', fake))
    assert len(result['agents']) == 3
    assert result['human_approval_required']
    assert not result['failed_agents']

def test_invalid_output_fails_closed():
    async def fake(messages):
        return 'not json'
    result = asyncio.run(review('diff', fake))
    assert not result['agents']
    assert len(result['failed_agents']) == 3
