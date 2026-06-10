import os
import base64
import json
import logging
from openai import OpenAI
from config import PROMPT_TEMPLATE, FIELD_KEYS

logger = logging.getLogger(__name__)

_client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url=os.getenv("DASHSCOPE_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1"),
)
MODEL = os.getenv("DASHSCOPE_MODEL", "qwen3-vl-plus")


def recognize_image(image_path: str) -> dict:
    """调用通义千问 Vision API 识别图片中的表格内容"""
    with open(image_path, "rb") as f:
        image_data = base64.b64encode(f.read()).decode("utf-8")

    messages = [
        {
            "role": "user",
            "content": [
                {
                    "type": "image_url",
                    "image_url": {"url": f"data:image/jpeg;base64,{image_data}"},
                },
                {"type": "text", "text": PROMPT_TEMPLATE},
            ],
        }
    ]

    try:
        response = _client.chat.completions.create(
            model=MODEL,
            messages=messages,
        )
        raw_text = response.choices[0].message.content

        # 尝试从返回文本中提取 JSON
        json_start = raw_text.find("{")
        json_end = raw_text.rfind("}") + 1
        if json_start != -1 and json_end > json_start:
            json_str = raw_text[json_start:json_end]
            result = json.loads(json_str)
        else:
            # 回退：返回空结果
            logger.warning("OCR 返回无法解析的 JSON: %s", raw_text[:200])
            result = {}

        # 确保所有字段都存在
        final_result = {}
        for key in FIELD_KEYS:
            final_result[key] = result.get(key, "")

        return final_result

    except Exception as e:
        logger.error("OCR 识别失败: %s", str(e))
        # 返回空结果
        return {key: "" for key in FIELD_KEYS}
