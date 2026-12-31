"""Every page of allauth, and what has to happen before it is shown. For the tests, the pictures and the preview."""

from collections.abc import Callable
from typing import Any, NamedTuple

from allauth.account.forms import default_token_generator
from allauth.account.models import EmailAddress, EmailConfirmationHMAC
from allauth.account.utils import user_pk_to_url_str
from allauth.idp.oidc.internal.oauthlib import device_codes
from allauth.mfa.models import Authenticator
from allauth.mfa.totp.internal.auth import format_hotp_value, hotp_value, yield_hotp_counters_from_time
from demo.data import PASSWORD, TOTP_SECRET
from django.contrib.auth.models import User
from django.test import Client, override_settings
from django.urls import reverse

AUTHORIZE = (
    "/identity/o/authorize?client_id=reading-list&response_type=code&scope=openid+profile+email"
    "&redirect_uri=https://reading-list.example.com/callback&state=1"
)


class Page(NamedTuple):
    url: str
    html: str


def show(client: Client, address: str, data: dict[str, Any] | None = None, *args: Any) -> Page:
    """The page of a view, or of an address. With `data`, what a form answers."""
    url = address if address.startswith("/") else reverse(address, args=args)
    response = client.get(url, follow=True) if data is None else client.post(url, data, follow=True)
    if response.status_code not in (200, 401):
        raise AssertionError(f"{url} answers {response.status_code}")
    return Page(response.request["PATH_INFO"], response.content.decode())


def totp_code() -> str:
    return format_hotp_value(hotp_value(TOTP_SECRET, next(yield_hotp_counters_from_time())))


def sign_in(client: Client, name: str, *, confirmed: bool = True) -> User:
    """`confirmed`: the password was asked for again, as allauth wants it before changes."""
    user = User.objects.get(username=name)
    client.post(reverse("account_login"), {"login": user.email, "password": PASSWORD})
    if Authenticator.objects.filter(user=user, type=Authenticator.Type.TOTP).exists():
        client.post(reverse("mfa_authenticate"), {"code": totp_code()})
        client.post(reverse("mfa_trust"), {"action": "none"})
    if confirmed:
        client.post(reverse("account_reauthenticate"), {"password": PASSWORD})
    # The message "Successfully signed in" goes away with the first page.
    client.get(reverse("mfa_index"))
    return user


STATES: dict[str, Callable[[Client], Page]] = {}


def state(function: Callable[[Client], Page]) -> Callable[[Client], Page]:
    STATES[function.__name__.replace("_", "-")] = function
    return function


def simple(name: str, address: str, data: dict[str, Any] | None = None, user: str = "") -> None:
    def function(client: Client) -> Page:
        if user:
            sign_in(client, user)
        return show(client, address, data)

    STATES[name] = function


# For visitors
simple("login", "account_login")
simple("login-error", "account_login", {"login": "ada@example.com", "password": "wrong"})
simple("signup", "account_signup")
simple("signup-error", "account_signup", {"email": "nobody", "password1": "1234", "password2": "4321"})
simple("signup-passkey", "account_signup_by_passkey")
simple("login-code", "account_request_login_code")
simple("login-code-confirm", "account_request_login_code", {"email": "ada@example.com"})
simple("password-reset", "account_reset_password")
simple("password-reset-code", "account_reset_password", {"email": "ada@example.com"})
simple("password-reset-sent", "account_reset_password_done")
simple("password-reset-done", "account_reset_password_from_key_done")
simple("inactive", "account_inactive")
simple("social-login", "/accounts/google/login/")
simple("social-cancelled", "socialaccount_login_cancelled")
simple("social-error", "socialaccount_login_error")


@state
def verify_email(client: Client) -> Page:
    data = {"email": "grace@example.com", "password1": PASSWORD, "password2": PASSWORD}
    return show(client, "account_signup", data)


@state
def verify_email_error(client: Client) -> Page:
    verify_email(client)
    return show(client, "account_email_verification_sent", {"code": "XXX-XXX"})


@state
def confirm_email(client: Client) -> Page:
    address = EmailAddress.objects.get(email__startswith="ada.lovelace")
    with override_settings(ACCOUNT_EMAIL_VERIFICATION_BY_CODE_ENABLED=False):
        return show(client, "account_confirm_email", None, EmailConfirmationHMAC(address).key)


@state
def confirm_email_expired(client: Client) -> Page:
    with override_settings(ACCOUNT_EMAIL_VERIFICATION_BY_CODE_ENABLED=False):
        return show(client, "account_confirm_email", None, "wrong")


