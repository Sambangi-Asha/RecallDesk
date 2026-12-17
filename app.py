
import streamlit as st

from agent import generate_response, memory_writes_enabled, store_customer_memory

from dataset_utils import (
    get_customers,
    get_customer_tickets,
    get_dataset_statistics
)

# ==========================================
# 1. Page Configuration
# ==========================================

st.set_page_config(
    page_title="RecallDesk",
    page_icon="🧠",
    layout="wide"
)

# ==========================================
# 2. Custom Styling
# ==========================================

st.markdown("""
<style>

    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    .stButton > button {
        width: 100%;
        border-radius: 8px;
        font-weight: 600;
    }

    div[data-testid="stMetric"] {
        border: 1px solid #64748b55;
        padding: 15px;
        border-radius: 12px;
    }

</style>
""", unsafe_allow_html=True)

# ==========================================
# 3. Load Customer Dataset
# ==========================================

try:

    customers = get_customers()
    stats = get_dataset_statistics()

except Exception:

    st.error("Ticket history could not load. Check the dataset and reload the page.")
    st.stop()

# ==========================================
# 4. Application Header
# ==========================================

st.title("🧠 RecallDesk")

st.caption(
    "Memory-Powered Customer Support Agent | "
    "Powered by Hindsight and Gemini"
)

# ==========================================
# 5. Session State
# ==========================================

if "result" not in st.session_state:
    st.session_state.result = None

if "comparison" not in st.session_state:
    st.session_state.comparison = None

# ==========================================
# 6. Sidebar
# ==========================================

with st.sidebar:

    st.header("Customer Workspace")

    customer_id = st.selectbox(
        "Select Customer",
        list(customers.keys()),
        format_func=lambda x: f"{x} - {customers[x]}"
    )

    memory_enabled = st.toggle(
        "Enable Hindsight Memory",
        value=True
    )

    st.divider()

    st.subheader("Customer Profile")

    st.write(f"**Name:** {customers[customer_id]}")
    st.write(f"**Customer ID:** {customer_id}")

    customer_tickets = get_customer_tickets(
        customer_id
    )

    st.write(
        f"**Historical Tickets:** {len(customer_tickets)}"
    )

    st.divider()

    st.subheader("System Information")

    st.write("Memory Engine: Hindsight")
    st.write("AI Engine: Gemini")

    st.caption("Memory Bank")

    st.code(
        f"recalldesk-{customer_id.lower()}"
    )

    st.divider()

    st.info(
        "Each customer has a separate memory bank "
        "to avoid mixing customer histories."
    )

    st.caption(
        "Prototype | Synthetic customer data"
    )

# ==========================================
# 7. Dashboard Metrics
# ==========================================

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Customers",
    stats["total_customers"]
)

col2.metric(
    "Historical Tickets",
    stats["total_tickets"]
)

col3.metric(
    "Active Customer",
    customer_id
)

col4.metric(
    "Memory Mode",
    "ON" if memory_enabled else "OFF"
)

st.divider()

# ==========================================
# 8. Application Tabs
# ==========================================

tab1, tab2, tab3, tab4, tab5 = st.tabs([

    "💬 Customer Support",
    "🧠 Memory Comparison",
    "➕ Add Customer Memory",
    "📋 Ticket History",
    "📊 Dataset Analytics"

])

# ==========================================
# 9. Customer Support
# ==========================================

with tab1:

    st.subheader("Customer Support Assistant")

    st.caption(
        f"Active customer: {customers[customer_id]}"
    )

    query = st.text_area(

        "Enter customer query",

        placeholder=(
            "Describe your issue or ask about "
            "your previous support history..."
        ),

        height=130,

        key=f"support_query_{customer_id}"

    )

    if st.button(

        "Generate Support Response",

        type="primary",

        key="generate_response_button"

    ):

        st.session_state.result = None

        if not query.strip():

            st.warning(
                "Please enter a customer query."
            )

        else:

            try:

                with st.spinner(
                    "Generating support response..."
                ):

                    st.session_state.result = (
                        generate_response(
                            customer_id,
                            query,
                            memory_enabled
                        )
                    )

            except Exception:

                st.error("We couldn't generate a support response. Please try again shortly.")

    result = st.session_state.result

    if (
        result
        and result["customer_id"] == customer_id
        and result["memory_enabled"] == memory_enabled
        and result["query"] == query
    ):

        left, right = st.columns([3, 2])

        with left:

            st.subheader("AI Support Response")

            if result["memory_enabled"]:

                st.success("Memory ON")

            else:

                st.warning("Memory OFF")

            st.markdown(result["response"])

        with right:

            st.subheader("Retrieved Memories")

            st.metric(

                "Memory Records",

                len(result["memories"])

            )

            if result["memories"]:

                for index, memory in enumerate(

                    result["memories"],

                    start=1

                ):

                    st.info(f"{index}. {memory}")

            else:

                st.caption(
                    "No memories retrieved."
                )

