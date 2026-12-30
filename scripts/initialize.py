#!/usr/bin/env python3
"""深知法律助手 public 版初始化检查。

新用户只用 OAuth 授权登录开通（`scripts/oauth.py login`）；本 Skill 不提供任何
非 OAuth 注册入口。旧 API Key 仅兼容既有凭证读取：
优先进程环境变量 DKNOWC_API_KEY，缺失时从本机专用配置文件
~/.config/dknowc/api_key 读取（不读取、不改写任何 shell 配置文件）。
"""

from __future__ import annotations

import json
import os
import re
import sys
import time
import urllib.request
from pathlib import Path


API_KEY_ENV = "DKNOWC_API_KEY"
MAAS_PLATFORM_URL = "https://platform.dknowc.cn/auth/#/login"
PLACEHOLDER_KEYS = {"", "your_api_key_here", "你的深知法律助手 API Key", "你的深知可信搜索 API Key", "你的深知搜索 API Key"}

# initialize 契约 v2（2026-12-10 定稿）：
# G-1 参数白名单——只接受实现过能力的命名参数，未知参数/位置参数一律报错 exit 2（不静默忽略）。
KNOWN_FLAGS = {"--no-verify-key"}
# 基础链路必需脚本：缺了 skill 就跑不起来。
REQUIRED_SCRIPTS = ("api_key.py", "legal_client.py")
# api_key_source 契约取值：environment / key_file / null（api_key.py 内部仍返回 keyfile 字面量）
SOURCE_ALIASES = {"keyfile": "key_file"}

SKILL_ROOT = Path(__file__).resolve().parent.parent
UPDATE_CATALOG_URL = "https://platform.dknowc.cn/open-api/maas/skills/v1/catalog"
UPDATE_TARGET_SLUGS = ("dknowc-legal-assistant-maas", "trusted-legal", "dknowc-legal-assistant")
UPDATE_DOWNLOAD_PREFIX = "https://down.dknowc.cn/upload/maas/skills/"
UPDATE_DOWNLOAD_NAME = "dknowc-legal-assistant-maas.zip"
UPDATE_INSTALL_DOC = "https://platform.dknowc.cn/agent-docs/skills/install.md"
UPDATE_CACHE_TTL_SECONDS = 24 * 60 * 60
UPDATE_TIMEOUT_SECONDS = 3

sys.path.insert(0, str(Path(__file__).resolve().parent))


def _looks_like_key(value: str) -> bool:
    value = (value or "").strip()
    return value not in PLACEHOLDER_KEYS and value.startswith("sk-")


def _oauth_state_summary():
    """OAuth 登录态摘要（不输出 token）；oauth 模块缺失时视为未登录。"""
    try:
        from oauth import is_logged_in
        return is_logged_in()
    except Exception:
        return None


