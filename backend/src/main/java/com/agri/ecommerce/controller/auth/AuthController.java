package com.agri.ecommerce.controller.auth;

import com.agri.ecommerce.common.base.ApiResponse;
import com.agri.ecommerce.dto.request.LoginRequest;
import com.agri.ecommerce.dto.request.RegisterRequest;
import com.agri.ecommerce.dto.request.RefreshTokenRequest;
import com.agri.ecommerce.dto.response.AuthResponse;
import com.agri.ecommerce.service.AuthService;
import com.agri.ecommerce.service.EmailVerificationService;
import com.agri.ecommerce.service.PasswordResetService;
import com.agri.ecommerce.dto.request.ForgotPasswordRequest;
import com.agri.ecommerce.dto.request.ResetPasswordRequest;
import com.agri.ecommerce.dto.request.EmailVerificationRequest;
import com.agri.ecommerce.dto.request.ResendVerificationRequest;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/auth")
public class AuthController {

    private final AuthService authService;
    private final PasswordResetService passwordReset;
    private final EmailVerificationService emailVerification;

    public AuthController(AuthService authService, PasswordResetService passwordReset, EmailVerificationService emailVerification) {
        this.authService = authService;
        this.passwordReset = passwordReset;
        this.emailVerification = emailVerification;
    }

    @PostMapping("/forgot-password")
    public ApiResponse<Void> forgotPassword(@Valid @RequestBody ForgotPasswordRequest request) {
        passwordReset.request(request.email());
        return ApiResponse.success("Nếu email hợp lệ, hướng dẫn đặt lại mật khẩu sẽ được gửi.", null);
    }

    @PostMapping("/reset-password")
    public ApiResponse<Void> resetPassword(@Valid @RequestBody ResetPasswordRequest request) {
        passwordReset.reset(request.token(), request.newPassword());
        return ApiResponse.success("Đã đặt lại mật khẩu. Hãy đăng nhập lại.", null);
    }

    @PostMapping("/register")
    public ResponseEntity<ApiResponse<Void>> register(
        @Valid @RequestBody RegisterRequest request
    ) {
        authService.register(request);
        return ResponseEntity.status(HttpStatus.CREATED)
            .body(ApiResponse.success("Đã gửi liên kết xác minh đến email của bạn.", null));
    }

    @PostMapping("/verify-email")
    public ApiResponse<Void> verifyEmail(@Valid @RequestBody EmailVerificationRequest request) {
        emailVerification.verify(request.token());
        return ApiResponse.success("Email đã được xác minh. Bạn có thể đăng nhập.", null);
    }

    @PostMapping("/resend-verification")
    public ApiResponse<Void> resendVerification(@Valid @RequestBody ResendVerificationRequest request) {
        emailVerification.resend(request.email());
        return ApiResponse.success("Nếu tài khoản đang chờ xác minh và đã qua thời gian chờ, liên kết mới sẽ được gửi đến email của bạn.", null);
    }

    @PostMapping("/login")
    public ApiResponse<AuthResponse> login(@Valid @RequestBody LoginRequest request) {
        return ApiResponse.success("Dang nhap thanh cong", authService.login(request));
    }

    @PostMapping("/refresh")
    public ApiResponse<AuthResponse> refresh(@Valid @RequestBody RefreshTokenRequest request) {
        return ApiResponse.success("Làm mới phiên đăng nhập thành công", authService.refresh(request.refreshToken()));
    }

    @PostMapping("/logout")
    public ApiResponse<Void> logout(@Valid @RequestBody RefreshTokenRequest request) {
        authService.logout(request.refreshToken());
        return ApiResponse.success("Đăng xuất thành công", null);
    }
}
