
import httpx


BASE_URL = "http://127.0.0.1:8000"


class HelpDeskClient:

    def __init__(self):
        self.client = httpx.Client(
            base_url=BASE_URL,
            timeout=10.0
        )
        self.token = None

    # PUBLIC API: FAQs
    def get_faqs(self):

        response = self.client.get("/api/public/faqs")
        response.raise_for_status()

        return response.json()

    # PUBLIC API: Categories
    def get_categories(self):

        response = self.client.get("/api/public/categories")
        response.raise_for_status()

        return response.json()

    # AUTHENTICATION
    def login(self, username, password):

        response = self.client.post(
            "/api/auth/login",
            json={
                "username": username,
                "password": password
            }
        )

        response.raise_for_status()

        self.token = response.json()["access_token"]

        return "Login successful"

    # AUTHENTICATED REQUEST
    def get_my_tickets(self):

        if not self.token:
            raise RuntimeError("Please login first")

        response = self.client.get(
            "/api/auth/tickets",
            headers={
                "Authorization": f"Bearer {self.token}"
            }
        )

        response.raise_for_status()

        return response.json()

    # CREATE TICKET
    def create_ticket(
        self,
        title,
        description,
        category,
        priority
    ):

        if not self.token:
            raise RuntimeError("Please login first")

        response = self.client.post(
            "/api/auth/tickets",
            headers={
                "Authorization": f"Bearer {self.token}"
            },
            json={
                "title": title,
                "description": description,
                "category": category,
                "priority": priority
            }
        )

        response.raise_for_status()

        return response.json()

    def close(self):
        self.client.close()


if __name__ == "__main__":

    api = HelpDeskClient()

    try:

        print("\n--- PUBLIC FAQ API ---")
        print(api.get_faqs())

        print("\n--- PUBLIC CATEGORIES API ---")
        print(api.get_categories())

        print("\n--- LOGIN ---")
        print(api.login("admin", "Admin@123"))

        print("\n--- MY TICKETS ---")
        print(api.get_my_tickets())

        print("\n--- CREATE NEW TICKET ---")

        result = api.create_ticket(
            title="Keyboard not working",
            description="My office keyboard is not responding.",
            category="Hardware",
            priority="Medium"
        )

        print(result)

    finally:
        api.close()
