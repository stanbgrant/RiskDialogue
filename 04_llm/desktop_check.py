"""Run one synthetic QA on the desktop over SSH, without exposing Ollama."""
import json
import subprocess
import time
import urllib.request
from contextlib import contextmanager


@contextmanager
def tunnel():
    # A dedicated loopback port keeps Ollama private on both machines.
    with subprocess.Popen([
        "ssh", "-N", "-T", "-o", "BatchMode=yes", "-o", "ExitOnForwardFailure=yes",
        "-o", "ConnectTimeout=10", "-L", "127.0.0.1:21434:127.0.0.1:11434", "desktop"
    ]) as ssh:
        try:
            client = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            base = "http://127.0.0.1:21434/api/"
            for _ in range(40):
                time.sleep(.5)
                if ssh.poll() is not None:
                    raise RuntimeError("SSH failed or port 21434 is occupied")
                try:
                    with client.open(base + "tags", timeout=3) as response:
                        json.load(response)
                    break
                except OSError:
                    continue
            else:
                raise RuntimeError("Ollama unavailable")
            yield client, base
        finally:
            if ssh.poll() is None:
                ssh.terminate()


if __name__ == "__main__":
    payload = {
        "model": "deepseek-r1:14b", "stream": False, "format": "json",
        "options": {"temperature": 0, "num_ctx": 4096, "num_predict": 512},
        "prompt": """判断投资者是否担忧回款风险、回答是否缺少具体解释。只输出JSON，risk和gap分别为整数1（是）或0（否）。
问：应收款翻倍，是否存在回款风险？答：请大家放心，感谢关注。"""
    }
    with tunnel() as (client, base):
        request = urllib.request.Request(base + "generate", json.dumps(payload).encode(),
                                         {"Content-Type": "application/json"})
        with client.open(request, timeout=180) as response:
            result = json.load(response)
        print(result["model"], result["response"])
        with client.open(base + "ps", timeout=10) as response:
            for model in json.load(response)["models"]:
                print(model["name"], "VRAM MiB", model["size_vram"] // 2**20)
        assert json.loads(result["response"]) == {"risk": 1, "gap": 1}
