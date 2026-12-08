
import os
import hmac

import requests
import streamlit as st
import pandas as pd
import networkx as nx
import plotly.graph_objects as go

from dotenv import load_dotenv


# ==========================================================
# CONFIGURATION
# ==========================================================

load_dotenv()

API_URL = os.getenv(
    "API_URL",
    "http://127.0.0.1:8000/api"
).rstrip("/")

API_TOKEN = os.getenv("REPOINTEL_API_TOKEN", "")

API_HEADERS = {
    "X-API-Key": API_TOKEN
}


# ==========================================================
# PASSWORD AUTHENTICATION
# ==========================================================

def require_password():

    password = os.getenv("REPOINTEL_DEMO_PASSWORD")

    if not password:
        st.error("Demo password is not configured.")
        st.info(
            "Set the REPOINTEL_DEMO_PASSWORD "
            "environment variable before starting Streamlit."
        )
        st.stop()

    if st.session_state.get("authenticated", False):
        return

    left, center, right = st.columns([1, 2, 1])

    with center:

        st.title("🔍 RepoIntel")

        st.subheader(
            "AI-Powered Codebase Intelligence"
        )

        st.caption(
            "Secure access to repository analysis, "
            "dependency intelligence and AI insights."
        )

        st.divider()

        with st.form("login_form"):

            entered_password = st.text_input(
                "Access password",
                type="password"
            )

            submitted = st.form_submit_button(
                "Login",
                type="primary",
                use_container_width=True
            )

        if submitted:

            if hmac.compare_digest(
                entered_password.encode("utf-8"),
                password.encode("utf-8")
            ):

                st.session_state.authenticated = True
                st.rerun()

            else:
                st.error("Incorrect password.")

        st.caption(
            "Protected RepoIntel demonstration"
        )

    st.stop()


def logout():

    st.session_state.clear()
    st.rerun()


# ==========================================================
# API COMMUNICATION
# ==========================================================

def api_get(endpoint, params=None):

    try:

        response = requests.get(
            f"{API_URL}/{endpoint}",
            params=params,
            headers=API_HEADERS,
            timeout=90
        )

        response.raise_for_status()

        return response.json()

    except requests.RequestException as error:

        st.error(f"API request failed: {error}")

        return None


def api_post(endpoint, payload):

    try:

        response = requests.post(
            f"{API_URL}/{endpoint}",
            json=payload,
            headers=API_HEADERS,
            timeout=180
        )

        response.raise_for_status()

        return response.json()

    except requests.RequestException as error:

        st.error(f"API request failed: {error}")

        return None


# ==========================================================
# DEPENDENCY GRAPH VISUALIZATION
# ==========================================================

