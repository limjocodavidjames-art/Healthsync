import os
import time
import random
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv

from app.services.supabase_client import supabase

load_dotenv()

SMTP_EMAIL = os.getenv("SMTP_EMAIL")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")


# ─────────────────────────────────────────────
#  In-memory session  (replaces Flask session)
# ─────────────────────────────────────────────
_current_user = None


def set_session(user: dict):
    global _current_user
    _current_user = user


def get_session():
    return _current_user


def is_logged_in():
    return _current_user is not None


def get_user_id():
    return _current_user["user_id"] if _current_user else None


def get_user_role():
    return _current_user.get("role", "user") if _current_user else ""


def get_full_name():
    if not _current_user:
        return ""
    fname = _current_user.get("fname", "")
    mi = _current_user.get("mi", "")
    lname = _current_user.get("lname", "")
    parts = [fname, f"{mi}." if mi else "", lname]
    return " ".join(p for p in parts if p).strip()


def get_email():
    return _current_user.get("email", "") if _current_user else ""


def clear_session():
    global _current_user
    _current_user = None


# ─────────────────────────────────────────────
#  OTP store
# ─────────────────────────────────────────────
otp_store = {}


def _generate_otp():
    return str(random.randint(100000, 999999))


def _send_otp_email(recipient_email, otp_code):
    try:
        if not SMTP_EMAIL or not SMTP_PASSWORD:
            return (
                False,
                "SMTP credentials not set in .env (SMTP_EMAIL, SMTP_PASSWORD).",
            )

        msg = MIMEMultipart("alternative")
        msg["Subject"] = "Your HealthSync Verification Code"
        msg["From"] = SMTP_EMAIL
        msg["To"] = recipient_email

        body = f"""
        <html>
        <body style="font-family:Segoe UI,Arial,sans-serif;
                     background:#f8fafc;padding:30px;">
          <div style="max-width:420px;margin:auto;background:white;
                      border-radius:12px;padding:35px;
                      border:1px solid #e2e8f0;">
            <h2 style="color:#0f172a;">❤️ Barangay HealthSync</h2>
            <p style="color:#475569;">
              Thank you for signing up!<br>
              Use the code below to verify your account:
            </p>
            <div style="text-align:center;margin:30px 0;">
              <span style="font-size:36px;font-weight:800;
                           letter-spacing:10px;color:#2563eb;">
                {otp_code}
              </span>
            </div>
            <p style="color:#64748b;font-size:13px;">
              This code expires in <strong>10 minutes</strong>.<br>
              If you did not sign up, ignore this email.
            </p>
          </div>
        </body>
        </html>
        """
        msg.attach(MIMEText(body, "html"))

        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=10) as server:
            server.login(SMTP_EMAIL, SMTP_PASSWORD)
            server.sendmail(SMTP_EMAIL, recipient_email, msg.as_string())

        return True, "OTP sent."

    except smtplib.SMTPAuthenticationError:
        return False, (
            "Gmail authentication failed.\n"
            "Use an App Password, not your Gmail password.\n"
            "Google Account → Security → 2-Step Verification → App Passwords"
        )
    except OSError as e:
        # Catches [Errno 11001] getaddrinfo failed (no internet / DNS failure)
        return False, (
            "Cannot connect to Gmail SMTP.\n"
            "Please check your internet connection.\n"
            f"Detail: {e}"
        )
    except Exception as e:
        return False, f"Failed to send email: {e}"


# ─────────────────────────────────────────────
#  Register
# ─────────────────────────────────────────────
def register_user_controller(fname, mi, lname, email, password):
    """
    Inputs are already normalized by RegisterView:
      fname  → capitalized
      mi     → single uppercase letter or empty string
      lname  → capitalized
      email  → lowercase
    """
    try:
        existing = supabase.table("users").select("email").eq("email", email).execute()
        if existing.data:
            return False, "This email is already registered."

        hashed = generate_password_hash(password)
        otp = _generate_otp()

        sent, msg = _send_otp_email(email, otp)
        if not sent:
            return False, msg

        otp_store[email] = {
            "otp": otp,
            "expires": time.time() + 600,
            "fname": fname,
            "mi": mi if mi else None,
            "lname": lname,
            "email": email,
            "password_hash": hashed,
        }

        return True, "OTP sent! Please check your email."

    except Exception as e:
        return False, f"Registration error: {e}"


# ─────────────────────────────────────────────
#  Verify OTP → insert user into Supabase
# ─────────────────────────────────────────────
def verify_otp_controller(email, entered_otp):
    try:
        record = otp_store.get(email)

        if not record:
            return False, "No pending registration. Please sign up again."

        if time.time() > record["expires"]:
            del otp_store[email]
            return False, "OTP has expired. Please sign up again."

        if entered_otp != record["otp"]:
            return False, "Incorrect OTP. Please try again."

        supabase.table("users").insert(
            {
                "fname": record["fname"],
                "mi": record["mi"],
                "lname": record["lname"],
                "email": record["email"],
                "password_hash": record["password_hash"],
            }
        ).execute()

        del otp_store[email]
        return True, "Account verified successfully!"

    except Exception as e:
        return False, f"Verification error: {e}"


# ─────────────────────────────────────────────
#  Login
# ─────────────────────────────────────────────
def login_user_controller(email, password):
    try:
        result = supabase.table("users").select("*").eq("email", email).execute()

        if not result.data:
            return False, "Invalid email or password."

        user = result.data[0]

        if not check_password_hash(user["password_hash"], password):
            return False, "Invalid email or password."

        return True, user

    except Exception as e:
        return False, f"Login error: {e}"