@state
def password_reset_key(client: Client) -> Page:
    user = User.objects.get(username="ada")
    key = default_token_generator.make_token(user)
    with override_settings(ACCOUNT_PASSWORD_RESET_BY_CODE_ENABLED=False):
        return show(client, "account_reset_password_from_key", None, user_pk_to_url_str(user), key)


@state
def password_reset_key_wrong(client: Client) -> Page:
    return show(client, "account_reset_password_from_key", None, "1", "wrong-key")


@state
def password_reset_new(client: Client) -> Page:
    show(client, "account_reset_password", {"email": "ada@example.com"})
    return show(client, "account_confirm_password_reset_code", {"code": "ABC-DEF"})


@state
def social_signup(client: Client) -> Page:
    form = client.post("/accounts/dummy/login/")["Location"]
    # Without an address, the page asks for one.
    return show(client, form, {"id": "7", "action": "login"})


@state
def mfa_authenticate(client: Client) -> Page:
    return show(client, "account_login", {"login": "mfa@example.com", "password": PASSWORD})


@state
def mfa_trust(client: Client) -> Page:
    mfa_authenticate(client)
    return show(client, "mfa_authenticate", {"code": totp_code()})


# For the account
simple("email", "account_email", user="ada")
simple("email-message", "account_email", {"action_send": "", "email": "ada@example.com"}, user="ada")
simple("email-error", "account_email", {"action_add": "", "email": "ada@example.com"}, user="ada")
simple("password-change", "account_change_password", user="ada")
simple("password-change-error", "account_change_password", {"oldpassword": "x", "password1": "1"}, user="ada")
simple("connections", "socialaccount_connections", user="ada")
simple("mfa-empty", "mfa_index", user="ben")
simple("mfa", "mfa_index", user="mfa")
simple("totp-activate", "mfa_activate_totp", user="ben")
simple("totp-deactivate", "mfa_deactivate_totp", user="mfa")
simple("keys", "mfa_list_webauthn", user="mfa")
simple("key-add", "mfa_add_webauthn", user="ben")
simple("recovery-codes", "mfa_view_recovery_codes", user="mfa")
simple("recovery-codes-generate", "mfa_generate_recovery_codes", user="mfa")
simple("logout", "account_logout", user="ada")
simple("consent", AUTHORIZE, user="ada")


@state
def email_warning(client: Client) -> Page:
    user = sign_in(client, "ben")
    EmailAddress.objects.filter(user=user).delete()
    User.objects.filter(pk=user.pk).update(email="")
    return show(client, "account_email")


@state
def password_set(client: Client) -> Page:
    user = sign_in(client, "ben")
    user.set_unusable_password()
    user.save()
    client.force_login(user, backend="allauth.account.auth_backends.AuthenticationBackend")
    return show(client, "account_set_password")


@state
def key_edit(client: Client) -> Page:
    user = sign_in(client, "mfa")
    key = Authenticator.objects.filter(user=user, type=Authenticator.Type.WEBAUTHN).first()
    return show(client, "mfa_edit_webauthn", None, key.pk)


@state
def key_remove(client: Client) -> Page:
    user = sign_in(client, "mfa")
    key = Authenticator.objects.filter(user=user, type=Authenticator.Type.WEBAUTHN).first()
    return show(client, "mfa_remove_webauthn", None, key.pk)


@state
def reauthenticate(client: Client) -> Page:
    sign_in(client, "ben", confirmed=False)
    return show(client, "mfa_activate_totp")


@state
def mfa_reauthenticate(client: Client) -> Page:
    sign_in(client, "mfa", confirmed=False)
    return show(client, "mfa_reauthenticate")


@state
def sessions(client: Client) -> Page:
    other = Client(headers={"user-agent": "Mozilla/5.0 (Linux; Android 16) AppleWebKit/537.36 Chrome/143.0 Mobile"})
    sign_in(other, "ada")
    sign_in(client, "ada")
    return show(client, "usersessions_list")


@state
def device(client: Client) -> Page:
    sign_in(client, "ada")
    return show(client, "idp:oidc:device_authorization")


@state
def device_confirm(client: Client) -> Page:
    sign_in(client, "ada")
    code = "BCDF-GHJK"
    data = {"device_code": "example", "user_code": code, "interval": 5, "expires_in": 600}
    device_codes.create("television", ["openid", "email"], data, resources=[])
    return show(client, f"{reverse('idp:oidc:device_authorization')}?code={code}")


@state
def app_logout(client: Client) -> Page:
    sign_in(client, "ada")
    return show(client, "idp:oidc:logout")
