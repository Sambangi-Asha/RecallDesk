"""Live check when run directly with memory writes enabled."""


def main():
    import os
    from dotenv import load_dotenv
    from hindsight_client import Hindsight
    from agent import memory_writes_enabled, retain_memory

    load_dotenv()

    if not memory_writes_enabled():
        print("Read-only mode. Skipping the Hindsight write test.")
        return

    api_key = os.getenv("HINDSIGHT_API_KEY")
    api_url = os.getenv("HINDSIGHT_API_URL")
    bank_id = os.getenv("HINDSIGHT_BANK_ID")

    if not api_key or not api_url or not bank_id:
        raise ValueError("Missing Hindsight configuration in .env")

    client = Hindsight(
        base_url=api_url,
        api_key=api_key
    )

    try:
        print("Hindsight client initialized!")

        # Step 1: Store customer memory
        print("\nStoring customer memory...")

        retain_memory(
            client,
            bank_id=bank_id,
            content=(
                "Demo customer C001, Priya Sharma, "
                "previously reported a delayed delivery. "
                "The issue was resolved by arranging express delivery. "
                "Priya prefers email notifications."
            )
        )

        print("Memory stored successfully!")

        # Step 2: Retrieve customer memory
        print("\nRecalling customer memory...")

        results = client.recall(
            bank_id=bank_id,
            query="What was customer C001 Priya's previous complaint and how was it resolved?"
        )

        print("\nRetrieved Memory:")
        print(results)

        print("\nMemory test completed!")
    finally:
        client.close()


if __name__ == "__main__":
    main()
