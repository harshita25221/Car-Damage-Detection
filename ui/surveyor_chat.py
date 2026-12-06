"""
ui/surveyor_chat.py

Floating Conversational AI Insurance Surveyor Chatbot for Step 9 (AI-Powered Claim Explanation).
Provides context-aware advisory based on:
- FNOL Claimant & Incident Declaration
- Insurer Policy Schedule & Add-ons
- YOLO26m Damage Detection Findings (Damages, Severity, Affected Area %)
- Workshop Repair Itemized Estimates
- Indian Motor Tariff Claim Calculation (Gross, Depreciation, Deductible, Net Payable)
- ChromaDB Policy Clauses (RAG) & Claude 3.5 Sonnet / Grounded Surveyor Engine
"""

from __future__ import annotations

import html
import os
import re
from typing import Any, Dict, List, Optional
import streamlit as st
from markdown_it import MarkdownIt

from rag.retrieve import retrieve, normalize_insurer
from llm.report import DEFAULT_MODEL, DISCLAIMER, get_secret

_md_parser = MarkdownIt().enable("table")


def format_surveyor_markdown(content: str) -> str:
    """Safely render Markdown content into styled HTML for the chatbot interface."""
    if not content:
        return ""

    # Parse markdown (supports tables, lists, bold, italics, headings, paragraphs)
    rendered_html = _md_parser.render(content)

    # Wrap <table> elements in responsive scrollable container
    rendered_html = rendered_html.replace("<table>", '<div class="surveyor-table-wrap"><table>').replace(
        "</table>", "</table></div>"
    )

    # Format policy citation pills [S1], [S2] etc.
    rendered_html = re.sub(
        r"\[(S\d+)\]",
        r'<span class="surveyor-cite-pill">[\1]</span>',
        rendered_html,
    )

    return rendered_html


def get_initial_greeting() -> dict[str, str]:
    """Default welcoming greeting from the AI Insurance Surveyor."""
    return {
        "role": "assistant",
        "content": (
            "👋 **Hello! I am your AI Insurance Surveyor.**\n\n"
            "I have reviewed your accident intimation, YOLO26m damage detection report, "
            "workshop repair estimates, and policy schedule.\n\n"
            "Ask me anything regarding your damage assessment, severity classification, "
            "depreciation rules, deductible deductions, or next steps in filing your claim!"
        )
    }


def get_suggested_questions(severity: str = "HIGH") -> list[str]:
    """Curated list of suggested questions for the claimant."""
    sev = severity.upper() if severity else "HIGH"
    return [
        f"Why was my vehicle damage classified as {sev} severity?",
        "Is my detected damage covered under my insurance policy?",
        "Why is depreciation deducted from my claim?",
        "How was my estimated payable amount calculated?",
        "Does my policy include zero depreciation?",
        "Which exclusions apply to my accident?",
        "What should I do next to proceed with my claim?"
    ]


def gather_surveyor_context() -> dict[str, Any]:
    """Extract and consolidate claim facts from Streamlit session state."""
    decl = st.session_state.get("user_verification_input") or {}
    sched = st.session_state.get("parsed_schedule") or {}
    dmg = st.session_state.get("damage_report") or {}
    calc = st.session_state.get("claim_calculation") or {}
    workshop = st.session_state.get("workshop_items") or []
    chunks = st.session_state.get("retrieved_chunks") or []
    rep = st.session_state.get("final_report") or {}

    overall_sev = (dmg.get("overall_severity") or "moderate").upper()
    total_area = dmg.get("total_affected_area_pct", 0.0)

    return {
        "decl": decl,
        "sched": sched,
        "dmg": dmg,
        "calc": calc,
        "workshop": workshop,
        "chunks": chunks,
        "final_report": rep,
        "overall_sev": overall_sev,
        "total_area": total_area
    }


def query_rag_if_needed(user_query: str, ctx: dict[str, Any]) -> list[dict]:
    """Retrieve policy clauses from ChromaDB if query relates to terms, exclusions, or covers."""
    sched = ctx.get("sched") or {}
    insurer_raw = sched.get("insurer") or sched.get("insurer_display") or "bajaj_general"
    insurer_id = normalize_insurer(str(insurer_raw)) or "bajaj_general"

    policy_keywords = [
        "cover", "exclusion", "exclude", "depreciation", "zero dep", "nil dep",
        "plastic", "rubber", "glass", "paint", "deductible", "excess", "salvage",
        "bumper", "light", "lamp", "dent", "scratch", "clause", "policy", "imt",
        "tariff", "condition", "accident", "claim", "surveyor", "wear", "tear"
    ]
    query_lower = user_query.lower()
    if any(k in query_lower for k in policy_keywords):
        try:
            extra_chunks = retrieve([user_query], insurer=insurer_id, max_chunks=3)
            return extra_chunks
        except Exception:
            return []
    return []


