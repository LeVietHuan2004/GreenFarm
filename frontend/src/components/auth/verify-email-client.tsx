"use client";

import Link from "next/link";
import { FormEvent, useEffect, useRef, useState } from "react";

import { getApiErrorMessage } from "@/lib/api-error";
import { authService } from "@/services/auth-service";

export function VerifyEmailClient() {
  const started = useRef(false);
  const [status, setStatus] = useState<"idle" | "verifying" | "verified" | "error">("idle");
  const [message, setMessage] = useState<string | null>(null);
  const [email, setEmail] = useState("");
  const [sending, setSending] = useState(false);

  useEffect(() => {
    if (started.current) return;
    started.current = true;
    const token = new URLSearchParams(window.location.hash.slice(1)).get("token");
    if (!token) return;
    queueMicrotask(() => setStatus("verifying"));
    void authService.verifyEmail(token).then(() => {
      window.history.replaceState(null, "", window.location.pathname);
      setStatus("verified");
      setMessage("Email đã được xác minh. Bạn có thể đăng nhập.");
    }).catch((error: unknown) => {
      setStatus("error");
      setMessage(getApiErrorMessage(error));
    });
  }, []);

  async function resend(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setSending(true);
    setMessage(null);
    try {
      await authService.resendVerification(email.trim());
      setMessage("Nếu tài khoản đang chờ xác minh và đã qua 1 phút kể từ lần gửi trước, liên kết mới sẽ được gửi đến email của bạn. Hãy kiểm tra cả mục Thư rác.");
    } catch (error) {
      setMessage(getApiErrorMessage(error));
    } finally {
      setSending(false);
    }
  }

  return (
    <div className="form-stack compact">
      {status === "verifying" && <p role="status">Đang xác minh email...</p>}
      {message && <p className={`form-message${status === "error" ? " error" : ""}`} role="status">{message}</p>}
      {status === "verified" && <Link className="primary-button" href="/login">Đăng nhập</Link>}
      {status !== "verified" && status !== "verifying" && (
        <form className="form-stack compact" onSubmit={(event) => void resend(event)}>
          <p>Liên kết hết hạn hoặc chưa nhận được thư? Nhập email đã đăng ký để yêu cầu gửi lại.</p>
          <div className="field-group">
            <label htmlFor="verification-email">Email đăng ký</label>
            <input id="verification-email" type="email" autoComplete="email" required value={email} onChange={(event) => setEmail(event.target.value)} />
          </div>
          <button className="primary-button" disabled={sending}>{sending ? "Đang gửi..." : "Gửi lại email xác minh"}</button>
        </form>
      )}
    </div>
  );
}
