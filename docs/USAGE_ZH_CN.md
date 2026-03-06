# Edict Windows 使用说明（简化版）

## 一键启动

```bat
cd C:\Users\Administrator\edict
scripts\start_all_windows.cmd
```

启动后打开：`http://127.0.0.1:7891`

## 一键停止

```bat
cd C:\Users\Administrator\edict
scripts\stop_all_windows.cmd
```

## 一键体检（推荐）

```bat
cd C:\Users\Administrator\edict
scripts\doctor_windows.cmd --fix
```

体检会自动重启并检查：

- gateway RPC
- dashboard 核心 API
- agents 状态接口
- pytest 测试

## 全量 Agent 技能配置

```bat
cd C:\Users\Administrator\edict
python scripts\configure_all_agent_skills.py --owner lin782221-sys --repo skills-hub --branch master
```

## 常见问题

- 页面显示 gateway 异常：先运行 `scripts\doctor_windows.cmd --fix`
- 看板无法访问：确认 `http://127.0.0.1:7891`（不要用 https）
- 唤醒失败：执行一次体检，再重试唤醒