def draw_graph(graph_data, impact=None):

    graph = nx.DiGraph()

    for node in graph_data.get("nodes", []):

        graph.add_node(
            node["id"],
            file=node.get("file", "")
        )

    for edge in graph_data.get("edges", []):

        graph.add_edge(
            edge["source"],
            edge["target"]
        )

    if graph.number_of_nodes() == 0:

        st.info("No Python modules available.")

        return

    positions = nx.spring_layout(
        graph,
        seed=42,
        k=1.5
    )

    changed_module = None
    direct_impact = set()
    indirect_impact = set()

    if impact:

        changed_module = impact.get("changed_module")

        direct_impact = set(
            impact.get("direct_impact", [])
        )

        indirect_impact = set(
            impact.get("indirect_impact", [])
        )

    node_x = []
    node_y = []
    node_labels = []
    node_colors = []
    hover_text = []

    for node in graph.nodes():

        x, y = positions[node]

        node_x.append(x)
        node_y.append(y)
        node_labels.append(node)

        if impact:

            if node == changed_module:
                color = "#EF4444"

            elif node in direct_impact:
                color = "#F97316"

            elif node in indirect_impact:
                color = "#EAB308"

            else:
                color = "#64748B"

        else:
            color = "#38BDF8"

        node_colors.append(color)

        imports = list(graph.successors(node))

        dependents = list(graph.predecessors(node))

        hover_text.append(
            f"<b>{node}</b><br>"
            f"File: {graph.nodes[node].get('file', '')}<br>"
            f"Imports: {', '.join(imports) or 'None'}<br>"
            f"Imported by: "
            f"{', '.join(dependents) or 'None'}"
        )

    annotations = []

    for source, target in graph.edges():

        source_x, source_y = positions[source]
        target_x, target_y = positions[target]

        annotations.append(
            dict(
                ax=source_x,
                ay=source_y,
                x=target_x,
                y=target_y,
                xref="x",
                yref="y",
                axref="x",
                ayref="y",
                showarrow=True,
                arrowhead=3,
                arrowsize=1.3,
                arrowwidth=1.5,
                arrowcolor="#64748B",
                standoff=15,
                startstandoff=15
            )
        )

    node_trace = go.Scatter(
        x=node_x,
        y=node_y,
        mode="markers+text",
        text=node_labels,
        textposition="top center",
        hovertext=hover_text,
        hoverinfo="text",
        textfont=dict(
            color="#E2E8F0",
            size=13
        ),
        marker=dict(
            size=25,
            color=node_colors,
            line=dict(
                width=2,
                color="#E2E8F0"
            )
        )
    )

    figure = go.Figure(
        data=[node_trace]
    )

    figure.update_layout(
        annotations=annotations,
        showlegend=False,
        hovermode="closest",
        height=550,
        paper_bgcolor="#0B1120",
        plot_bgcolor="#0B1120",
        font=dict(color="#E2E8F0"),
        margin=dict(
            l=30,
            r=30,
            t=40,
            b=30
        ),
        xaxis=dict(
            showgrid=False,
            zeroline=False,
            showticklabels=False
        ),
        yaxis=dict(
            showgrid=False,
            zeroline=False,
            showticklabels=False
        )
    )

    st.plotly_chart(
        figure,
        use_container_width=True
    )


# ==========================================================
# AI RESULT DISPLAY
# ==========================================================

def display_ai_result(result):

    st.markdown(
        result.get(
            "answer",
            "No answer available."
        )
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Tool calls",
        result.get("tool_calls", 0)
    )

    col2.metric(
        "Execution time",
        f"{result.get('execution_time', 0):.2f}s"
    )

    col3.metric(
        "Synthesis fallback",
        "Yes" if result.get("synthesis_used") else "No"
    )

    with st.expander("Agent execution trace"):

        tools = result.get("tools_used", [])

        if not tools:

            st.info("No tool calls recorded.")

        for index, tool in enumerate(tools, start=1):

            st.markdown(
                f"**Step {index}: "
                f"{tool.get('tool', 'Unknown')}**"
            )

            st.json(tool)

    evidence = result.get("evidence", [])

    if evidence:

        with st.expander("Collected source evidence"):

            for item in evidence:

                st.markdown(
                    f"**{item.get('tool', 'Tool')}**"
                )

                st.json(item)


# ==========================================================
# PAGE 1: OVERVIEW
# ==========================================================