def build_system_prompt(ctx: dict[str, Any], extra_chunks: list[dict]) -> str:
    """Build a comprehensive, grounded system prompt for Claude 3.5."""
    decl = ctx["decl"]
    sched = ctx["sched"]
    dmg = ctx["dmg"]
    calc = ctx["calc"]
    workshop = ctx["workshop"]
    all_chunks = list(ctx.get("chunks", []))
    
    # Merge newly retrieved chunks avoiding duplicates
    existing_ids = {c.get("id") for c in all_chunks}
    for ec in extra_chunks:
        if ec.get("id") not in existing_ids:
            all_chunks.append(ec)

    damages_list = []
    for d in dmg.get("damages", []):
        damages_list.append(
            f"- Type: {d.get('type')}, Confidence: {d.get('confidence', 0):.2f}, "
            f"Area %: {d.get('area_pct_of_car_estimate', 0):.1f}%, Severity: {d.get('severity')}"
        )
    damages_str = "\n".join(damages_list) if damages_list else "No visual damage detected."

    workshop_list = []
    for it in workshop:
        workshop_list.append(
            f"- {it.get('part_or_job', 'Part')}: Material={it.get('material', 'metal')}, "
            f"Action={it.get('action', 'repair')}, Estimated Cost=₹{it.get('cost', 0):,.2f}"
        )
    workshop_str = "\n".join(workshop_list) if workshop_list else "No workshop items listed."

    sources_list = []
    for idx, c in enumerate(all_chunks[:6], 1):
        m = c.get("metadata", {})
        sources_list.append(
            f"[S{idx}] {m.get('doc_type', 'Policy')} p.{m.get('page_start', '?')} - "
            f"{m.get('cover') or m.get('section', 'General')}: {c.get('text', '')[:200]}..."
        )
    sources_str = "\n".join(sources_list) if sources_list else "No policy chunks retrieved."

    system_text = f"""You are the AI Insurance Surveyor, a senior loss assessor and motor claims specialist.
You assist the claimant by explaining their completed car damage assessment and insurance settlement projection.

CURRENT CLAIM CONTEXT:
1. Claimant Declaration:
   - Claimant Name: {decl.get('name', 'N/A')}
   - Registration Number: {decl.get('plate', 'N/A')}
   - Vehicle Make & Model: {decl.get('model', 'N/A')}
   - Vehicle Age: {decl.get('age_years', 'N/A')} years
   - Accident Date & Time: {decl.get('accident_date', 'N/A')} {decl.get('accident_time', '')}
   - Accident Location: {decl.get('accident_location', 'N/A')}
   - Cause of Damage: {decl.get('cause', 'Accidental collision')}
   - Incident Description: {decl.get('description', 'N/A')}

2. Insurance Policy Schedule:
   - Insurer: {sched.get('insurer_display', sched.get('insurer', 'Motor Insurer'))}
   - Policy Number: {sched.get('policy_number', 'N/A')}
   - Policy Type: {sched.get('policy_type', 'Private Car Package Policy')}
   - Policy Period: {sched.get('policy_period', 'Active')}
   - Insured Declared Value (IDV): ₹{sched.get('idv', 0):,.2f}
   - Compulsory Deductible: ₹{calc.get('deductible', 1000):,.2f}
   - Add-on Covers: {', '.join(sched.get('addons', []) or []) or 'None'}

3. YOLO26m Damage Detection:
   - Overall Severity: {ctx['overall_sev']}
   - Total Affected Area: {ctx['total_area']:.1f}% of vehicle profile
   - Detected Damage Instances:
{damages_str}

4. Workshop Repair Estimates:
{workshop_str}

5. Deterministic Claim Calculation (Indian Motor Tariff):
   - Gross Assessed Damage: ₹{calc.get('gross_assessed', 0):,.2f}
   - Material Depreciation Deducted: -₹{calc.get('depreciation_material', 0):,.2f}
   - Paint Depreciation Deducted: -₹{calc.get('depreciation_paint', 0):,.2f}
   - Total Depreciation: -₹{calc.get('depreciation_total', 0):,.2f}
   - Net Assessed Amount: ₹{calc.get('net_assessed', 0):,.2f}
   - Applicable Deductible (Policy Excess): -₹{calc.get('deductible', 0):,.2f}
   - Net Estimated Payable Claim: ₹{calc.get('payable', 0):,.2f}
   - Zero-Depreciation Add-on Applied: {calc.get('depreciation_addon_applied', False)}

6. Policy Excerpts (RAG Sources):
{sources_str}

SURVEYOR OPERATIONAL GUIDELINES:
1. Explain the numbers clearly. The Gross Workshop Estimate is ₹{calc.get('gross_assessed', 0):,.2f}, and after statutory depreciation (-₹{calc.get('depreciation_total', 0):,.2f}) and deductible excess (-₹{calc.get('deductible', 0):,.2f}), the net payable amount is ₹{calc.get('payable', 0):,.2f}.
2. Strictly NEVER invent or recalculate amounts. Explain only the pre-computed figures.
3. Reference sources like [S1], [S2] whenever referring to policy terms or conditions.
4. Maintain a professional, reassuring, and helpful surveyor demeanor.
5. Clarify that this is an AI-assisted advisory projection; final settlement is subject to physical inspection by the insurer's appointed loss assessor.
"""
    return system_text


