package com.agri.ecommerce.service;

import com.agri.ecommerce.common.exception.ApplicationException;
import com.agri.ecommerce.entity.User;
import com.agri.ecommerce.entity.UserStatus;
import com.agri.ecommerce.repository.UserRepository;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.SecureRandom;
import java.time.LocalDateTime;
import java.util.Base64;
import java.util.HexFormat;
import java.util.Locale;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
public class EmailVerificationService {
    private static final int EXPIRATION_HOURS = 24;
    private final UserRepository users;
    private final InvoiceEmailSender mailSender;
    private final String storefrontUrl;
    private final SecureRandom random = new SecureRandom();

    public EmailVerificationService(UserRepository users, InvoiceEmailSender mailSender,
            @Value("${app.storefront-url:http://localhost:3000}") String storefrontUrl) {
        this.users = users;
        this.mailSender = mailSender;
        this.storefrontUrl = storefrontUrl.replaceAll("/+$", "");
    }

    public void requireConfigured() {
        if (!mailSender.configured()) {
            throw new ApplicationException(HttpStatus.SERVICE_UNAVAILABLE, "VERIFICATION_MAIL_UNAVAILABLE",
                "Chức năng gửi email xác minh chưa được cấu hình. Vui lòng thử lại sau.");
        }
    }

    public void sendRegistration(User user) {
        requireConfigured();
        byte[] bytes = new byte[32];
        random.nextBytes(bytes);
        String token = Base64.getUrlEncoder().withoutPadding().encodeToString(bytes);
        LocalDateTime now = LocalDateTime.now();
        user.setActivationToken(hash(token));
        user.setActivationExpiresAt(now.plusHours(EXPIRATION_HOURS));
        user.setActivationSentAt(now);
        users.save(user);
        String link = storefrontUrl + "/verify-email#token=" + token;
        String html = "<p>Chào bạn,</p><p>Hãy xác minh email để kích hoạt tài khoản GreenFarm.</p>"
            + "<p><a href=\"" + link + "\">Xác minh email</a></p>"
            + "<p>Liên kết có hiệu lực trong 24 giờ và chỉ dùng một lần. "
            + "Nếu bạn không đăng ký tài khoản, hãy bỏ qua email này.</p>";
        try {
            mailSender.send(user.getEmail(), "GreenFarm | Xác minh email đăng ký", html,
                "greenfarm-verification/" + user.getId() + "/" + user.getActivationToken());
        } catch (Exception exception) {
            throw new ApplicationException(HttpStatus.SERVICE_UNAVAILABLE, "VERIFICATION_MAIL_FAILED",
                "Chưa gửi được email xác minh. Vui lòng thử lại sau.");
        }
    }

    @Transactional
    public void verify(String token) {
        User user = users.findByActivationTokenForUpdate(hash(token)).orElseThrow(this::invalidToken);
        if (user.getStatus() != UserStatus.PENDING || user.getActivationExpiresAt() == null
                || !user.getActivationExpiresAt().isAfter(LocalDateTime.now())) {
            throw invalidToken();
        }
        user.setStatus(UserStatus.ACTIVE);
        user.setEmailVerifiedAt(LocalDateTime.now());
        user.setActivationToken(null);
        user.setActivationExpiresAt(null);
        users.save(user);
    }

    @Transactional
    public void resend(String email) {
        requireConfigured();
        User user = users.findByEmailIgnoreCase(email.trim().toLowerCase(Locale.ROOT)).orElse(null);
        if (user == null) return;
        user = users.findByIdForCommerceUpdate(user.getId()).orElse(null);
        if (user == null || user.getStatus() != UserStatus.PENDING || user.getEmailVerifiedAt() != null
                || !"customer".equalsIgnoreCase(user.getRole().getName())) return;
        if (user.getActivationSentAt() != null && user.getActivationSentAt().isAfter(LocalDateTime.now().minusMinutes(1))) return;
        sendRegistration(user);
    }

    private ApplicationException invalidToken() {
        return new ApplicationException(HttpStatus.BAD_REQUEST, "INVALID_VERIFICATION_TOKEN",
            "Liên kết xác minh không hợp lệ hoặc đã hết hạn. Vui lòng yêu cầu gửi lại email.");
    }

    private String hash(String token) {
        try {
            return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256")
                .digest(token.getBytes(StandardCharsets.UTF_8)));
        } catch (Exception exception) {
            throw new IllegalStateException("Không thể tạo mã xác minh", exception);
        }
    }
}
