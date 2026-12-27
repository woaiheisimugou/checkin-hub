#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""hkpic.net (Discuz DSU 签到) 自动签到"""
import os
import re
import sys
import time
import urllib.parse
import urllib.request
import http.cookiejar

BASE = "https://hkpic.net"
PAGE = "/plugin.php?id=dsu_paulsign:sign"
POST_URL = BASE + "/plugin.php?id=dsu_paulsign:sign&operation=qiandao&infloat=1"

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36")

COOKIE_ENV = "HKPIC_COOKIE"
QDXQ = "kx"  # 心情：开心
MAX_ATTEMPTS = 5

def log(msg):
    print("[hkpic] " + str(msg), flush=True)

def build_opener(cookie_str):
    jar = http.cookiejar.CookieJar()
    for part in cookie_str.split(";"):
        part = part.strip()
        if not part or "=" not in part:
            continue
        name, _, value = part.partition("=")
        jar.set_cookie(http.cookiejar.Cookie(
            version=0, name=name.strip(), value=value.strip(), port=None, port_specified=False,
            domain="hkpic.net", domain_specified=True, domain_initial_dot=False,
            path="/", path_specified=True, secure=False,
            expires=None, discard=False, comment=None, comment_url=None,
            rest={"HttpOnly": None}, rfc2109=False,
        ))
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
    opener.addheaders = [
        ("User-Agent", UA),
        ("Accept", "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"),
        ("Accept-Language", "zh-CN,zh;q=0.9,en;q=0.8"),
        ("Referer", BASE + PAGE),
        ("Origin", BASE),
    ]
    return opener

def fetch(opener, url, data=None):
    body = urllib.parse.urlencode(data).encode() if data else None
    last = None
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            req = urllib.request.Request(url, data=body)
            if body:
                req.add_header("Content-Type", "application/x-www-form-urlencoded")
            with opener.open(req, timeout=45) as r:
                return r.status, r.read().decode("utf-8", "replace")
        except Exception as e:
            last = "%s: %s" % (type(e).__name__, e)
            log("第 %d 次请求失败（%s）" % (attempt, last))
            if attempt < MAX_ATTEMPTS:
                time.sleep(5 * attempt)
    return 0, ""

def main():
    cookie = os.environ.get(COOKIE_ENV, "").strip()
    if not cookie:
        log("缺少环境变量 " + COOKIE_ENV)
        return 2

    opener = build_opener(cookie)

    # 1. 打开签到页
    status, html = fetch(opener, BASE + PAGE)
    if status != 200 or "formhash" not in html:
        log("打开签到页失败（status=%s, len=%s），可能网络超时或 Cookie 失效" % (status, len(html)))
        return 3

    # 2. 提取 formhash
    m = re.search(r'name="formhash"\s+value="([^"]+)"', html)
    if not m:
        log("未提取到 formhash，站点结构可能变化")
        return 5
    formhash = m.group(1)

    # 3. 状态判断（未签优先）
    if "請選擇您此刻的心情" in html:
        pass  # 未签到，继续提交
    elif "您今天已經簽到過了" in html:
        log("今日已签到，无需重复操作")
        return 0
    else:
        log("页面未命中已签或未签特征，站点可能改版或 Cookie 失效")
        idx = html.find("心情") if "心情" in html else html.find("您今天已經")
        log("HTML片段：" + re.sub(r"\s+", " ", html[max(0, idx-100):idx+300] if idx != -1 else html[:2000]))
        return 7

    # 4. 提交签到
    data = {
        "formhash": formhash,
        "qdxq": QDXQ,
        "qdmode": "1",
        "todaysay": "",
        "fastreply": "0",
    }
    log("检测到未签到，正在提交签到请求…")
    status, resp = fetch(opener, POST_URL, data)

    if status == 0:
        log("提交签到请求超时失败")
        return 6

    # 5. 结果判断
    if "您今天已經簽到過了" in resp or "簽到成功" in resp:
        log("✅ 签到成功（心情：%s）" % QDXQ)
        return 0
    else:
        log("签到返回未识别到成功特征，打印片段：")
        log(re.sub(r"\s+", " ", resp[:300]))
        return 7

if __name__ == "__main__":
    sys.exit(main())
