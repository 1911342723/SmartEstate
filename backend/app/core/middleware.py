"""
自定义中间件。
"""

from starlette.middleware.gzip import GZipMiddleware
from starlette.types import ASGIApp, Receive, Scope, Send


class SSEAwareGZipMiddleware:
    """
    SSE 感知的 GZip 中间件。
    对 SSE 端点路径绕过 GZip 压缩, 防止流式响应被缓冲。
    """

    def __init__(
        self,
        app: ASGIApp,
        minimum_size: int = 1000,
        sse_path_patterns: list[str] | None = None,
    ) -> None:
        self.app = app
        self.gzip_app = GZipMiddleware(app, minimum_size=minimum_size)
        self.sse_path_patterns = sse_path_patterns or []

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] == "http":
            path = scope.get("path", "")
            # 检查是否匹配 SSE 豁免路径
            for pattern in self.sse_path_patterns:
                if path.startswith(pattern):
                    await self.app(scope, receive, send)
                    return
        # 非 SSE 路径走 GZip 压缩
        await self.gzip_app(scope, receive, send)