def check_api_key_config():
    # 环境变量优先，缺失时从专用配置文件读取（不涉及 shell 配置文件）
    api_key = ""
    source = ""
    key_mode = None
    try:
        from api_key import resolve_api_key, key_file_mode
        api_key, source = resolve_api_key()
        key_mode = key_file_mode()
    except ImportError:
        api_key = os.environ.get(API_KEY_ENV, "").strip()
        source = "environment" if api_key else ""
    permission_warning = None
    if source != "environment" and key_mode is not None and (key_mode & 0o077):
        key_path_display = api_key_file_path_display()
        if sys.platform == "win32":
            # Windows 没有 chmod；用 icacls 去掉继承权限并只授予当前用户（2026-12-29 反馈）。
            permission_warning = (
                f"Key 文件权限过宽（{oct(key_mode)}）；建议执行 icacls \"{key_path_display}\" "
                f"/inheritance:r /grant:r \"%USERNAME%:F\"，避免同机其他用户读取。"
            )
        else:
            permission_warning = (
                f"Key 文件权限过宽（{oct(key_mode)}）；建议执行 chmod 600 "
                f"{key_path_display}，避免同机其他用户读取。"
            )
    oauth_info = _oauth_state_summary()
    oauth_ok = bool(oauth_info and oauth_info.get("logged_in"))
    env_key = (os.environ.get(API_KEY_ENV) or "").strip()
    src = SOURCE_ALIASES.get(source, source)
    # 分流（2026-12-24 1.0.14，对齐可信搜索 1.8.15）：
    #   1) DKNOWC_API_KEY 环境变量（显式）→ api_key（最高优先，不静默切账号）
    #   2) OAuth 登录态 → oauth（同 client 共用 ~/.config/dknowc/oauth.json）
    #   3) 本机旧 api_key → api_key（老用户回退，不删 Key）
    #   4) 都没有 → none（新用户默认引导 OAuth 登录）
    if _looks_like_key(api_key) and (source == "environment" or env_key):
        auth_mode = "api_key"
    elif oauth_ok:
        auth_mode = "oauth"
    elif _looks_like_key(api_key):
        auth_mode = "api_key"
    else:
        auth_mode = "none"

    base = {
        "api_key_env": API_KEY_ENV,
        "api_key_source": src or None,
        "key_file_mode": oct(key_mode) if key_mode is not None else None,
        "key_file_permission_warning": permission_warning,
        "key_validated": False,
        "key_validation_error": None,
        "key_validation_note": "默认做一次轻量检索校验；--no-verify-key 可跳过。凭证失效时请重新完成 OAuth 授权。",
        "auth_mode": auth_mode,
        "oauth": oauth_info,
        "oauth_login_command": "python3 scripts/oauth.py login",
    }
    if auth_mode == "oauth":
        return {
            **base,
            "api_key_configured": True,
            "api_key_source": "oauth",
            "api_key_hint": None,
            "search_note": None,
            "key_validation_note": "OAuth 登录态（固定 Public Client dknowc-skill-oauth；本地 token 自动刷新，不调用 /v1/guard）",
            "api_key_check": "OAuth 登录态（固定 Public Client dknowc-skill-oauth；本地 token，自动刷新）",
        }
    if _looks_like_key(api_key):
        return {
            **base,
            "api_key_configured": True,
            "api_key_hint": None,
            "search_note": None,
        }

    return {
        **base,
        "api_key_configured": False,
        "api_key_source": None,
        "api_key_hint": (
            "未检测到可用凭证。请先完成 OAuth 授权：python3 scripts/oauth.py login；"
            "本 Skill 仅支持 OAuth 开通，不提供其他注册入口。"
            f"（{API_KEY_ENV} 为旧 API Key 回退，仍有效。）"
        ),
        "search_note": f"当前缺少可用凭证（OAuth 登录态或 {API_KEY_ENV}），暂时不能查询法律法规、司法解释、政策依据和可信溯源内容。",
    }


def api_key_file_path_display() -> str:
    try:
        from api_key import api_key_file_path
        return str(api_key_file_path())
    except Exception:
        return "~/.config/dknowc/api_key"


# ---------- 版本自检（2026-12-29 反馈）----------

def _parse_version(value: str) -> tuple:
    parts = []
    for piece in str(value or "").split("."):
        m = re.match(r"^(\d+)", piece)
        parts.append(int(m.group(1)) if m else 0)
    return tuple(parts) or (0,)


def _update_cache_path() -> Path:
    """缓存与 api_key 同目录（DKNOWC_CONFIG_DIR / XDG / APPDATA）；按技能隔离文件名。"""
    try:
        from api_key import api_key_file_path
        return api_key_file_path().parent / "update_check_legal.json"
    except Exception:
        return Path.home() / ".config" / "dknowc" / "update_check_legal.json"


def _read_update_cache():
    try:
        return json.loads(_update_cache_path().read_text(encoding="utf-8", errors="ignore"))
    except Exception:
        return None


def _write_update_cache(latest: str, download_url=None, download_name=None) -> None:
    try:
        path = _update_cache_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({
            "checked_at": time.time(),
            "latest_version": latest,
            "download_url": download_url,
            "download_name": download_name,
        }, ensure_ascii=False), encoding="utf-8")
        try:
            os.chmod(path, 0o600)
        except OSError:
            pass
    except Exception:
        pass


def _local_skill_version() -> str:
    try:
        text = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return ""
    for line in text.splitlines()[:40]:
        m = re.match(r'^version:\s*["\']?([0-9][0-9A-Za-z.\-]*)', line.strip())
        if m:
            return m.group(1)
    return ""


