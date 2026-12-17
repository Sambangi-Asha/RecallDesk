"""Live check when run directly with memory writes enabled."""


def main():
    from agent import generate_response, memory_writes_enabled, store_customer_memory

    if not memory_writes_enabled():
        print("Read-only mode. Skipping the agent write test.")
        return

    print("=" * 60)
    print("RECALLDESK - AI AGENT TEST")
    print("=" * 60)

    # Store customer history

    print("\n[TEST 1] Storing customer memories...")

    store_customer_memory(
        "C001",
        """
        Customer C001 is Priya Sharma.
        She previously experienced a delayed delivery.
        The issue was resolved through express delivery.
        She prefers email notifications instead of phone calls.
        """
    )

    store_customer_memory(
        "C002",
        """
        Customer C002 is Rahul Kumar.
        He previously received a damaged product.
        The product was replaced.
        He prefers SMS notifications.
        """
    )

    print("Customer memories stored successfully!")

    query = (
        "I am having another delivery problem. "
        "Do you remember my previous issue "
        "and preferred notification method?"
    )

    # Test with memory enabled

    print("\n[TEST 2] MEMORY ON")

    result_on = generate_response(
        "C001", query, memory_enabled=True
    )

    print("\nRetrieved Memories:")

    for memory in result_on["memories"]:
        print("-", memory)

    print("\nAI Response:")
    print(result_on["response"])

    # Test with memory disabled

    print("\n[TEST 3] MEMORY OFF")

    result_off = generate_response(
        "C001", query, memory_enabled=False
    )

    print("\nAI Response:")
    print(result_off["response"])

    # Test customer isolation

    print("\n[TEST 4] CUSTOMER MEMORY ISOLATION")

    result_c002 = generate_response(
        "C002", query, memory_enabled=True
    )

    print("\nRetrieved Memories:")

    for memory in result_c002["memories"]:
        print("-", memory)

    print("\nAI Response:")
    print(result_c002["response"])

    print("\n" + "=" * 60)
    print("ALL TEST CALLS COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    main()