# ==========================================
# 10. Memory ON/OFF Comparison
# ==========================================

with tab2:

    st.subheader("Memory ON vs Memory OFF")

    st.write(
        "Compare how persistent memory improves "
        "customer support personalization."
    )

    comparison_query = st.text_area(

        "Enter a query for comparison",

        value=(
            "Do you remember my previous complaint "
            "and preferred notification method?"
        ),

        key=f"comparison_query_{customer_id}"

    )

    if st.button(

        "Compare Responses",

        type="primary",

        key="compare_button"

    ):

        st.session_state.comparison = None

        if not comparison_query.strip():

            st.warning("Please enter a query.")

        else:

            comparison = {
                "customer_id": customer_id,
                "query": comparison_query,
                "on": None,
                "off": None,
            }

            with st.spinner("Comparing responses..."):
                for mode in ("on", "off"):
                    try:
                        comparison[mode] = generate_response(
                            customer_id,
                            comparison_query,
                            memory_enabled=(mode == "on"),
                        )
                    except Exception:
                        # A failed request leaves only this side unavailable.
                        continue

            st.session_state.comparison = comparison

    comparison = st.session_state.comparison

    if (
        comparison
        and comparison["customer_id"] == customer_id
        and comparison.get("query") == comparison_query
    ):
        left, right = st.columns(2)

        with left:
            st.success("🧠 Memory ON")
            on_result = comparison["on"]
            if on_result is None:
                st.error("Memory ON couldn't generate a response. Please try again shortly.")
            else:
                st.metric("Retrieved Records", len(on_result["memories"]))
                st.markdown(on_result["response"])

                with st.expander("View Retrieved Memories"):
                    for memory in on_result["memories"]:
                        st.write(memory)

        with right:
            st.warning("Memory OFF")
            off_result = comparison["off"]
            if off_result is None:
                st.error("Memory OFF couldn't generate a response. Please try again shortly.")
            else:
                st.metric("Retrieved Records", len(off_result["memories"]))
                st.markdown(off_result["response"])

# ==========================================
# 11. Add Customer Memory
# ==========================================

with tab3:

    st.subheader("Store New Customer Information")

    writes_enabled = memory_writes_enabled()
    if writes_enabled:
        st.write(
            "Save confirmed customer preferences, "
            "complaints and resolutions for future "
            "interactions."
        )
        st.info(
            f"Information will be stored for "
            f"{customers[customer_id]} ({customer_id})."
        )
    else:
        st.info(
            "Read-only demo. Saving customer memories is disabled. "
            "You can still explore ticket history and compare responses "
            "with and without existing memories."
        )

    information = st.text_area(

        "Customer information",

        placeholder=(
            "Example: Customer prefers evening "
            "deliveries between 6 PM and 8 PM."
        ),

        height=150,

        key=f"new_memory_{customer_id}",
        disabled=not writes_enabled

    )

    confirmed = st.checkbox(

        "I confirm that this customer information "
        "is accurate.",

        key=f"confirm_memory_{customer_id}",
        disabled=not writes_enabled

    )

    if st.button(

        "Save to Hindsight",

        type="primary",

        key="save_memory_button",
        disabled=not writes_enabled

    ) and writes_enabled:

        if not information.strip():

            st.warning(
                "Enter customer information."
            )

        elif not confirmed:

            st.warning(
                "Please confirm the information."
            )

        else:

            try:

                with st.spinner(
                    "Storing customer memory..."
                ):

                    memory_content = (

                        f"Customer ID: {customer_id}\n"

                        f"Customer Name: "
                        f"{customers[customer_id]}\n"

                        f"Confirmed Information: "
                        f"{information}"

                    )

                    store_customer_memory(

                        customer_id,

                        memory_content

                    )

                st.session_state.result = None
                st.session_state.comparison = None

                st.success(
                    "Customer information stored "
                    "successfully!"
                )

                st.caption(
                    "New memories may take a moment "
                    "to become available for retrieval."
                )

            except Exception:

                st.error(
                    "We couldn't confirm the save. Check this customer's "
                    "memories before trying again to avoid a duplicate."
                )