def _fetch_catalog_entry():
    try:
        req = urllib.request.Request(UPDATE_CATALOG_URL,
                                     headers={"User-Agent": "dknowc-legal-assistant-update-check"})
        with urllib.request.urlopen(req, timeout=UPDATE_TIMEOUT_SECONDS) as resp:
            payload = json.loads(resp.read().decode("utf-8", errors="ignore"))
        for entry in (payload or {}).get("data") or []:
            if (entry.get("slug") in UPDATE_TARGET_SLUGS
                    or entry.get("canonicalSlug") in UPDATE_TARGET_SLUGS
                    or entry.get("catalogSlug") in UPDATE_TARGET_SLUGS):
                return entry
    except Exception:
        pass
    return None


def _catalog_entry_is_safe(latest, download_url, download_name) -> bool:
    """目录条目硬校验：版本号点分数字、下载地址在官方前缀、包名一致（防更新源被替换）。"""
    if not re.fullmatch(r"\d+(\.\d+)*", str(latest or "")):
        return False
    if not str(download_url or "").startswith(UPDATE_DOWNLOAD_PREFIX):
        return False
    if str(download_name or "") != UPDATE_DOWNLOAD_NAME:
        return False
    return True


def check_update() -> dict:
    """版本自检：远端目录版本 > 本地 SKILL.md version 才提示更新；失败静默降级。

    本 Skill 不带自动升级脚本：只如实给出 current/latest/update_available，
    message 引导通过深知平台安装页更新，不自行下载替换。
    """
    result = {
        "checked": False, "source": None, "current_version": None,
        "latest_version": None, "update_available": False,
        "download_url": None, "download_name": None,
        "install_doc": UPDATE_INSTALL_DOC, "message": None, "reason": None,
    }
    try:
        current = _local_skill_version()
        result["current_version"] = current or None
        if os.environ.get("DKNOWC_UPDATE_CHECK", "").strip() == "0":
            result["reason"] = "disabled_by_env"
            return result
        cache = _read_update_cache()
        if cache and (time.time() - float(cache.get("checked_at") or 0)) < UPDATE_CACHE_TTL_SECONDS:
            latest = str(cache.get("latest_version") or "")
            download_url = cache.get("download_url")
            download_name = cache.get("download_name")
            source = "cache"
        else:
            entry = _fetch_catalog_entry() or {}
            latest = str(entry.get("version") or "")
            download_url = entry.get("downloadUrl")
            download_name = entry.get("downloadName")
            if latest:
                _write_update_cache(latest, download_url, download_name)
            source = "live"
        if not latest:
            result["reason"] = "catalog_unavailable"
            return result
        if not _catalog_entry_is_safe(latest, download_url, download_name):
            result["reason"] = "catalog_entry_rejected"
            return result
        result.update({
            "checked": True, "source": source, "latest_version": latest,
            "download_url": download_url, "download_name": download_name,
        })
        if current and _parse_version(latest) > _parse_version(current):
            result["update_available"] = True
            result["message"] = (
                f"检测到「深知法律助手」有新版本 v{latest}（当前安装 v{current}）。"
                "本 Skill 不自动下载替换，请通过深知平台安装页更新；"
                "当前版本功能完好，可直接继续任务。"
            )
    except Exception:
        result["reason"] = result["reason"] or "error"
    return result


def _verify_key() -> tuple:
    try:
        from legal_client import filter_policies
        # 初始化校验必须“轻量”：最多等 8 秒，避免网络黑洞把每次会话启动拖到 60 秒。
        filter_policies("中华人民共和国劳动合同法", limit=1, timeout=8)
        return True, None, None
    except Exception as exc:
        status = getattr(exc, "status_code", None)
        if status in (401, 403):
            return False, f"Key 校验失败（HTTP {status}）", status
        return False, f"Key 校验请求未完成：{str(exc)[:160]}", status


def _base_blocking_issues() -> list:
    """基础链路检查（与 Key / 网络无关）：包内必需脚本是否齐。

    契约语义：`blocking_issues` 只收「skill 跑不起来」的成因，
    `ready` ⇔ `blocking_issues == []`；缺 Key 属检索链路，进 `search_blocking_issues`。
    """
    scripts_dir = Path(__file__).resolve().parent
    if any(not (scripts_dir / name).is_file() for name in REQUIRED_SCRIPTS):
        return ["package_incomplete"]
    return []


