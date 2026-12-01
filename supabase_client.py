
import os
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise ValueError("Supabase credentials not found in .env!")

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)


def manager_login(email, password):
    try:
        response = supabase.auth.sign_in_with_password({
            "email": email,
            "password": password
        })

        supabase.postgrest.auth(
            response.session.access_token
        )

        return True

    except Exception as error:
        print("Login failed:", error)
        return False


def manager_logout():
    supabase.auth.sign_out()


print("Supabase connection initialized!")
