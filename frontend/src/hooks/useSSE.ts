/**
 * SSE 流式请求 Hook。
 * 遵循 PRD 前端规范:
 * - 附加 getAuthHeaders() Token
 * - 正确处理 TextDecoder 分块读取
 * - 忽略 keep-alive 注释行
 * - Ref 与 State 强制同步
 */

import { useCallback, useRef, useState } from 'react';
import { getAuthHeaders } from '../services/api';

export interface SSEEvent {
  type: string;
  data: unknown;
  metadata?: Record<string, unknown>;
}

interface UseSSEOptions {
  onEvent?: (event: SSEEvent) => void;
  onTextDelta?: (text: string) => void;
  onAgentStep?: (step: string) => void;
  onChartConfig?: (config: unknown) => void;
  onError?: (error: string) => void;
  onDone?: () => void;
}

export function useSSE(options: UseSSEOptions = {}) {
  const [isStreaming, setIsStreaming] = useState(false);
  const [streamText, setStreamText] = useState('');
  const [agentSteps, setAgentSteps] = useState<string[]>([]);

  // Ref 与 State 强制同步
  const isStreamingRef = useRef(false);
  const abortControllerRef = useRef<AbortController | null>(null);

  const startStream = useCallback(async (url: string, body?: unknown) => {
    // 清除上一次的流
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
    }

    const controller = new AbortController();
    abortControllerRef.current = controller;

    setIsStreaming(true);
    isStreamingRef.current = true;
    setStreamText('');
    setAgentSteps([]);

    try {
      const response = await fetch(url, {
        method: body ? 'POST' : 'GET',
        headers: {
          'Content-Type': 'application/json',
          ...getAuthHeaders(),
        },
        body: body ? JSON.stringify(body) : undefined,
        signal: controller.signal,
      });

      if (!response.ok || !response.body) {
        throw new Error(`HTTP ${response.status}`);
      }

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let buffer = '';

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n');
        buffer = lines.pop() || '';

        for (const line of lines) {
          const trimmed = line.trim();

          // 忽略 keep-alive 注释行
          if (!trimmed || trimmed.startsWith(':')) continue;

          // 解析 data: 前缀
          if (trimmed.startsWith('data: ')) {
            const jsonStr = trimmed.slice(6);
            try {
              const event: SSEEvent = JSON.parse(jsonStr);
              options.onEvent?.(event);

              switch (event.type) {
                case 'text_delta':
                  setStreamText((prev) => prev + (event.data as string));
                  options.onTextDelta?.(event.data as string);
                  break;
                case 'agent_step':
                  setAgentSteps((prev) => [...prev, event.data as string]);
                  options.onAgentStep?.(event.data as string);
                  break;
                case 'chart_config':
                  options.onChartConfig?.(event.data);
                  break;
                case 'error':
                  options.onError?.(event.data as string);
                  break;
                case 'done':
                  options.onDone?.();
                  break;
              }
            } catch {
              // 忽略无效 JSON
            }
          }
        }
      }
    } catch (err) {
      if ((err as Error).name !== 'AbortError') {
        options.onError?.((err as Error).message);
      }
    } finally {
      setIsStreaming(false);
      isStreamingRef.current = false;
    }
  }, [options]);

  const stopStream = useCallback(() => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
      abortControllerRef.current = null;
    }
    setIsStreaming(false);
    isStreamingRef.current = false;
  }, []);

  return {
    isStreaming,
    streamText,
    agentSteps,
    startStream,
    stopStream,
  };
}
