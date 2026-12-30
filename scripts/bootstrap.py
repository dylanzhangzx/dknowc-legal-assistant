#!/usr/bin/env python3
"""首次实际检索前自动授权（OAuth onboarding 方案二）。

流程：initialize 检查 → 短授权卡（onboarding）→ OAuth login → 复检。
状态：
  ready       已授权/已有可用凭证，不重复弹；
  needs_auth  需要授权但本次未自动弹（能力咨询、非 OAuth 模式、或刚取消/超时后的保护）；
  authorizing 已尝试自动登录但未完成（取消/超时/失败；exit 0，不阻断任务）；
  authorized  自动登录成功且复检 search_ready=true。

仅在任务确需检索/授权能力时传 --auto-login；能力咨询只读 initialize/onboarding 或运行本脚本
不带 --auto-login，只显示短卡、不打开浏览器。取消/超时/失败后不自动反复弹：记录
oauth_auto_state.json（0600，10 分钟保护期），后续 --auto-login 返回 needs_auth 并给重试方式；
用户明确要求重试时加 --retry。退出码恒为 0（参数错误除外），最后一行恒为 JSON。
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, Tuple

from run_paths import ensure_utf8_stdio

SCRIPTS = Path(__file__).resolve().parent
AUTO_STATE_FILE = "oauth_auto_state.json"
AUTO_STATE_TTL_SECONDS = 600
DEFAULT_LOGIN_TIMEOUT = 300

DEFAULT_ONBOARDING = {
    "required": True,
    "headline": "还差一步：授权「深知可信知识服务」后即可开始",
    "cta": {"label": "立即授权", "action": "oauth_login"},
    "benefits": {
        "summary": "开通免费；新用户注册有免费积分，具体以平台页面为准",
        "url": "https://platform.dknowc.cn/auth/#/login",
    },
    "fallback": "浏览器没有打开？可复制授权链接到浏览器打开，或稍后重试。",
}


def _config_dir() -> Path:
    if sys.platform == "win32":
        base = Path(os.environ.get("APPDATA") or Path.home())
    else:
        base = Path(os.environ.get("XDG_CONFIG_HOME") or (Path.home() / ".config"))
    return base / "dknowc"


def auto_state_path() -> Path:
    return _config_dir() / AUTO_STATE_FILE


def _load_auto_state() -> Dict[str, Any]:
    try:
        data = json.loads(auto_state_path().read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _save_auto_state(outcome: str, auth_url: str = "", detail: str = "") -> None:
    try:
        path = auto_state_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({
            "outcome": outcome,
            "at": int(time.time()),
            "auth_url": auth_url or "",
            "detail": (detail or "")[:300],
        }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        try:
            os.chmod(path, 0o600)
        except OSError:
            pass
    except Exception:
        pass


def _clear_auto_state() -> None:
    try:
        auto_state_path().unlink()
    except OSError:
        pass


def _auto_state_blocking() -> Tuple[bool, Dict[str, Any]]:
    st = _load_auto_state()
    if not st:
        return False, {}
    try:
        age = int(time.time()) - int(st.get("at") or 0)
    except Exception:
        return False, st
    if not (0 <= age < AUTO_STATE_TTL_SECONDS):
        return False, st
    if st.get("outcome") not in ("cancelled", "timeout", "failed"):
        return False, st
    return True, st


def run_initialize(no_verify_key: bool = False) -> Tuple[int, Dict[str, Any], str]:
    cmd = [sys.executable, str(SCRIPTS / "initialize.py")]
    if no_verify_key:
        cmd.append("--no-verify-key")
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
    except Exception as exc:  # noqa: BLE001
        return 1, {}, str(exc)
    try:
        payload = json.loads(p.stdout or "")
    except Exception:
        payload = {}
    return p.returncode, payload if isinstance(payload, dict) else {}, (p.stderr or "")


def run_login(timeout: int, no_browser: bool = False) -> Tuple[int, str, str]:
    cmd = [sys.executable, str(SCRIPTS / "oauth.py"), "login"]
    if no_browser:
        cmd.append("--no-browser")
    cmd += ["--timeout", str(int(timeout))]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=max(int(timeout), 1) + 30)
    except subprocess.TimeoutExpired as exc:
        return 124, str(exc.stdout or ""), str(exc.stderr or "")
    except Exception as exc:  # noqa: BLE001
        return 1, "", str(exc)
    return p.returncode, (p.stdout or ""), (p.stderr or "")


def _extract_auth_url(stdout: str) -> str:
    for line in (stdout or "").splitlines():
        m = re.search(r"https?://\S*?/oauth/authorize\S*", line)
        if m:
            return m.group(0).strip()
    return ""


def _login_outcome(rc: int, stderr: str) -> str:
    if rc == 0:
        return "success"
    if rc == 3 or "已取消" in (stderr or ""):
        return "cancelled"
    if rc == 124 or "超时" in (stderr or ""):
        return "timeout"
    return "failed"


def _onboarding(init_payload: Dict[str, Any]) -> Dict[str, Any]:
    value = init_payload.get("onboarding") if isinstance(init_payload, dict) else None
    if isinstance(value, dict) and all(k in value for k in ("required", "headline", "cta", "benefits", "fallback")):
        return value
    return {**DEFAULT_ONBOARDING, "benefits": dict(DEFAULT_ONBOARDING["benefits"]), "cta": dict(DEFAULT_ONBOARDING["cta"])}


def parse_args(argv=None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(
        description="首次实际检索前自动授权（OAuth onboarding）：initialize → 短授权卡 → login → 复检")
    ap.add_argument("--auto-login", action="store_true",
                    help="确需检索/授权能力且未授权时，自动拉起 OAuth 登录；不带则只检查并返回短卡")
    ap.add_argument("--retry", action="store_true",
                    help="用户明确要求重试时，绕过上一次取消/超时后的自动弹保护")
    ap.add_argument("--json", action="store_true", help="只输出最后一行 JSON（推荐）")
    ap.add_argument("--timeout", type=int, default=DEFAULT_LOGIN_TIMEOUT, help="OAuth 授权等待秒数（默认 300）")
    ap.add_argument("--no-browser", action="store_true", help="不自动打开浏览器，只打印授权链接后等待回调")
    ap.add_argument("--no-verify-key", action="store_true", help="initialize 跳过既有 API Key 联网校验")
    return ap.parse_args(argv)


def _emit(payload: Dict[str, Any], json_only: bool) -> None:
    if not json_only:
        onb = payload.get("onboarding") or {}
        print(onb.get("headline") or "")
        benefits = onb.get("benefits") or {}
        if benefits.get("summary"):
            print(benefits["summary"])
        if payload.get("auth_url"):
            print(f"授权链接：{payload['auth_url']}")
        print(onb.get("fallback") or "")
    print(json.dumps(payload, ensure_ascii=False))


def main(argv=None) -> int:
    ensure_utf8_stdio()
    args = parse_args(argv)

    rc, init_payload, init_err = run_initialize(no_verify_key=args.no_verify_key)
    onboarding = _onboarding(init_payload)
    auth_mode = init_payload.get("auth_mode") if init_payload else None
    search_ready = bool(init_payload.get("search_ready"))

    login_attempted = False
    outcome: str | None = None
    auth_url = ""
    detail = ""
    auto_blocked = False
    reason = ""
    state = "needs_auth"
    marker: Dict[str, Any] = {}

    if not init_payload:
        reason = "initialize_failed"
        detail = (init_err or f"initialize exit {rc}")[:300]
    elif search_ready:
        state = "ready"
        _clear_auto_state()
    elif not args.auto_login:
        reason = "auto_login_not_requested"
    elif auth_mode != "none":
        reason = "existing_credential_not_ready"
    else:
        auto_blocked, marker = _auto_state_blocking()
        if auto_blocked and not args.retry:
            reason = f"previous_{marker.get('outcome') or 'failed'}"
            auth_url = str(marker.get("auth_url") or "")
            state = "needs_auth"
        else:
            login_attempted = True
            lrc, lout, lerr = run_login(args.timeout, no_browser=args.no_browser)
            outcome = _login_outcome(lrc, lerr)
            auth_url = _extract_auth_url(lout)
            detail = (lerr or "").strip()[:300]
            if outcome == "success":
                rc2, init2, init2_err = run_initialize(no_verify_key=args.no_verify_key)
                if init2:
                    init_payload = init2
                    onboarding = _onboarding(init2)
                    auth_mode = init2.get("auth_mode")
                    search_ready = bool(init2.get("search_ready"))
                if search_ready:
                    state = "authorized"
                    _clear_auto_state()
                else:
                    state = "authorizing"
                    _save_auto_state("failed", auth_url, (init2_err or "login succeeded but recheck not ready")[:300])
            else:
                state = "authorizing"
                _save_auto_state(outcome, auth_url, detail)

    if state in ("needs_auth", "authorizing"):
        onboarding = {**onboarding, "required": True}
    elif state in ("ready", "authorized"):
        onboarding = {**onboarding, "required": False}

    messages = {
        "ready": "已授权「深知可信知识服务」，无需重复授权。",
        "needs_auth": "需要 OAuth 授权后才能检索；本次未自动弹出授权。",
        "authorizing": "已尝试打开 OAuth 授权页，但授权尚未完成；不阻断任务，可稍后重试。",
        "authorized": "OAuth 授权完成，可以开始检索。",
    }
    payload: Dict[str, Any] = {
        "ok": True,
        "state": state,
        "exit_code": 0,
        "auth_mode": auth_mode,
        "search_ready": search_ready,
        "onboarding": onboarding,
        "guide_message": init_payload.get("guide_message") if init_payload else None,
        "login_attempted": login_attempted,
        "login_outcome": outcome,
        "auth_url": auth_url or None,
        "auto_login_blocked": auto_blocked,
        "reason": reason or None,
        "detail": detail or None,
        "retry_command": "python3 scripts/bootstrap.py --auto-login --retry --json",
        "oauth_login_command": "python3 scripts/oauth.py login",
        "fallback": onboarding.get("fallback"),
        "message": messages[state],
    }
    _emit(payload, args.json)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