def generate_surveyor_fallback_response(query: str, ctx: dict[str, Any]) -> str:
    """Deterministic, highly accurate surveyor explanation when Claude API is unreachable."""
    q = query.lower()
    decl = ctx["decl"]
    sched = ctx["sched"]
    dmg = ctx["dmg"]
    calc = ctx["calc"]
    workshop = ctx["workshop"]
    sev = ctx["overall_sev"]
    total_area = ctx["total_area"]
    insurer = sched.get("insurer_display") or sched.get("insurer") or "your insurer"
    policy_type = sched.get("policy_type", "Private Car Package Policy")
    addons = sched.get("addons") or []
    has_zero_dep = any("depreciation" in a.lower() or "zero" in a.lower() or "nil" in a.lower() for a in addons)

    gross = calc.get("gross_assessed", 0.0)
    dep_total = calc.get("depreciation_total", 0.0)
    net_assessed = calc.get("net_assessed", 0.0)
    deductible = calc.get("deductible", 1000.0)
    payable = calc.get("payable", 0.0)
    age_months = calc.get("age_months", 48.0)

    # 1. Severity Question
    if "severity" in q or "high" in q or "classified" in q:
        dmg_count = len(dmg.get("damages", []))
        parts_damaged = ", ".join(d.get("type", "damage") for d in dmg.get("damages", [])) or "body panels"
        return (
            f"**Automated Severity Classification: {sev}**\n\n"
            f"Your vehicle's damage was classified as **{sev}** severity by the YOLO26m-seg neural model based on two key factors:\n\n"
            f"1. **Affected Surface Area:** The detected damages account for **{total_area:.1f}%** of the estimated vehicle profile. Under insurance assessment guidelines, damage exceeding 20% or spanning multiple structural panels triggers a High severity tier.\n"
            f"2. **Damage Category & Type:** A total of **{dmg_count} damage instance(s)** were identified ({parts_damaged}). Significant deformation, structural bumper displacement, or broken lighting units require replacement rather than light cosmetic touching.\n\n"
            f"This classification directly informs the workshop repair scope and surveyor review priority."
        )

    # 2. Coverage Question
    if "covered" in q or "coverage" in q:
        return (
            f"**Insurance Policy Coverage Assessment**\n\n"
            f"Under your **{insurer}** policy ({policy_type}), accidental loss and external collision damages are covered under **Section 1 (Own Damage)** [S1].\n\n"
            f"• **Included:** Body panel damage, repair labor, and component replacement arising directly from the incident declared on {decl.get('accident_date', 'the accident date')}.\n"
            f"• **Deductions:** As per policy terms, statutory material depreciation and the compulsory policy excess of ₹{deductible:,.2f} are subtracted from the gross workshop bill.\n"
            f"• **Condition:** All repairs must be carried out at an authorized network garage to avail cashless settlement facilities [S2]."
        )

    # 3. Zero Depreciation / Specific Add-on Question (Check before general depreciation)
    if "zero" in q or "nil" in q or "add-on" in q or "addon" in q:
        if has_zero_dep:
            return (
                f"**Zero Depreciation Add-on Status: Active ✅**\n\n"
                f"Your policy schedule includes an active **Zero Depreciation / Nil Depreciation** endorsement ({', '.join(addons)}).\n\n"
                f"• This endorsement protects you against statutory deductions on plastic, rubber, metal, and glass replacement parts.\n"
                f"• Only compulsory policy excess (₹{deductible:,.2f}) and non-covered consumables remain payable by the insured [S1]."
            )
        else:
            return (
                f"**Zero Depreciation Add-on Status: Not Included ❌**\n\n"
                f"Your current policy schedule with **{insurer}** does not list a Zero Depreciation / Nil Depreciation add-on cover.\n\n"
                f"Consequently, standard **Indian Motor Tariff depreciation** was deducted across replacement parts based on vehicle age ({age_months:.1f} months), resulting in a depreciation deduction of **₹{dep_total:,.2f}**."
            )

    # 4. General Depreciation Question
    if "depreciation" in q or "deducted" in q or "dep" in q:
        zero_dep_note = (
            "*(Note: Your policy includes a zero-depreciation add-on, which waives material depreciation on eligible components.)*"
            if has_zero_dep else
            "*(Standard Indian Motor Tariff scale applies because a zero-depreciation add-on is not active on this schedule.)*"
        )
        return (
            f"**Depreciation Deductions Breakdown**\n\n"
            f"Depreciation is deducted in accordance with **Indian Motor Tariff (IMT) Regulations** based on component materials and vehicle age ({age_months:.1f} months / ~{age_months/12:.1f} years):\n\n"
            f"• **Rubber, Plastic & Nylon Parts:** 50% statutory depreciation.\n"
            f"• **Glass Components:** Nil (0%) depreciation.\n"
            f"• **Fiber Glass Parts:** 30% depreciation.\n"
            f"• **Metal Body Panels:** Scaled based on vehicle age (0% to 50%).\n"
            f"• **Painting Charges:** Standard 50% deduction on paint material cost.\n\n"
            f"Total depreciation deducted from your workshop estimate is **₹{dep_total:,.2f}**.\n\n"
            f"{zero_dep_note}"
        )

    # 5. Calculation / Payable Amount Question
    if "calculated" in q or "payable" in q or "lower" in q or "payout" in q or "formula" in q:
        diff = gross - payable
        return (
            f"**Claim Settlement Calculation Breakdown**\n\n"
            f"The estimated payable amount of **₹{payable:,.2f}** was calculated using the statutory insurer formula:\n\n"
            f"1. **Gross Workshop Repair Estimate:** ₹{gross:,.2f}\n"
            f"2. **Less Material & Paint Depreciation:** - ₹{dep_total:,.2f}\n"
            f"3. **Net Assessed Loss:** ₹{net_assessed:,.2f}\n"
            f"4. **Less Compulsory Policy Deductible (Excess):** - ₹{deductible:,.2f}\n"
            f"──────────────────────────────────────────\n"
            f"**Estimated Insurance Payable Settlement:** **₹{payable:,.2f}**\n\n"
            f"The difference of **₹{diff:,.2f}** represents your out-of-pocket customer liability (depreciation + compulsory excess)."
        )

    # 6. Exclusions Question
    if "exclusion" in q or "exclude" in q or "not cover" in q:
        return (
            f"**Applicable Policy Exclusions (General Exceptions)**\n\n"
            f"Under standard Indian Motor Policy terms [S1], the following conditions are excluded from claim settlement:\n\n"
            f"1. **Driver Licensing:** Accidents occurring while the vehicle is driven by an individual without an effective, valid driving license.\n"
            f"2. **Intoxication:** Damage occurring while under the influence of alcohol, drugs, or intoxicating substances.\n"
            f"3. **Tyres & Tubes:** Damage to tyres/tubes only, unless the insured vehicle suffers accidental damage at the same time.\n"
            f"4. **Wear & Tear:** Gradual mechanical or electrical breakdown, rust, corrosion, and pre-existing deterioration.\n"
            f"5. **Consequential Loss:** Loss of use, depreciation of market value, or secondary damage resulting after the incident."
        )

    # 7. Next Steps Question
    if "next" in q or "step" in q or "proceed" in q or "file" in q:
        return (
            f"**Recommended Surveyor Next Steps**\n\n"
            f"To expedite the processing of your claim with **{insurer}**, please complete the following steps:\n\n"
            f"1. **Claim Intimation (FNOL):** Register your claim immediately via {insurer}'s claims helpline or official app quoting policy number `{sched.get('policy_number', 'from your schedule')}`.\n"
            f"2. **Authorized Garage:** Move your vehicle ({decl.get('model', 'insured car')}, `{decl.get('plate', 'DL10AB1234')}`) to an approved network cashless garage.\n"
            f"3. **Physical Survey:** Keep the vehicle in its post-accident condition until the insurer's appointed loss assessor completes the physical survey.\n"
            f"4. **Documentation:** Provide copies of your Driving License, Registration Certificate (RC), Policy Certificate, and this preliminary assessment report."
        )

    # 8. General / Contextual response
    return (
        f"**Surveyor Assessment Guidance**\n\n"
        f"Regarding your inquiry for vehicle **{decl.get('model', 'insured vehicle')}** (`{decl.get('plate', 'N/A')}`):\n\n"
        f"• **Assessed Repair Cost:** ₹{gross:,.2f}\n"
        f"• **Statutory Deductions (Depreciation + Excess):** ₹{dep_total + deductible:,.2f}\n"
        f"• **Projected Net Insurance Settlement:** **₹{payable:,.2f}**\n\n"
        f"All damages detected by YOLO26m ({ctx['overall_sev']} severity) are documented in your assessment record. "
        f"If you need specific details on parts depreciation, policy add-on benefits, or garage inspection procedures, feel free to ask!"
    )


