import logging
import re
import subprocess
import tempfile
from typing import Any, Dict, List, Optional

from pydantic import BaseModel

from nemo_gym.base_resources_server import (
    BaseResourcesServerConfig,
    BaseVerifyRequest,
    BaseVerifyResponse,
    SimpleResourcesServer,
)

logger = logging.getLogger(__name__)

TEST_CASES = [
    (1, "I"),
    (4, "IV"),
    (9, "IX"),
    (14, "XIV"),
    (42, "XLII"),
    (99, "XCIX"),
    (100, "C"),
    (399, "CCCXCIX"),
    (500, "D"),
    (944, "CMXLIV"),
    (1994, "MCMXCIV"),
    (3999, "MMMCMXCIX"),
]


class ToRomanVerifierConfig(BaseResourcesServerConfig):
    timeout_seconds: float = 10.0


class ToRomanVerifyResponse(BaseVerifyResponse):
    passed: int = 0
    total: int = len(TEST_CASES)
    details: Optional[List[Dict[str, Any]]] = None


def extract_python_code(text: str) -> str:
    pattern = r"```python\s*\n(.*?)```"
    matches = re.findall(pattern, text, re.DOTALL)
    if matches:
        return matches[-1].strip()
    pattern = r"```\s*\n(.*?)```"
    matches = re.findall(pattern, text, re.DOTALL)
    if matches:
        return matches[-1].strip()
    if "def to_roman" in text:
        lines = text.split("\n")
        code_lines = []
        capture = False
        for line in lines:
            if "def to_roman" in line:
                capture = True
            if capture:
                code_lines.append(line)
        return "\n".join(code_lines)
    return text


def run_tests(code: str, timeout: float = 10.0) -> tuple[int, list]:
    test_script = code + "\n\nimport json, sys\nresults = []\n"
    for n, expected in TEST_CASES:
        test_script += f"""
try:
    got = to_roman({n})
    results.append({{"n": {n}, "expected": {expected!r}, "got": got, "pass": got == {expected!r}}})
except Exception as e:
    results.append({{"n": {n}, "expected": {expected!r}, "got": str(e), "pass": False}})
"""
    test_script += "\nprint(json.dumps(results))\n"

    try:
        with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as f:
            f.write(test_script)
            f.flush()
            result = subprocess.run(
                ["python", f.name],
                capture_output=True,
                text=True,
                timeout=timeout,
            )
        if result.returncode == 0:
            import json

            results = json.loads(result.stdout.strip())
            passed = sum(1 for r in results if r["pass"])
            return passed, results
        return 0, [{"error": result.stderr[:500]}]
    except subprocess.TimeoutExpired:
        return 0, [{"error": "timeout"}]
    except Exception as e:
        return 0, [{"error": str(e)}]


class ToRomanVerifier(SimpleResourcesServer):
    config: ToRomanVerifierConfig

    async def verify(self, body: BaseVerifyRequest) -> ToRomanVerifyResponse:
        combined_response = "".join(
            content_item.text
            for output_item in body.response.output
            if output_item.type == "message"
            for content_item in output_item.content
            if content_item.type == "output_text"
        )

        code = extract_python_code(combined_response)
        passed, details = run_tests(code, self.config.timeout_seconds)
        reward = passed / len(TEST_CASES)

        logger.info(f"to_roman verify: {passed}/{len(TEST_CASES)} passed, reward={reward:.3f}")

        return ToRomanVerifyResponse(
            **body.model_dump(),
            reward=reward,
            passed=passed,
            details=details,
        )


if __name__ == "__main__":
    ToRomanVerifier.run_webserver()
