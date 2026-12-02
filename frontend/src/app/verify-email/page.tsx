import type { Metadata } from "next";
import Link from "next/link";

import { AuthShell } from "@/components/auth/auth-shell";
import { VerifyEmailClient } from "@/components/auth/verify-email-client";

export const metadata: Metadata = { title: "Xác minh email" };

export default function VerifyEmailPage() {
  return (
    <AuthShell
      title="Xác minh email"
      description="Kích hoạt tài khoản GreenFarm bằng liên kết được gửi tới hộp thư của bạn."
      footer={<Link href="/login">Đăng nhập</Link>}
    >
      <VerifyEmailClient />
    </AuthShell>
  );
}
