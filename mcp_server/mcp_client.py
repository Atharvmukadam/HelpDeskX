
import asyncio

from fastmcp import Client


MCP_SERVER_URL = "http://127.0.0.1:8001/mcp"


async def main():

    async with Client(MCP_SERVER_URL) as client:

        # ==========================================
        # 1. DISCOVER MCP TOOLS
        # ==========================================

        print("\n========== AVAILABLE MCP TOOLS ==========")

        tools = await client.list_tools()

        for tool in tools:
            print(f"- {tool.name}: {tool.description}")

        print(f"\nTotal MCP tools: {len(tools)}")


        # ==========================================
        # 2. GET SUPPORT FAQs
        # ==========================================

        print("\n========== SUPPORT FAQs ==========")

        faqs = await client.call_tool(
            "get_support_faqs"
        )

        print(faqs)


        # ==========================================
        # 3. GET SUPPORT CATEGORIES
        # ==========================================

        print("\n========== SUPPORT CATEGORIES ==========")

        categories = await client.call_tool(
            "get_support_categories"
        )

        print(categories)


        # ==========================================
        # 4. GET MY SUPPORT TICKETS
        # ==========================================

        print("\n========== MY SUPPORT TICKETS ==========")

        tickets = await client.call_tool(
            "get_my_tickets"
        )

        print(tickets)


        # ==========================================
        # 5. CREATE SUPPORT TICKET
        # ==========================================

        print("\n========== CREATE SUPPORT TICKET ==========")

        result = await client.call_tool(
            "create_support_ticket",
            {
                "title": "MCP test ticket",
                "description": "Testing ticket creation through MCP.",
                "category": "Software",
                "priority": "Medium"
            }
        )

        print(result)

        if result.is_error:
            print("Ticket creation failed. Stopping tests.")
            return

        ticket_data = result.data

        if not ticket_data or "ticket" not in ticket_data:
            print("Invalid ticket creation response.")
            return

        ticket_id = ticket_data["ticket"]["ticket_id"]

        print(f"\nCreated ticket ID: {ticket_id}")


        # ==========================================
        # 6. GET SPECIFIC SUPPORT TICKET
        # ==========================================

        print("\n========== GET SPECIFIC SUPPORT TICKET ==========")

        ticket = await client.call_tool(
            "get_support_ticket",
            {
                "ticket_id": ticket_id
            }
        )

        print(ticket)


        # ==========================================
        # 7. VERIFY UPDATED TICKET LIST
        # ==========================================

        print("\n========== UPDATED SUPPORT TICKETS ==========")

        updated_tickets = await client.call_tool(
            "get_my_tickets"
        )

        print(updated_tickets)


        # ==========================================
        # 8. TEST 404 - TICKET NOT FOUND
        # ==========================================

        print("\n========== TEST 404 ERROR HANDLING ==========")

        try:

            await client.call_tool(
                "get_support_ticket",
                {
                    "ticket_id": 999999
                }
            )

            print("Unexpected result: Ticket was found.")

        except Exception as exc:

            print("Expected 404 error captured:")
            print(exc)


        # ==========================================
        # 9. TEST 422 - VALIDATION ERROR
        # ==========================================

        print("\n========== TEST 422 VALIDATION ERROR ==========")

        try:

            await client.call_tool(
                "create_support_ticket",
                {
                    "title": "AB",
                    "description": "Test",
                    "category": "Software",
                    "priority": "Medium"
                }
            )

            print("Unexpected: Invalid ticket was accepted.")

        except Exception as exc:

            print("Expected validation error captured:")
            print(exc)


        # ==========================================
        # 10. FINAL RESULT
        # ==========================================

        print("\n========== ALL TESTS COMPLETED ==========")


if __name__ == "__main__":

    asyncio.run(main())
