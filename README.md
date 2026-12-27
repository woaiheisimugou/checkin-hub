# 签到中心 (checkin-hub)

个人多平台自动签到合集，基于 GitHub Actions。

## 已接入平台

| 平台 | 脚本 | Workflow | Secret | 频率 (北京时间) |
|---|---|---|---|---|
| 1A2X 社区 | `checkin_1a2x.py` | `.github/workflows/checkin-1a2x.yml` | `A2X_COOKIE` | 每天 08:05 / 20:05 |
| HKPIC 论坛 | `checkin_hkpic.py` | `.github/workflows/checkin-hkpic.yml` | `HKPIC_COOKIE` | 每天 12:00 / 21:00 |

## 新增平台约定

1. **脚本**：根目录放 `checkin_<平台英文>.py`
2. **Workflow**：`.github/workflows/checkin-<平台>.yml`
3. **Secret**：`<平台>_COOKIE`（在 Settings → Secrets and variables → Actions 配置）
4. **保活**：全仓库共用现有的 `heartbeat`（在 `checkin-1a2x.yml` 中），新增 workflow **不要**再复制 heartbeat。
5. **失败通知**：可选共用 `NOTIFY_WEBHOOK` Secret。

## 运行与查看

- 自动运行：按各 workflow 的 cron 时间。
- 手动运行：Actions → 选择对应 workflow → Run workflow。
- 运行日志：Actions 页面查看，注意 Cookie 过期时的失败提示。
- 保活：`heartbeat` 每天写入 `.keepalive` 并提交，防止 60 天无活动导致 schedule 停用。

## 注意

- Cookie 存于 Secrets，不要写进代码。
- Cookie 失效后重新抓取并更新对应 Secret。
- 仓库公开时 Secret 依然安全，但代码和日志会公开，注意不要误提交敏感信息。

---
> 1A2X 签到脚本参考自 [ZhaoSENS/1a2x-checkin](https://github.com/ZhaoSENS/1a2x-checkin)