# ==========================================
# 12. Customer Ticket History
# ==========================================

with tab4:

    st.subheader("Historical Support Tickets")

    st.caption(
        f"Customer: {customers[customer_id]} "
        f"({customer_id})"
    )

    tickets = get_customer_tickets(customer_id)

    if tickets.empty:

        st.info(

            "This is an original demo customer. "
            "Its memories are stored in Hindsight, "
            "but no historical CSV tickets are "
            "available."

        )

    else:

        resolved_count = (

            tickets["resolution_status"]

            .astype(str)

            .str.strip()

            .str.lower()

            .eq("resolved")

            .sum()

        )

        left, middle, right = st.columns(3)

        left.metric(

            "Total Tickets",

            len(tickets)

        )

        middle.metric(

            "Resolved",

            int(resolved_count)

        )

        right.metric(

            "Other Statuses",

            len(tickets) - int(resolved_count)

        )

        st.divider()

        display_columns = [

            "ticket_id",

            "ticket_date",

            "complaint",

            "solution",

            "resolution_status",

            "customer_preferences",

            "customer_feedback"

        ]

        st.dataframe(

            tickets[display_columns],

            use_container_width=True,

            hide_index=True

        )

        st.subheader("Detailed Ticket Records")

        for _, ticket in tickets.iterrows():

            with st.expander(

                f"{ticket['ticket_id']} | "
                f"{ticket['resolution_status']}"

            ):

                st.write(

                    "**Date:**",

                    ticket["ticket_date"]

                )

                st.write(

                    "**Complaint:**",

                    ticket["complaint"]

                )

                st.write(

                    "**Recorded Support Action:**",

                    ticket["solution"]

                )

                st.write(

                    "**Resolution Status:**",

                    ticket["resolution_status"]

                )

                st.write(

                    "**Customer Preferences:**",

                    ticket["customer_preferences"]

                )

                st.write(

                    "**Customer Feedback:**",

                    ticket["customer_feedback"]

                )

# ==========================================
# 13. Dataset Analytics
# ==========================================

with tab5:

    st.subheader("Customer Support Analytics")

    st.caption(

        "Analytics based on the synthetic historical "
        "support ticket dataset, not measured AI "
        "performance."

    )

    distribution = stats["resolution_distribution"]

    resolved = sum(

        count

        for status, count in distribution.items()

        if str(status).strip().lower() == "resolved"

    )

    total_tickets = stats["total_tickets"]

    resolution_rate = (

        resolved / total_tickets * 100

        if total_tickets else 0

    )

    col_a, col_b, col_c = st.columns(3)

    col_a.metric(

        "Dataset Customers",

        stats["dataset_customers"]

    )

    col_b.metric(

        "Historical Tickets",

        total_tickets

    )

    col_c.metric(

        "Historical Resolution Rate",

        f"{resolution_rate:.1f}%"

    )

    st.divider()

    st.subheader("Ticket Resolution Distribution")

    import pandas as pd

    chart_data = pd.DataFrame({

        "Status": list(distribution.keys()),

        "Tickets": list(distribution.values())

    })

    st.bar_chart(

        chart_data,

        x="Status",

        y="Tickets"

    )

    st.dataframe(

        chart_data,

        use_container_width=True,

        hide_index=True

    )

    st.divider()

    st.subheader("System Architecture")

    st.code("""

Customer Query
      |
      v
RecallDesk Streamlit Interface
      |
      v
Customer-Specific Hindsight Memory Bank
      |
      v
Relevant Historical Context
      |
      v
Gemini AI Response Generation
      |
      v
Personalized Customer Support

""", language="text")

# ==========================================
# 14. Footer
# ==========================================

st.divider()

st.caption(

    "RecallDesk | Intelligent Customer Support | "
    "Hindsight × Gemini | Team She InnovAItes"

)
