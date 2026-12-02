package com.agri.ecommerce.service;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import com.agri.ecommerce.common.exception.ApplicationException;
import com.agri.ecommerce.entity.User;
import com.agri.ecommerce.entity.UserStatus;
import com.agri.ecommerce.entity.Role;
import com.agri.ecommerce.repository.UserRepository;
import java.time.LocalDateTime;
import java.util.Optional;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.ArgumentCaptor;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import org.springframework.test.util.ReflectionTestUtils;

@ExtendWith(MockitoExtension.class)
class EmailVerificationServiceTest {
    @Mock UserRepository users;
    @Mock InvoiceEmailSender mailSender;
    EmailVerificationService service;

    @BeforeEach void setUp() {
        service = new EmailVerificationService(users, mailSender, "https://greenfarm.example/");
    }

    @Test void sendsLinkAndActivatesOnlyAfterValidVerification() {
        User user = new User();
        user.setEmail("customer@gmail.com");
        user.setStatus(UserStatus.PENDING);
        when(mailSender.configured()).thenReturn(true);
        service.sendRegistration(user);

        ArgumentCaptor<String> html = ArgumentCaptor.forClass(String.class);
        verify(mailSender).send(eq("customer@gmail.com"), any(), html.capture(), any());
        String token = html.getValue().split("#token=")[1].split("\\\"")[0];
        assertThat(token).hasSize(43);
        assertThat(user.getActivationToken()).hasSize(64).doesNotContain(token);
        assertThat(user.getActivationExpiresAt()).isAfter(LocalDateTime.now().plusHours(23));
        assertThat(user.getStatus()).isEqualTo(UserStatus.PENDING);

        when(users.findByActivationTokenForUpdate(user.getActivationToken())).thenReturn(Optional.of(user));
        service.verify(token);
        assertThat(user.getStatus()).isEqualTo(UserStatus.ACTIVE);
        assertThat(user.getActivationToken()).isNull();
        assertThat(user.getActivationExpiresAt()).isNull();
        assertThat(user.getEmailVerifiedAt()).isNotNull();
    }

    @Test void allowsLegacyPendingCustomerToRequestFirstVerificationLink() {
        User user = new User();
        ReflectionTestUtils.setField(user, "id", 42L);
        user.setEmail("legacy@gmail.com");
        user.setStatus(UserStatus.PENDING);
        Role role = new Role();
        ReflectionTestUtils.setField(role, "name", "customer");
        user.setRole(role);
        when(mailSender.configured()).thenReturn(true);
        when(users.findByEmailIgnoreCase("legacy@gmail.com")).thenReturn(Optional.of(user));
        when(users.findByIdForCommerceUpdate(42L)).thenReturn(Optional.of(user));

        service.resend("LEGACY@gmail.com");

        assertThat(user.getActivationToken()).hasSize(64);
        assertThat(user.getActivationExpiresAt()).isAfter(LocalDateTime.now().plusHours(23));
        verify(mailSender).send(eq("legacy@gmail.com"), any(), any(), any());
    }

    @Test void rejectsExpiredLink() {
        User user = new User();
        user.setStatus(UserStatus.PENDING);
        user.setActivationExpiresAt(LocalDateTime.now().minusMinutes(1));
        when(users.findByActivationTokenForUpdate(any())).thenReturn(Optional.of(user));
        assertThatThrownBy(() -> service.verify("valid-looking-token"))
            .isInstanceOf(ApplicationException.class)
            .extracting(error -> ((ApplicationException) error).getCode())
            .isEqualTo("INVALID_VERIFICATION_TOKEN");
        assertThat(user.getStatus()).isEqualTo(UserStatus.PENDING);
        verify(users, never()).save(user);
    }
}
