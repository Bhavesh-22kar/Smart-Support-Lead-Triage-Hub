import streamlit as st
import requests
import pandas as pd

# ---------------- CONFIGURATION ----------------

st.set_page_config(
    page_title="Smart Support & Lead Triage Hub",
    page_icon="🎯",
    layout="wide"
)

API_URL = "https://smart-support-lead-triage-hub-izmo.onrender.com"

# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>
    .main {
        background-color: #f7f9fc;
    }

    .header {
        background: linear-gradient(120deg, #14213d, #2563eb);
        padding: 25px;
        border-radius: 15px;
        color: white;
        margin-bottom: 20px;
    }

    .header h1 {
        color: white;
        margin-bottom: 5px;
    }

    .header p {
        color: #e0e7ff;
    }

    .metric-card {
        background: white;
        padding: 20px;
        border-radius: 12px;
        border: 1px solid #e5e7eb;
        text-align: center;
    }

    .metric-card h2 {
        color: #2563eb;
        margin: 5px;
    }

    .metric-card p {
        color: #64748b;
        margin: 0;
    }

    .stButton button {
        border-radius: 8px;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)


# ---------------- API FUNCTIONS ----------------

def get_inquiries():
    try:
        response = requests.get(
            f"{API_URL}/api/inquiries",
            timeout=30
        )
        response.raise_for_status()
        return response.json()

    except requests.exceptions.RequestException as e:
        st.error(f"Unable to load inquiries: {e}")
        return []


def get_stats():
    try:
        response = requests.get(
            f"{API_URL}/api/dashboard/stats",
            timeout=30
        )
        response.raise_for_status()
        return response.json()

    except requests.exceptions.RequestException:
        return {}


def submit_inquiry(name, email, phone, message):
    data = {
        "customer_name": name,
        "email": email if email else None,
        "phone": phone if phone else None,
        "message": message
    }

    try:
        response = requests.post(
            f"{API_URL}/api/inquiries",
            json=data,
            timeout=180
        )

        response.raise_for_status()
        return response.json()

    except requests.exceptions.RequestException as e:
        st.error(f"Submission failed: {e}")
        return None


def update_status(inquiry_id, status):
    try:
        response = requests.patch(
            f"{API_URL}/api/inquiries/{inquiry_id}/status",
            json={"status": status},
            timeout=30
        )

        response.raise_for_status()
        return True

    except requests.exceptions.RequestException as e:
        st.error(f"Status update failed: {e}")
        return False


# ---------------- HEADER ----------------

st.markdown("""
<div class="header">
    <h1>🎯 Smart Support & Lead Triage Hub</h1>
    <p>AI-powered customer inquiry management and intelligent lead classification.</p>
</div>
""", unsafe_allow_html=True)


# ---------------- DASHBOARD METRICS ----------------

stats = get_stats()

total = stats.get("total", 0)
new = stats.get("new", 0)
reviewed = stats.get("reviewed", 0)
resolved = stats.get("resolved", 0)
high_priority = stats.get("high_priority", 0)

c1, c2, c3, c4, c5 = st.columns(5)

metrics = [
    ("Total Inquiries", total),
    ("New", new),
    ("Reviewed", reviewed),
    ("Resolved", resolved),
    ("High Priority", high_priority)
]

for col, (label, value) in zip(
    [c1, c2, c3, c4, c5], metrics
):
    with col:
        st.markdown(
            f"""
            <div class="metric-card">
                <p>{label}</p>
                <h2>{value}</h2>
            </div>
            """,
            unsafe_allow_html=True
        )

st.write("")


# ---------------- CUSTOMER INQUIRY FORM ----------------

st.subheader("📝 Submit Customer Inquiry")

with st.container(border=True):

    with st.form("inquiry_form", clear_on_submit=True):

        name = st.text_input(
            "Customer Name *",
            placeholder="Enter customer name"
        )

        col1, col2 = st.columns(2)

        with col1:
            email = st.text_input(
                "Email Address",
                placeholder="customer@example.com"
            )

        with col2:
            phone = st.text_input(
                "Phone Number",
                placeholder="Enter phone number"
            )

        message = st.text_area(
            "Customer Message *",
            placeholder="Describe the customer's inquiry...",
            height=130
        )

        submitted = st.form_submit_button(
            "🚀 Analyze & Submit Inquiry",
            use_container_width=True
        )

        if submitted:

            if not name.strip():
                st.error("Please enter customer name.")

            elif not email.strip() and not phone.strip():
                st.error("Please enter either email or phone number.")

            elif not message.strip():
                st.error("Please enter customer message.")

            else:
                with st.spinner(
                    "AI is analyzing the customer inquiry..."
                ):

                    result = submit_inquiry(
                        name.strip(),
                        email.strip(),
                        phone.strip(),
                        message.strip()
                    )

                if result:
                    st.success(
                        "Inquiry submitted and saved successfully!"
                    )

                    st.subheader("🤖 AI Analysis Result")

                    r1, r2, r3 = st.columns(3)

                    r1.metric(
                        "Category",
                        result.get("category", "N/A")
                    )

                    r2.metric(
                        "Urgency",
                        result.get("urgency", "N/A")
                    )

                    r3.metric(
                        "Status",
                        result.get("status", "New")
                    )

                    st.info(
                        "Suggested Reply: " +
                        result.get("suggested_reply", "N/A")
                    )

                    st.rerun()


# ---------------- INQUIRY DASHBOARD ----------------

st.divider()

st.subheader("📊 Customer Inquiries Dashboard")

col1, col2 = st.columns([4, 1])

with col1:
    st.caption(
        "View, search, filter and manage all submitted customer inquiries."
    )

with col2:
    if st.button("🔄 Refresh Dashboard", use_container_width=True):
        st.rerun()


inquiries = get_inquiries()

if inquiries:

    df = pd.DataFrame(inquiries)

    # Search and filters
    f1, f2 = st.columns(2)

    with f1:
        search = st.text_input(
            "🔍 Search Customer",
            placeholder="Search by name, email or message"
        )

    with f2:
        status_filter = st.selectbox(
            "Filter by Status",
            ["All", "New", "Reviewed", "Resolved"]
        )

    filtered_df = df.copy()

    if search:
        search_columns = [
            "customer_name",
            "email",
            "message"
        ]

        available_columns = [
            c for c in search_columns if c in filtered_df.columns
        ]

        mask = filtered_df[available_columns].fillna("").astype(
            str
        ).apply(
            lambda column: column.str.contains(
                search,
                case=False,
                na=False
            )
        ).any(axis=1)

        filtered_df = filtered_df[mask]

    if status_filter != "All":
        filtered_df = filtered_df[
            filtered_df["status"] == status_filter
        ]

    # Prepare dashboard table
    display_columns = [
        "id",
        "customer_name",
        "email",
        "category",
        "urgency",
        "suggested_reply",
        "status"
    ]

    available_display_columns = [
        col for col in display_columns
        if col in filtered_df.columns
    ]

    table_df = filtered_df[available_display_columns].copy()

    table_df.rename(
        columns={
            "id": "Inquiry ID",
            "customer_name": "Customer",
            "email": "Email",
            "category": "Category",
            "urgency": "Urgency",
            "suggested_reply": "Suggested Reply",
            "status": "Status"
        },
        inplace=True
    )

    # Colour urgency and status
    def highlight_urgency(value):
        if value == "High":
            return "background-color: #fee2e2; color: #b91c1c"
        elif value == "Medium":
            return "background-color: #fef3c7; color: #92400e"
        elif value == "Low":
            return "background-color: #dcfce7; color: #166534"
        return ""

    def highlight_status(value):
        if value == "New":
            return "background-color: #dbeafe; color: #1d4ed8"
        elif value == "Reviewed":
            return "background-color: #fef3c7; color: #92400e"
        elif value == "Resolved":
            return "background-color: #dcfce7; color: #166534"
        return ""

    st.dataframe(
        table_df.style
        .map(highlight_urgency, subset=["Urgency"])
        .map(highlight_status, subset=["Status"]),
        use_container_width=True,
        hide_index=True
    )

    # ---------------- INQUIRY DETAILS ----------------

    st.subheader("🔎 Inquiry Details")

    for _, inquiry in filtered_df.iterrows():

        inquiry_id = inquiry.get("id")

        with st.expander(
            f"#{inquiry_id} - {inquiry.get('customer_name', 'Customer')}"
        ):

            st.write(
                "**Customer:**",
                inquiry.get("customer_name", "N/A")
            )

            st.write(
                "**Email:**",
                inquiry.get("email") or "Not provided"
            )

            st.write(
                "**Phone:**",
                inquiry.get("phone") or "Not provided"
            )

            st.write(
                "**Message:**",
                inquiry.get("message", "N/A")
            )

            st.write(
                "**AI Category:**",
                inquiry.get("category", "N/A")
            )

            st.write(
                "**Urgency:**",
                inquiry.get("urgency", "N/A")
            )

            st.write(
                "**AI Summary:**",
                inquiry.get("summary", "N/A")
            )

            st.info(
                "Suggested Reply: " +
                str(inquiry.get("suggested_reply", "N/A"))
            )

            st.write(
                "**Current Status:**",
                inquiry.get("status", "New")
            )

            status_options = ["New", "Reviewed", "Resolved"]

            current_status = inquiry.get("status", "New")

            new_status = st.selectbox(
                "Update Inquiry Status",
                status_options,
                index=(
                    status_options.index(current_status)
                    if current_status in status_options else 0
                ),
                key=f"status_{inquiry_id}"
            )

            if st.button(
                "Update Status",
                key=f"update_{inquiry_id}"
            ):

                if update_status(inquiry_id, new_status):
                    st.success("Status updated successfully!")
                    st.rerun()

else:
    st.info(
        "No customer inquiries available. Submit your first inquiry above."
    )


# ---------------- FOOTER ----------------

st.divider()

st.caption(
    "Smart Support & Lead Triage Hub | AI-Powered Customer Management"
)
