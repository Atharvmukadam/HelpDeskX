
import os

import httpx
from dotenv import load_dotenv
from fastmcp import FastMCP


# ==========================================
# ENVIRONMENT CONFIGURATION
# ==========================================

load_dotenv()

BASE_URL = os.getenv(
    "API_BASE_URL",
    "http://127.0.0.1:8000"
)

USERNAME = os.getenv("APP_USERNAME", "admin")
PASSWORD = os.getenv("APP_PASSWORD", "Admin@123")


# ==========================================
# INITIALIZE MCP SERVER
# ==========================================

mcp = FastMCP("HelpDeskX MCP Server")


# ==========================================
# HELPER 1: AUTHENTICATION
# ==========================================

async def get_access_token(
    client: httpx.AsyncClient
) -> str:

    try:
        response = await client.post(
            "/api/auth/login",
            json={
                "username": USERNAME,
                "password": PASSWORD
            }
        )

        response.raise_for_status()

        return response.json()["access_token"]

    except httpx.HTTPStatusError as exc:

        status_code = exc.response.status_code

        if status_code == 401:
            raise ValueError(
                "Login failed. Check your username and password."
            )

        elif status_code >= 500:
            raise ValueError(
                "Authentication service is temporarily unavailable."
            )

        else:
            raise ValueError(
                f"Login request failed with status {status_code}."
            )

    except httpx.TimeoutException:
        raise ValueError(
            "Login request timed out."
        )

    except httpx.RequestError:
        raise ValueError(
            "Unable to connect to the authentication service."
        )

    except (KeyError, ValueError) as exc:
        raise ValueError(
            "Invalid authentication response from the API."
        ) from exc


# ==========================================
# HELPER 2: API REQUEST
# ==========================================

async def make_api_request(
    client: httpx.AsyncClient,
    method: str,
    endpoint: str,
    token: str | None = None,
    json_data: dict | None = None
) -> dict:

    headers = {}

    if token:
        headers["Authorization"] = f"Bearer {token}"

    try:
        response = await client.request(
            method=method,
            url=endpoint,
            headers=headers,
            json=json_data
        )

        response.raise_for_status()

        return response.json()

    except httpx.HTTPStatusError as exc:

        status_code = exc.response.status_code

        if status_code == 401:
            raise ValueError(
                "Authentication failed. Please log in again."
            )

        elif status_code == 404:
            raise ValueError(
                "Requested resource was not found."
            )

        elif status_code == 422:
            raise ValueError(
                "Invalid input. Please check the supplied data."
            )

        elif status_code == 400:
            raise ValueError("Bad request.")

        elif status_code >= 500:
            raise ValueError(
                "Backend server error. Please try again later."
            )

        else:
            raise ValueError(
                f"API request failed with status {status_code}."
            )

    except httpx.TimeoutException:
        raise ValueError("API request timed out.")

    except httpx.RequestError:
        raise ValueError(
            "Unable to connect to the HelpDeskX API."
        )



# ==========================================
# PUBLIC TOOL 1: GET FAQs
# ==========================================

@mcp.tool
async def get_support_faqs() -> dict:
    """Retrieve public IT support FAQs."""

    async with httpx.AsyncClient(
        base_url=BASE_URL
    ) as client:

        return await make_api_request(
            client,
            "GET",
            "/api/public/faqs"
        )


# ==========================================
# PUBLIC TOOL 2: GET CATEGORIES
# ==========================================

@mcp.tool
async def get_support_categories() -> dict:
    """Retrieve available IT support categories."""

    async with httpx.AsyncClient(
        base_url=BASE_URL
    ) as client:

        return await make_api_request(
            client,
            "GET",
            "/api/public/categories"
        )


# ==========================================
# AUTHENTICATED TOOL 1: GET MY TICKETS
# ==========================================

@mcp.tool
async def get_my_tickets() -> dict:
    """Retrieve tickets belonging to the configured employee."""

    async with httpx.AsyncClient(
        base_url=BASE_URL
    ) as client:

        token = await get_access_token(client)

        return await make_api_request(
            client,
            "GET",
            "/api/auth/tickets",
            token=token
        )


# ==========================================
# AUTHENTICATED TOOL 2: GET SPECIFIC TICKET
# ==========================================

@mcp.tool
async def get_support_ticket(
    ticket_id: int
) -> dict:
    """Retrieve a specific support ticket using its ticket ID."""

    async with httpx.AsyncClient(
        base_url=BASE_URL
    ) as client:

        token = await get_access_token(client)

        return await make_api_request(
            client,
            "GET",
            f"/api/auth/tickets/{ticket_id}",
            token=token
        )


# ==========================================
# AUTHENTICATED TOOL 3: CREATE TICKET
# ==========================================

@mcp.tool
async def create_support_ticket(
    title: str,
    description: str,
    category: str,
    priority: str = "Medium"
) -> dict:
    """Create a new IT support ticket."""

    async with httpx.AsyncClient(
        base_url=BASE_URL
    ) as client:

        token = await get_access_token(client)

        return await make_api_request(
            client,
            "POST",
            "/api/auth/tickets",
            token=token,
            json_data={
                "title": title,
                "description": description,
                "category": category,
                "priority": priority
            }
        )


# ==========================================
# START MCP SERVER
# ==========================================

if __name__ == "__main__":

    mcp.run(
        transport="http",
        host="127.0.0.1",
        port=8001
    )
