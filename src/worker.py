from app.api import app
import asgi

async def on_fetch(request, env, ctx):
    """
    Standard Cloudflare Worker Python entry point.
    Bridges the request to our FastAPI app.
    """
    return await asgi.fetch(app, request, env, ctx)