def overview_page():

    st.title("Repository Overview")

    st.caption(
        "Explore repository structure, "
        "source modules and dependencies."
    )

    modules = api_get("modules")
    graph_data = api_get("graph")
    statistics = api_get("statistics")

    if modules is None or graph_data is None:

        return

    statistics = statistics or {}

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Python modules",
        modules.get("total_modules", 0)
    )

    col2.metric(
        "Dependencies",
        len(graph_data.get("edges", []))
    )

    col3.metric(
        "AI analyses",
        statistics.get("total_analyses", 0)
    )

    col4.metric(
        "Tool executions",
        statistics.get("total_tool_calls", 0)
    )

    st.divider()

    st.subheader("Repository modules")

    nodes = graph_data.get("nodes", [])

    if nodes:

        dataframe = pd.DataFrame(nodes)

        st.dataframe(
            dataframe,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("No Python modules found.")

    module_names = modules.get("modules", [])

    if module_names:

        st.subheader("Module inspection")

        selected_module = st.selectbox(
            "Select a Python module",
            module_names
        )

        metadata = api_get(
            f"module/{selected_module}"
        )

        if metadata:

            st.code(
                metadata.get("file", ""),
                language="text"
            )

            tab1, tab2, tab3 = st.tabs([
                "Functions",
                "Classes",
                "Imports"
            ])

            with tab1:

                functions = metadata.get(
                    "functions", []
                )

                if functions:

                    st.dataframe(
                        pd.DataFrame(functions),
                        use_container_width=True,
                        hide_index=True
                    )

                else:

                    st.info("No functions found.")

            with tab2:

                classes = metadata.get(
                    "classes", []
                )

                if classes:

                    st.dataframe(
                        pd.DataFrame(classes),
                        use_container_width=True,
                        hide_index=True
                    )

                else:

                    st.info("No classes found.")

            with tab3:

                imports = metadata.get(
                    "imports", []
                )

                if imports:

                    st.dataframe(
                        pd.DataFrame(imports),
                        use_container_width=True,
                        hide_index=True
                    )

                else:

                    st.info("No imports found.")

            if metadata.get("errors"):

                st.warning("Parsing errors detected.")

                st.json(metadata["errors"])

    st.divider()

    st.subheader("Repository dependency graph")

    draw_graph(graph_data)


# ==========================================================
# PAGE 2: AI ASSISTANT
# ==========================================================

def assistant_page():

    st.title("AI Repository Assistant")

    st.caption(
        "Ask questions about repository architecture, "
        "source code and potential change impact."
    )

    if "messages" not in st.session_state:

        st.session_state.messages = []

    if st.button("Clear conversation"):

        st.session_state.messages = []
        st.rerun()

    with st.expander("Example questions"):

        st.markdown("""
- What happens if I modify database.py?
- Explain the repository architecture.
- Which modules depend on inventory.py?
- Explain the complete order processing workflow.
- What tests should I run after modifying payment.py?
- Does this repository implement password encryption?
        """)

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):

            if message["role"] == "assistant":

                display_ai_result(message["result"])

            else:

                st.markdown(message["content"])

    question = st.chat_input(
        "Ask anything about the repository..."
    )

    if question and question.strip():

        st.session_state.messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):

            st.markdown(question)

        with st.chat_message("assistant"):

            with st.spinner(
                "Analyzing repository using AI tools..."
            ):

                result = api_post(
                    "ask",
                    {"question": question}
                )

            if result:

                display_ai_result(result)

                st.session_state.messages.append({
                    "role": "assistant",
                    "result": result
                })

            else:

                st.error(
                    "Unable to generate an answer. "
                    "Please try again."
                )


# ==========================================================
# PAGE 3: DEPENDENCY GRAPH
# ==========================================================

