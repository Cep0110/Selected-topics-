import sqlite3

c = sqlite3.connect("portal.db")
c.execute(
    "UPDATE users_auth SET mfa_enabled=0, totp_secret_enc=NULL, "
    "last_totp_step=0, failed_logins=0, locked_until=0 "
    "WHERE username='admin1'"
)
c.commit()
print("admin1 MFA reset")