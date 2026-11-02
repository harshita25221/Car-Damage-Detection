"""
ui/pages/p7_policy_retrieval.py

Page 7: Relevant Policy Clauses (RAG)
- Semantic search across ChromaDB vector database (700 policy chunks)
- Search bar pre-filled with auto-generated query from detected damages
- Left column: Detailed clause cards with [S1], [S2] badges, document page & section
- Right column: "Top Retrieved Clauses" numbered summary
- Navigation to Page 8 (Claim Estimation)
"""

import streamlit as st

from ui.components import render_page_title, render_nav_controls
from ui.state import mark_step_completed
from rag.retrieve import retrieve, build_queries, INSURER_DISPLAY
from rag.ingest import get_collection


def render():
    render_page_title(
        step_num=7,
        title="Relevant Policy Clauses (RAG)",
        subtitle="Semantic search to retrieve applicable policy terms from insurer documents"
    )

    parsed = st.session_state.parsed_schedule or {}
    ins_key = parsed.get("insurer") or "bajaj_general"
    ins_display = INSURER_DISPLAY.get(ins_key, "Bajaj General Insurance")

    # Smart default query
    damages = (st.session_state.damage_report or {}).get("damages", [])
    damage_types = [d.get("type") for d in damages] if damages else ["dent", "scratch"]
    default_q = f"rate of depreciation on {' '.join(damage_types)} parts deductible total loss exclusions"

    # Search bar matching reference UI with vertical alignment
    c_q, c_btn = st.columns([5, 1])
    with c_q:
        user_query = st.text_input(
            "Search Query",
            value=st.session_state.rag_query if st.session_state.rag_query else "bumper and plastic parts depreciation",
            label_visibility="collapsed",
            key="p7_query_input"
        )
    with c_btn:
        search_clicked = st.button("🔍 Search", type="primary", use_container_width=True, key="p7_search_btn")

    # Perform retrieval if search clicked or first time
    if search_clicked or not st.session_state.retrieved_chunks:
        with st.spinner(f"Retrieving policy clauses from {ins_display} collection in ChromaDB..."):
            try:
                st.session_state.rag_query = user_query
                queries = [user_query]
                auto_queries = build_queries(st.session_state.damage_report or {}, parsed)
                queries.extend(auto_queries[:3])

                chunks = retrieve(queries=queries, insurer=ins_key, max_chunks=5)
                st.session_state.retrieved_chunks = chunks
                mark_step_completed(7, True)
            except Exception as e:
                st.error(f"RAG Retrieval Error: {e}")

    chunks = st.session_state.retrieved_chunks

    col_results, col_top = st.columns([3, 2])

    # ------------------------------------------------ Left: Clause Cards
    with col_results:
        st.markdown(f"""
        <div style="font-size: 0.88rem; color: #9AAEC9; margin-bottom: 12px;">
            Showing <strong style="color: #24C8FF;">{len(chunks)}</strong> relevant policy clauses for <strong style="color: #F4F7FF;">{ins_display}</strong>
        </div>
        """, unsafe_allow_html=True)

        if chunks:
            for idx, ch in enumerate(chunks, 1):
                meta = ch.get("metadata", {})
                doc_type = meta.get("doc_type", "wording").capitalize()
                page = meta.get("page_start", "?")
                sec = meta.get("cover") or meta.get("section") or "Policy Conditions"
                preview_text = ch.get("text", "")

                clause_card_html = (
                    '<div class="ui-card" style="margin-bottom: 8px;">'
                    '<div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 8px;">'
                    '<div style="display: flex; align-items: center; gap: 8px;">'
                    '<span style="background: rgba(255, 93, 112, 0.2); color: #FF5D70; border: 1px solid rgba(255, 93, 112, 0.4); padding: 2px 7px; border-radius: 4px; font-weight: 700; font-size: 0.72rem;">PDF</span>'
                    f'<span style="font-size: 0.95rem; font-weight: 700; color: #F4F7FF;">[S{idx}] {sec}</span>'
                    '</div>'
                    f'<span style="font-size: 0.75rem; color: #9AAEC9;">Page {page} • {doc_type}</span>'
                    '</div>'
                    '<div style="font-size: 0.84rem; color: #9AAEC9; line-height: 1.5; background: #071426; padding: 10px 14px; border-radius: 8px; border: 1px solid rgba(255,255,255,0.05);">'
                    f'{preview_text[:280]}...'
                    '</div>'
                    '</div>'
                )
                st.markdown(clause_card_html, unsafe_allow_html=True)

                with st.expander(f"View Full Clause [S{idx}] Passage", expanded=False):
                    st.markdown(f"**Document File:** `{meta.get('file', 'wording.pdf')}` | **UIN:** `{meta.get('uin', 'N/A')}`")
                    st.text_area("Passage Text:", value=preview_text, height=140, disabled=True, key=f"p7_txt_{idx}")

                st.markdown("<div style='margin-bottom: 12px;'></div>", unsafe_allow_html=True)
        else:
            st.info("No policy clauses found matching your query.")

    # ------------------------------------------------ Right: Top Retrieved Summary
    with col_top:
        with st.container(border=True):
            st.markdown("""
            <div class="card-title">Top Retrieved Clauses</div>
            <div class="card-subtitle">Source citations used in claim reasoning</div>
            """, unsafe_allow_html=True)

            top_items = []
            if chunks:
                for idx, ch in enumerate(chunks, 1):
                    meta = ch.get("metadata", {})
                    page = meta.get("page_start", "?")
                    sec = meta.get("cover") or meta.get("section") or "Policy Condition"

                    top_items.append(
                        f'<div style="display: flex; align-items: center; gap: 10px; padding: 10px 12px; background: #071426; border-radius: 8px; margin-bottom: 8px; border: 1px solid rgba(36,200,255,0.1);">'
                        f'<div style="background: linear-gradient(135deg, #1677FF 0%, #24C8FF 100%); color: white; border-radius: 50%; width: 22px; height: 22px; min-width: 22px; display: flex; align-items: center; justify-content: center; font-size: 0.75rem; font-weight: 700;">{idx}</div>'
                        f'<div style="flex: 1; overflow: hidden;">'
                        f'<div style="font-size: 0.84rem; font-weight: 600; color: #F4F7FF; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">{sec}</div>'
                        f'<div style="font-size: 0.72rem; color: #24C8FF;">[S{idx}] Page {page}</div>'
                        f'</div>'
                        f'</div>'
                    )

            st.markdown("".join(top_items), unsafe_allow_html=True)

    mark_step_completed(7, True)

    render_nav_controls(
        prev_step=6,
        next_step=8,
        next_label="Proceed to Claim Estimation ➔",
        disabled_next=(len(chunks) == 0)
    )