def dependency_page():

    st.title("Dependency Graph")

    st.caption(
        "Visualize relationships between Python modules."
    )

    graph_data = api_get("graph")

    if graph_data is None:

        return

    col1, col2 = st.columns(2)

    col1.metric(
        "Modules",
        len(graph_data.get("nodes", []))
    )

    col2.metric(
        "Dependency edges",
        len(graph_data.get("edges", []))
    )

    st.info(
        "An arrow from module A to module B means "
        "that A imports B."
    )

    draw_graph(graph_data)

    st.subheader("Dependency relationships")

    edges = graph_data.get("edges", [])

    if edges:

        dataframe = pd.DataFrame(edges)

        dataframe = dataframe.rename(
            columns={
                "source": "Importing module",
                "target": "Dependency"
            }
        )

        st.dataframe(
            dataframe,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("No dependencies detected.")


# ==========================================================
# PAGE 4: CHANGE IMPACT ANALYSIS
# ==========================================================

def impact_page():

    st.title("Change Impact Analysis")

    st.caption(
        "Identify modules potentially affected "
        "by a source code modification."
    )

    modules = api_get("modules")

    if modules is None:

        return

    module_names = modules.get("modules", [])

    if not module_names:

        st.info("No Python modules available.")

        return

    selected_module = st.selectbox(
        "Select the module you plan to modify",
        module_names
    )

    if st.button(
        "Analyze Impact",
        type="primary"
    ):

        with st.spinner(
            "Calculating dependency impact..."
        ):

            result = api_post(
                "impact",
                {"module": selected_module}
            )

        if result:

            st.session_state.impact_result = result

        else:

            st.session_state.pop(
                "impact_result", None
            )

    result = st.session_state.get(
        "impact_result"
    )

    if not result:

        return

    if result.get("changed_module") != selected_module:

        return

    st.divider()

    st.subheader(
        f"Impact of changing {selected_module}"
    )

    direct = result.get("direct_impact", [])

    indirect = result.get("indirect_impact", [])

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Direct impact",
        len(direct)
    )

    col2.metric(
        "Indirect impact",
        len(indirect)
    )

    col3.metric(
        "Total affected",
        result.get("total_affected", 0)
    )

    st.markdown("""
🔴 Changed module  
🟠 Directly affected  
🟡 Indirectly affected  
⚪ Unaffected by the detected dependency paths
    """)

    graph_data = api_get("graph")

    if graph_data:

        draw_graph(
            graph_data,
            impact=result
        )

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("Directly affected modules")

        if direct:

            for module in direct:

                st.code(module)

        else:

            st.info("No direct impact detected.")

    with col2:

        st.subheader("Indirectly affected modules")

        if indirect:

            for module in indirect:

                st.code(module)

        else:

            st.info("No indirect impact detected.")

    st.subheader("Dependency evidence")

    evidence = result.get("evidence", [])

    for item in evidence:

        with st.expander(
            item.get("module", "Affected module")
        ):

            path = item.get(
                "dependency_path", []
            )

            if path:

                st.code(
                    " → ".join(path),
                    language="text"
                )

            st.json(item)

    st.warning(
        "Impact analysis is based on static Python "
        "import relationships. Potential impact "
        "does not guarantee runtime failure."
    )


# ==========================================================
# PAGE 5: CODE SEARCH
# ==========================================================

def search_page():

    st.title("Intelligent Code Search")

    st.caption(
        "Retrieve relevant source code using "
        "TF-IDF similarity."
    )

    query = st.text_input(
        "Search repository source code",
        placeholder="Example: user authentication"
    )

    top_k = st.slider(
        "Maximum results",
        min_value=1,
        max_value=10,
        value=5
    )

    if st.button(
        "Search Code",
        type="primary"
    ):

        if not query.strip():

            st.warning("Enter a search query.")

            return

        with st.spinner(
            "Searching repository..."
        ):

            result = api_post(
                "search",
                {
                    "query": query,
                    "top_k": top_k
                }
            )

        st.session_state.search_result = result

    result = st.session_state.get(
        "search_result"
    )

    if not result:

        return

    if result.get("query") != query:

        return

    results = result.get("results", [])

    st.subheader(
        f"Found {len(results)} matching results"
    )

    if not results:

        st.info("No matching source code found.")

    for index, item in enumerate(
        results,
        start=1
    ):

        with st.container(border=True):

            st.markdown(
                f"### {index}. "
                f"{item.get('name', 'Source code')}"
            )

            st.caption(
                f"File: {item.get('file', '')} | "
                f"Lines: {item.get('start_line', 0)}"
                f"–{item.get('end_line', 0)} | "
                f"Type: {item.get('type', '')}"
            )

            st.metric(
                "Similarity score",
                f"{item.get('score', 0):.4f}"
            )

            st.code(
                item.get("content", ""),
                language="python",
                line_numbers=True
            )


# ==========================================================
# PAGE 6: ANALYSIS HISTORY
# ==========================================================