def generate_surveyor_response(query: str, history: list[dict], ctx: dict[str, Any]) -> str:
    """Generate response using Groq with dynamic RAG, or fallback smoothly."""
    extra_chunks = query_rag_if_needed(query, ctx)
    system_prompt = build_system_prompt(ctx, extra_chunks)

    api_key = get_secret("GROQ_API_KEY")
    if api_key and not api_key.startswith("your_"):
        try:
            from groq import Groq
            client = Groq(api_key=api_key)
            
            # Format message history for Groq API
            api_messages = [{"role": "system", "content": system_prompt}]
            for m in history:
                role = m.get("role")
                if role in ("user", "assistant"):
                    api_messages.append({"role": role, "content": m.get("content", "")})
            
            # If current query is not yet in history
            if not api_messages or api_messages[-1].get("content") != query:
                api_messages.append({"role": "user", "content": query})

            model_name = get_secret("GROQ_MODEL") or get_secret("LLM_MODEL") or DEFAULT_MODEL
            resp = client.chat.completions.create(
                model=model_name,
                messages=api_messages,
                max_tokens=900,
                temperature=0.2
            )
            if resp.choices and resp.choices[0].message and resp.choices[0].message.content:
                return resp.choices[0].message.content
        except Exception:
            # Fall back to grounded surveyor engine on network error
            pass

    # Use grounded rule-based surveyor engine
    return generate_surveyor_fallback_response(query, ctx)


