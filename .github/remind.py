"""等到 AT（epoch ms）推「時間到了，練完了嗎？」；之後每 15 分鐘再推一次，最多 3 次。
按完成／放棄時 App 會取消這次執行，就不會再推。訂閱內容不印出來。"""
import json, os, time
from pywebpush import webpush, WebPushException

inp = json.load(open(os.environ["GITHUB_EVENT_PATH"], encoding="utf-8"))["inputs"]
sub = json.loads(inp["sub"])
key = os.environ["VAPID_PRIVATE_KEY"].strip()
at = int(inp["at"]) / 1000

def send(n):
    msg = {"title": "時間到了，練完了嗎？", "body": "練完記得按「完成運動」", "tag": "gym-done"}
    try:
        webpush(subscription_info=sub, data=json.dumps(msg, ensure_ascii=False), vapid_private_key=key,
                vapid_claims={"sub": "https://xd1104.github.io"}, ttl=3600)
        print(f"第 {n} 次已送出")
        return True
    except WebPushException as e:
        code = getattr(e.response, "status_code", None)
        print(f"第 {n} 次送不出去：{code} {getattr(e.response, 'text', '')[:200]}")
        return code not in (400, 403, 404, 410)  # 訂閱失效／金鑰不對就不用再試

for n in range(3):
    wait = at + n * 900 - time.time()
    if wait > 0:
        time.sleep(wait)
    if not send(n + 1):
        break