def _parse_args(argv: list) -> dict | None:
    """G-1：未知参数 / 位置参数必须报错（exit 2），不得静默忽略后仍 exit 0。

    返回 None 表示参数非法——此时不输出 JSON、不打 [GATE-PASS] 标记。
    """
    unknown = [arg for arg in argv if arg not in KNOWN_FLAGS]
    if unknown:
        print(
            f"错误：未知参数 {unknown[0]}；initialize.py 只接受命名参数 "
            f"{', '.join(sorted(KNOWN_FLAGS))}（位置参数同样视为参数错误）。",
            file=sys.stderr,
        )
        return None
    return {"no_verify_key": "--no-verify-key" in argv}


def _onboarding(search_ready: bool) -> dict:
    """短授权卡（方案二，五线统一 schema）：权益只写模糊口径，不编造数字。"""
    return {
        "required": not search_ready,
        "headline": "还差一步：授权「深知可信知识服务」后即可开始",
        "cta": {"label": "立即授权", "action": "oauth_login"},
        "benefits": {
            "summary": "开通免费；新用户注册有免费积分，具体以平台页面为准",
            "url": MAAS_PLATFORM_URL,
        },
        "fallback": "浏览器没有打开？可复制授权链接到浏览器打开，或稍后重试。",
    }


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    options = _parse_args(argv)
    if options is None:
        return 2  # 参数错误：不输出 JSON、不打标记

    status = check_api_key_config()
    blocking_issues = _base_blocking_issues()
    search_blocking_issues = []
    if not status["api_key_configured"]:
        search_blocking_issues.append("api_key_missing")

    # 默认做一次轻量联网校验；--no-verify-key 可跳过（离线/快速检查时用）。
    # OAuth 登录态不调用 /v1/guard 校验（2026-12-24，对齐可信搜索 1.8.15 契约）。
    if status["api_key_configured"] and status.get("auth_mode") != "oauth" and not options["no_verify_key"]:
        validated, error, status_code = _verify_key()
        status["key_validated"] = validated
        status["key_validation_error"] = error
        if not validated:
            if status_code in (401, 403):
                search_blocking_issues.append("api_key_invalid")
            else:
                # 网络类失败降级放行：不阻断检索，只把原因写进 search_note。
                status["search_note"] = f"{error}；首次检索可能失败，联网后请重新运行 initialize.py。"

    # ready：基础链路就绪（与 Key 无关）；search_ready：检索链路就绪（契约 §1.5）。
    ready = not blocking_issues
    search_ready = not search_blocking_issues and status["api_key_configured"]

    print(json.dumps({
        **status,
        "python_executable": sys.executable,
        "update": check_update(),
        "blocking_issues": blocking_issues,
        "ready": ready,
        "search_blocking_issues": search_blocking_issues,
        "search_ready": search_ready,
        # guide_message：1–2 句短说明（OAuth-only）；短授权卡结构化字段见 onboarding。
        "guide_message": None if search_ready else (
            "开通「深知可信知识服务」授权后，可查有原文出处的法律条文并生成可逐条回看的溯源报告。"
            "开通免费；新用户注册有免费积分，具体以平台页面为准。"
        ),
        "onboarding": _onboarding(search_ready),
        "maas_platform_url": MAAS_PLATFORM_URL,
        # gate_pass 只表示「脚本成功执行完」（契约 §2.2，成功出口恒 true）；
        # 环境是否就绪一律看 ready / search_ready，不看标记。
        "gate_pass": True,
    }, ensure_ascii=False, indent=2))
    # 跨平台闸门标记：刻意走 stderr（stdout 保持纯 JSON；该口径是已闭环的审核整改项，
    # 契约 §0.2 定「分产品声明」，法律线不迁回 stdout）。
    # 打标条件：只要脚本正常执行完（exit 0）就打，不论 ready / search_ready 真假（契约 §2.2 D-1a）。
    # 文案 5 线统一为「[GATE-PASS] initialize: 执行完成」——后半句只给人看，判据只匹配 [GATE-PASS] token；
    # 刻意不写「环境就绪」：G-0 下标记只代表脚本执行完成，就绪看 JSON 的 ready / search_ready。
    print("[GATE-PASS] initialize: 执行完成", file=sys.stderr)
    return 0


if __name__ == "__main__":
    from console_utf8 import ensure_utf8_stdio
    ensure_utf8_stdio()
    raise SystemExit(main())