def history_page():

    st.title("Analysis History")

    st.caption(
        "Review previous AI analyses "
        "and execution performance."
    )

    statistics = api_get("statistics")

    if statistics is None:

        return

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total analyses",
        statistics.get("total_analyses", 0)
    )

    col2.metric(
        "Tool calls",
        statistics.get("total_tool_calls", 0)
    )

    col3.metric(
        "Avg response",
        f"{statistics.get('average_response_time', 0):.2f}s"
    )

    col4.metric(
        "Fallbacks",
        statistics.get("synthesis_count", 0)
    )

    st.caption(
        "History includes analyses across all repositories."
    )

    limit = st.slider(
        "Number of records",
        min_value=5,
        max_value=100,
        value=20,
        step=5
    )

    history_data = api_get(
        "history",
        params={"limit": limit}
    )

    if history_data is None:

        return

    history = history_data.get("history", [])

    if not history:

        st.info("No analysis history available.")

        return

    dataframe = pd.DataFrame(history)

    st.subheader("Response time trend")

    chart_data = dataframe[
        ["id", "execution_time"]
    ].sort_values("id")

    chart_data = chart_data.set_index("id")

    st.line_chart(
        chart_data,
        use_container_width=True
    )

    st.subheader("Previous analyses")

    for item in history:

        title = (
            f"#{item.get('id', '')} — "
            f"{item.get('question', '')}"
        )

        with st.expander(title):

            st.caption(
                f"Created at: "
                f"{item.get('created_at', '')} UTC"
            )

            if item.get("repository"):

                st.caption(
                    f"Repository: {item['repository']}"
                )

            display_ai_result(item)

    csv_data = dataframe.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="Download analysis history",
        data=csv_data,
        file_name="repointel_history.csv",
        mime="text/csv",
        use_container_width=True
    )


# ==========================================================
# CLEAR REPOSITORY-SPECIFIC SESSION DATA
# ==========================================================

def clear_repository_state():

    st.session_state.pop("messages", None)

    st.session_state.pop("impact_result", None)

    st.session_state.pop("search_result", None)


# ==========================================================
# MAIN APPLICATION
# ==========================================================

def main():

    st.set_page_config(
        page_title="RepoIntel",
        page_icon="🔍",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    # Authentication must run before API requests
    # or displaying repository information.

    require_password()

    with st.sidebar:

        st.title("🔍 RepoIntel")

        st.caption(
            "AI-Powered Codebase Intelligence"
        )

        health = api_get("health")

        if health:

            st.success("Backend connected")

        else:

            st.error("Backend disconnected")

        st.divider()

        repositories = api_get("repositories")

        if repositories:

            available = repositories.get(
                "repositories", []
            )

            active = repositories.get(
                "active_repository", ""
            )

            previous_repository = st.session_state.get(
                "current_repository"
            )

            if previous_repository != active:

                clear_repository_state()

                st.session_state.current_repository = active

            st.markdown("**Active repository**")

            st.code(
                active,
                language="text"
            )

            if available:

                default_index = (
                    available.index(active)
                    if active in available
                    else 0
                )

                selected = st.selectbox(
                    "Select repository",
                    available,
                    index=default_index
                )

                if st.button(
                    "Load Repository",
                    type="primary",
                    use_container_width=True
                ):

                    with st.spinner(
                        "Loading repository..."
                    ):

                        result = api_post(
                            "repository/load",
                            {"repository": selected}
                        )

                    if result:

                        clear_repository_state()

                        st.rerun()

                if st.button(
                    "Reindex Repository",
                    use_container_width=True
                ):

                    with st.spinner(
                        "Rebuilding repository index..."
                    ):

                        result = api_post(
                            "repository/reindex",
                            {}
                        )

                    if result:

                        clear_repository_state()

                        st.rerun()

            else:

                st.warning(
                    "No repositories available."
                )

        st.divider()

        page = st.radio(
            "Navigation",
            [
                "Overview",
                "AI Assistant",
                "Dependency Graph",
                "Impact Analysis",
                "Code Search",
                "History"
            ]
        )

        st.divider()

        st.caption(
            "Powered by Gemini, Python AST, "
            "NetworkX, FastAPI and SQLite."
        )

        st.caption("RepoIntel v1.2.0")

        st.divider()

        if st.button(
            "Logout",
            use_container_width=True
        ):

            logout()

    pages = {
        "Overview": overview_page,
        "AI Assistant": assistant_page,
        "Dependency Graph": dependency_page,
        "Impact Analysis": impact_page,
        "Code Search": search_page,
        "History": history_page
    }

    pages[page]()


if __name__ == "__main__":

    main()
