#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""hkpic.net (Discuz DSU 签到) 自动签到"""
import os
import re
import sys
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

def main():
    cookie = os.environ.get(COOKIE_ENV, "").strip()
    if not cookie:
        log("缺少环境变量 " + COOKIE_ENV)
        return 2

    opener = build_opener(cookie)

    # 1. 打开签到页
    try:
        req = urllib.request.Request(BASE + PAGE)
        with opener.open(req, timeout=30) as r:
            html = r.read().decode("utf-8", "replace")
    except Exception as e:
        log("打开签到页失败：%s" % e)
        return 3

    if "formhash" not in html:
        log("未能获取签到页面或 Cookie 已失效")
        return 4

    # 2. 提取 formhash
    m = re.search(r'name="formhash"\s+value="([^"]+)"', html)
    if not m:
        log("未提取到 formhash，站点结构可能变化")
        return 5
    formhash = m.group(1)

    # 3. 如果已经签到过，检查页面特征
    if "今日已经签到" in html or "已经签到过了" in html or "今日已签到" in html:
        log("今日已签到，无需重复操作")
        return 0

    # 4. 提交签到
    data = urllib.parse.urlencode({
        "formhash": formhash,
        "qdxq": QDXQ,
        "qdmode": "1",
        "todaysay": "",
        "fastreply": "0",
    }).encode()

    try:
        req = urllib.request.Request(POST_URL, data=data)
        req.add_header("Content-Type", "application/x-www-form-urlencoded")
        with opener.open(req, timeout=30) as r:
            resp = r.read().decode("utf-8", "replace")
    except Exception as e:
        log("提交签到失败：%s" % e)
        return 6

    # 5. 结果判断
    if "签到成功" in resp or "已经签到" in resp or "今日已签到" in resp:
        log("✅ 签到成功（心情：%s）" % QDXQ)
        return 0
    elif "未登录" in resp or "请先登录" in resp:
        log("Cookie 已失效，请更新 Secret " + COOKIE_ENV)
        return 4
    else:
        log("签到返回异常，可能已签到或触发限制")
        log("响应片段：" + re.sub(r"\s+", " ", resp[:300]))
        return 7

if __name__ == "__main__":
    sys.exit(main())
