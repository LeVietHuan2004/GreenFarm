import { apiClient } from "@/lib/axios-client";
import type {
  ApiResponse,
  AuthSession,
  ChangePasswordInput,
  LoginInput,
  RegisterInput,
  UpdateProfileInput,
  User
} from "@/types/auth";

export const authService = {
  async login(input: LoginInput): Promise<AuthSession> {
    const response = await apiClient.post<ApiResponse<AuthSession>>(
      "/auth/login",
      input
    );
    return response.data.data;
  },

  async register(input: RegisterInput): Promise<void> {
    await apiClient.post("/auth/register", input);
  },

  async verifyEmail(token: string): Promise<void> {
    await apiClient.post("/auth/verify-email", { token });
  },

  async resendVerification(email: string): Promise<void> {
    await apiClient.post("/auth/resend-verification", { email });
  },

  async getProfile(): Promise<User> {
    const response = await apiClient.get<ApiResponse<User>>("/users/me");
    return response.data.data;
  },

  async updateProfile(input: UpdateProfileInput): Promise<User> {
    const response = await apiClient.patch<ApiResponse<User>>("/users/me", input);
    return response.data.data;
  },

  async uploadAvatar(file: File): Promise<User> {
    const body = new FormData();
    body.append("file", file);
    const response = await apiClient.post<ApiResponse<User>>("/users/me/avatar", body, {
      headers: { "Content-Type": "multipart/form-data" }
    });
    return response.data.data;
  },

  async changePassword(input: ChangePasswordInput): Promise<void> {
    await apiClient.put("/users/me/password", input);
  },

  async logout(refreshToken: string): Promise<void> {
    await apiClient.post("/auth/logout", { refreshToken });
  }
};
