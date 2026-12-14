import sys

import streamlit as st

from tools import delete_expense, get_latest_transactions


def get_ask():
    main_module = sys.modules.get("__main__")
    ask = getattr(main_module, "ask", None)
    if ask is not None:
        return ask

    from expense_tracker import ask

    return ask


def submit_expense_question() -> None:
    question = st.session_state.expense_question.strip()
    st.session_state.pending_expense_question = question or None
    st.session_state.expense_question = ""


def refresh_page() -> None:
    st.session_state.pop("latest_transactions", None)
    st.rerun()


def handle_delete_confirmation(question: str, schema_name: str) -> str | None:
    pending_delete = st.session_state.get("pending_delete")
    if pending_delete is None:
        return None

    if question.casefold() != "confirm":
        return "Type confirm and press Submit to permanently delete this expense."

    answer = delete_expense(
        schema_name,
        pending_delete["table_name"],
        pending_delete["id"],
    )
    st.session_state.pop("pending_delete")
    st.session_state.latest_transactions = get_latest_transactions(schema_name)
    return answer


def run_expense_chat(schema_name: str = "expense") -> None:
    ask = get_ask()

    st.set_page_config(
        page_title="Expense tracker",
        page_icon=":material/receipt_long:",
        layout="centered",
    )
    st.title("Expense tracker")
    st.caption("Ask a question about your expenses and get an AI-powered answer.")
    st.button(
        "Refresh",
        icon=":material/refresh:",
        help="Reload the page and fetch the latest transactions",
        on_click=refresh_page,
    )

    st.subheader("Latest transactions")
    if "latest_transactions" not in st.session_state:
        st.session_state.latest_transactions = get_latest_transactions(schema_name)

    latest_transactions = st.session_state.latest_transactions
    if latest_transactions.empty:
        st.info("No transactions found.")
    else:
        st.dataframe(
            latest_transactions,
            alt="Latest expense transactions",
            hide_index=True,
        )

    if "messages" not in st.session_state:
        st.session_state.messages = []

    chat_container = st.container(
        height=400,
        border=True,
        autoscroll=True,
    )
    for message in st.session_state.messages:
        chat_container.chat_message(message["role"]).write(message["content"])

    with st.bottom:
        with st.container(border=True):
            st.markdown("### Ask a question")
            with st.form("expense_question_form", border=False):
                st.text_input(
                    "Expense question",
                    key="expense_question",
                    placeholder="e.g. Show my top 5 debits from last month",
                    label_visibility="collapsed",
                )
                submitted = st.form_submit_button(
                    "Submit",
                    key="expense_submit",
                    type="primary",
                    icon=":material/send:",
                    width="stretch",
                    on_click=submit_expense_question,
                )

    if submitted:
        question = st.session_state.pop("pending_expense_question", None)
        if not question:
            st.warning("Enter a question about your expenses.")
            return

        st.session_state.messages.append({"role": "user", "content": question})
        chat_container.chat_message("user").write(question)

        pending_delete = "pending_delete" in st.session_state
        delete_confirmed = pending_delete and question.casefold() == "confirm"
        answer = handle_delete_confirmation(question, schema_name)
        if answer is None:
            answer = ask(st.session_state.messages)

        st.session_state.messages.append({"role": "assistant", "content": answer})
        chat_container.chat_message("assistant").write(answer)

        if delete_confirmed:
            st.rerun()


if __name__ == "__main__":
    run_expense_chat()
