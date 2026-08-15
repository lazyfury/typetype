"""OpenAI 兼容 Chat Completions 直调客户端（仅标准库，零第三方依赖）。

配置（typetype/settings.py 或环境变量）：
  LLM_API_KEY  必填
  LLM_BASE_URL 默认 https://api.openai.com/v1（DeepSeek/Moonshot 等可换）
  LLM_MODEL    默认 gpt-4o-mini
  LLM_TIMEOUT  单次请求超时（秒），默认 120
"""
import json
import urllib.error
import urllib.request

from django.conf import settings


class LLMError(Exception):
    """LLM 调用/解析失败（错误信息可直接展示给用户）"""


def _request(payload):
    url = f"{settings.LLM_BASE_URL}/chat/completions"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {settings.LLM_API_KEY}",
    }
    req = urllib.request.Request(
        url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST"
    )
    try:
        with urllib.request.urlopen(req, timeout=settings.LLM_TIMEOUT) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")[:500]
        raise LLMError(f"LLM 接口返回 HTTP {e.code}：{body}") from e
    except urllib.error.URLError as e:
        raise LLMError(f"LLM 网络错误：{e.reason}") from e
    except Exception as e:  # noqa: BLE001 —— 超时/解码等统一包装
        raise LLMError(f"LLM 请求失败：{e}") from e

    try:
        content = data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as e:
        raise LLMError(f"LLM 响应结构异常：{str(data)[:300]}") from e
    return content


def _parse_json(content):
    text = content.strip()
    # 容错：去掉 ```json ... ``` 围栏
    if text.startswith("```"):
        text = text.strip("`").strip()
        if text.lower().startswith("json"):
            text = text[4:].strip()
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end < start:
        raise LLMError(f"LLM 未返回 JSON：{content[:300]}")
    try:
        return json.loads(text[start : end + 1])
    except json.JSONDecodeError as e:
        raise LLMError(f"LLM 返回的 JSON 无法解析：{e}") from e


def chat_json(messages, temperature=0.2, max_tokens=8192):
    """调用 OpenAI 兼容接口并要求 JSON 输出，返回解析后的 dict。

    messages: [{"role": "system"|"user"|"assistant", "content": "..."}]
    失败抛 LLMError。
    """
    if not settings.LLM_API_KEY:
        raise LLMError(
            "未配置 LLM_API_KEY：请在 backend/ 启动时设置环境变量 "
            "（LLM_API_KEY=...，可选 LLM_BASE_URL / LLM_MODEL）"
        )
    payload = {
        "model": settings.LLM_MODEL,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "response_format": {"type": "json_object"},
    }
    return _parse_json(_request(payload))