def render_floating_surveyor_chat():
    """
    Renders the modern floating AI Insurance Surveyor launcher bubble
    and the expandable chat window overlay on Step 9.
    """
    # Only render if claim calculation is present
    if st.session_state.get("claim_calculation") is None:
        return

    # Ensure chat history has initial greeting
    if not st.session_state.get("surveyor_chat_history"):
        st.session_state.surveyor_chat_history = [get_initial_greeting()]

    ctx = gather_surveyor_context()
    chat_open = st.session_state.get("surveyor_chat_open", False)

    # -------------------------------------------------------------
    # A. Floating Circular Launcher (when closed)
    # -------------------------------------------------------------
    if not chat_open:
        if st.button("💬", key="surveyor_launcher_btn", help="Open AI Insurance Surveyor Chatbot"):
            st.session_state.surveyor_chat_open = True
            st.rerun()
        return

    # -------------------------------------------------------------
    # B. Floating Expandable Chat Window (when open)
    # -------------------------------------------------------------
    with st.container(key="surveyor_chat_window"):
        # 1. Header Bar
        col_hdr_title, col_hdr_clear, col_hdr_min, col_hdr_close = st.columns([7, 1.2, 1.1, 1.1])
        
        with col_hdr_title:
            st.markdown("""
            <div class="surveyor-header-left" style="display: flex; align-items: center; gap: 8px; padding-top: 4px;">
                <div class="surveyor-avatar">🤖</div>
                <div>
                    <div class="surveyor-title-text" style="font-weight: 700; font-size: 0.9rem; color: #F4F7FF;">AI Insurance Surveyor</div>
                    <div class="surveyor-status-indicator" style="font-size: 0.7rem; color: #15D99B;">● Online • Claim-Aware AI</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

        with col_hdr_clear:
            st.markdown('<div class="surveyor-ctrl-btn">', unsafe_allow_html=True)
            if st.button("🗑️", key="surveyor_btn_clear", help="Clear conversation"):
                st.session_state.surveyor_confirm_clear = True
                st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)

        with col_hdr_min:
            st.markdown('<div class="surveyor-ctrl-btn">', unsafe_allow_html=True)
            if st.button("➖", key="surveyor_btn_min", help="Minimize chatbot"):
                st.session_state.surveyor_chat_open = False
                st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)

        with col_hdr_close:
            st.markdown('<div class="surveyor-ctrl-btn surveyor-close-btn">', unsafe_allow_html=True)
            if st.button("✖", key="surveyor_btn_close", help="Close chatbot"):
                st.session_state.surveyor_chat_open = False
                st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)

        # Optional Confirmation for Clear Chat
        if st.session_state.get("surveyor_confirm_clear", False):
            st.markdown("""
            <div style="background: rgba(255, 93, 112, 0.15); border: 1px solid #FF5D70; border-radius: 8px; padding: 8px 12px; margin: 4px 10px;">
                <div style="font-size: 0.78rem; color: #FF5D70; font-weight: 600;">Clear conversation history?</div>
            </div>
            """, unsafe_allow_html=True)
            col_c1, col_c2 = st.columns(2)
            with col_c1:
                if st.button("Yes, Clear", key="surveyor_confirm_yes", use_container_width=True):
                    st.session_state.surveyor_chat_history = [get_initial_greeting()]
                    st.session_state.surveyor_confirm_clear = False
                    st.rerun()
            with col_c2:
                if st.button("Cancel", key="surveyor_confirm_no", use_container_width=True):
                    st.session_state.surveyor_confirm_clear = False
                    st.rerun()

        # 2. Scrollable Messages Container
        with st.container(height=390, autoscroll=True):
            history = st.session_state.get("surveyor_chat_history", [])
            for msg in history:
                role = msg.get("role", "assistant")
                content = msg.get("content", "")
                
                if role == "user":
                    safe_user_content = html.escape(content).replace("\n", "<br>")
                    st.markdown(f"""
                    <div class="surveyor-msg-wrap user">
                        <div class="surveyor-bubble-user">{safe_user_content}</div>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    formatted_content = format_surveyor_markdown(content)
                    st.markdown(f"""
                    <div class="surveyor-msg-wrap assistant">
                        <div class="surveyor-bubble-ai">{formatted_content}</div>
                    </div>
                    """, unsafe_allow_html=True)

            # 3. Suggested Questions (Shown when chat has only initial greeting)
            if len(history) <= 1:
                st.markdown("""
                <div class="surveyor-pill-title">
                    <span>💡</span> Suggested Questions
                </div>
                """, unsafe_allow_html=True)
                
                suggested = get_suggested_questions(ctx["overall_sev"])
                for idx, pill_text in enumerate(suggested):
                    st.markdown('<div class="surveyor-pill-btn">', unsafe_allow_html=True)
                    if st.button(pill_text, key=f"surveyor_pill_{idx}", use_container_width=True):
                        # Add user question
                        st.session_state.surveyor_chat_history.append({"role": "user", "content": pill_text})
                        # Generate AI reply
                        with st.spinner("AI Surveyor analyzing claim assessment..."):
                            reply = generate_surveyor_response(pill_text, st.session_state.surveyor_chat_history, ctx)
                            st.session_state.surveyor_chat_history.append({"role": "assistant", "content": reply})
                        st.rerun()
                    st.markdown('</div>', unsafe_allow_html=True)

        # 4. Message Input Field & Send Button
        st.markdown('<div class="surveyor-input-form">', unsafe_allow_html=True)
        with st.form("surveyor_input_form", clear_on_submit=True):
            col_in, col_btn = st.columns([5, 1])
            user_text = col_in.text_input(
                label="Ask a question",
                placeholder="Ask about your claim assessment...",
                label_visibility="collapsed",
                key="surveyor_text_input"
            )
            submit_clicked = col_btn.form_submit_button("➔", help="Send Question")

            if submit_clicked and user_text.strip():
                clean_text = user_text.strip()
                st.session_state.surveyor_chat_history.append({"role": "user", "content": clean_text})
                with st.spinner("AI Surveyor analyzing claim assessment..."):
                    reply = generate_surveyor_response(clean_text, st.session_state.surveyor_chat_history, ctx)
                    st.session_state.surveyor_chat_history.append({"role": "assistant", "content": reply})
                st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
