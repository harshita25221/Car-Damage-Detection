"""
ui/pages/p6_workshop_estimates.py

Page 6: Workshop Repair Estimates
- Auto-suggests repair items based on detected damage categories
- Interactive table of repair items: Part / Paint / Labour + Material + Amount (₹)
- Allows adding/removing custom items
- Live calculated Total Estimated Repair Cost card in vibrant green
- Navigation to Page 7 (Policy Retrieval RAG)
"""

from typing import List, Dict
import streamlit as st

from ui.components import render_page_title, render_nav_controls
from ui.state import mark_step_completed, invalidate_workshop_dependents
from llm.rules import PART_MATERIAL


def get_default_suggestions(damages: list) -> List[Dict]:
    """Derive smart repair suggestions from detected damage classes."""
    suggestions = []
    seen = set()
    for d in damages:
        t = d.get("type", "")
        if t in seen:
            continue
        seen.add(t)

        if t == "dent":
            suggestions.append({"description": "Minor Dent Repair & Panel Beating", "kind": "labour", "material": "", "amount": 3000.0})
            suggestions.append({"description": "Bumper Paint (Dent Area)", "kind": "paint", "material": "", "amount": 5500.0, "consolidated": True})
        elif t == "scratch":
            suggestions.append({"description": "Front Bumper Scratch Repair & Buffing", "kind": "labour", "material": "", "amount": 4000.0})
            suggestions.append({"description": "Scratch Paint Overhaul", "kind": "paint", "material": "", "amount": 3200.0, "consolidated": True})
        elif t == "crack":
            suggestions.append({"description": "Crack Repair (Lower Panel)", "kind": "labour", "material": "", "amount": 2500.0})
            suggestions.append({"description": "Fiber Bumper Lower Section Replacement", "kind": "part", "material": "fibre", "amount": 4500.0})
        elif t == "glass shatter":
            suggestions.append({"description": "Windshield Glass Replacement", "kind": "part", "material": "glass", "amount": 6500.0})
            suggestions.append({"description": "Glass Sealant & Installation Labour", "kind": "labour", "material": "", "amount": 1500.0})
        elif t == "lamp broken":
            suggestions.append({"description": "Headlight Assembly Replacement", "kind": "part", "material": "plastic", "amount": 5500.0})
            suggestions.append({"description": "Electrical Lamp Fitting Labour", "kind": "labour", "material": "", "amount": 800.0})
        elif t == "tire flat":
            suggestions.append({"description": "New Tyre Replacement (Tubeless)", "kind": "part", "material": "tyre", "amount": 5000.0})
            suggestions.append({"description": "Wheel Balancing & Alignment", "kind": "labour", "material": "", "amount": 600.0})

    if not suggestions:
        # Fallback standard set if no damages detected
        suggestions = [
            {"description": "Front Bumper Repair", "kind": "labour", "material": "", "amount": 4000.0},
            {"description": "Bumper Paint", "kind": "paint", "material": "", "amount": 5500.0, "consolidated": True},
            {"description": "Minor Dent Repair", "kind": "labour", "material": "", "amount": 3000.0},
            {"description": "Crack Repair (Lower Panel)", "kind": "labour", "material": "", "amount": 2500.0}
        ]
    return suggestions


def render():
    render_page_title(
        step_num=6,
        title="Workshop Repair Estimates",
        subtitle="Add or modify repair items (auto-suggested from detected damages)"
    )

    # Initialize items if empty
    damages = (st.session_state.damage_report or {}).get("damages", [])
    if not st.session_state.workshop_items:
        st.session_state.workshop_items = get_default_suggestions(damages)

    col_sugg, col_table = st.columns([1, 2])

    # ------------------------------------------------ Left: Auto-Suggestions
    with col_sugg:
        with st.container(border=True):
            st.markdown("""
            <div class="card-title">Auto-Suggested Items</div>
            <div class="card-subtitle">Based on detected damage categories</div>
            """, unsafe_allow_html=True)

            suggestions = get_default_suggestions(damages)
            for idx, s in enumerate(suggestions):
                item_desc = s["description"]
                item_kind = s["kind"].capitalize()
                item_amt = s["amount"]

                c_desc, c_btn = st.columns([3, 1])
                with c_desc:
                    st.markdown(f"""
                    <div style="font-size: 0.85rem; font-weight: 600; color: #F4F7FF;">{item_desc}</div>
                    <div style="font-size: 0.74rem; color: #9AAEC9;">{item_kind} • ₹{item_amt:,.0f}</div>
                    """, unsafe_allow_html=True)
                with c_btn:
                    if st.button("➕", key=f"p6_add_sugg_{idx}", help=f"Add {item_desc}"):
                        st.session_state.workshop_items.append(dict(s))
                        invalidate_workshop_dependents()
                        st.rerun()
                st.markdown("<div style='height: 1px; background: rgba(255,255,255,0.06); margin: 6px 0;'></div>", unsafe_allow_html=True)

    # ------------------------------------------------ Right: Repair Items Table
    with col_table:
        with st.container(border=True):
            st.markdown(f"""
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; border-bottom: 1px solid rgba(255,255,255,0.08); padding-bottom: 8px;">
                <div class="card-title" style="margin: 0;">Repair Bill Items</div>
                <span style="font-size: 0.8rem; color: #24C8FF; font-weight: 600; background: rgba(36,200,255,0.12); padding: 3px 8px; border-radius: 4px;">{len(st.session_state.workshop_items)} Items</span>
            </div>
            """, unsafe_allow_html=True)

            # Matched header columns for pixel-perfect horizontal alignment
            h_desc, h_type, h_mat, h_amt, h_del = st.columns([3, 1.2, 1.2, 1.8, 0.8])
            with h_desc:
                st.markdown("<div style='font-size: 0.76rem; color: #9AAEC9; text-transform: uppercase; font-weight: 700;'>Part / Work Item</div>", unsafe_allow_html=True)
            with h_type:
                st.markdown("<div style='font-size: 0.76rem; color: #9AAEC9; text-transform: uppercase; font-weight: 700;'>Type</div>", unsafe_allow_html=True)
            with h_mat:
                st.markdown("<div style='font-size: 0.76rem; color: #9AAEC9; text-transform: uppercase; font-weight: 700;'>Material</div>", unsafe_allow_html=True)
            with h_amt:
                st.markdown("<div style='font-size: 0.76rem; color: #9AAEC9; text-transform: uppercase; font-weight: 700; text-align: right;'>Amount (₹)</div>", unsafe_allow_html=True)
            with h_del:
                st.markdown("<div style='font-size: 0.76rem; color: #9AAEC9; text-transform: uppercase; font-weight: 700; text-align: center;'>Action</div>", unsafe_allow_html=True)

            st.markdown("<div style='height: 1px; background: rgba(36, 200, 255, 0.2); margin: 6px 0 10px 0;'></div>", unsafe_allow_html=True)

            deleted_index = None

            for i, item in enumerate(st.session_state.workshop_items):
                c_desc, c_type, c_mat, c_amt, c_del = st.columns([3, 1.2, 1.2, 1.8, 0.8])

                with c_desc:
                    st.markdown(f"<div style='font-size: 0.88rem; font-weight: 500; color: #F4F7FF; padding-top: 4px;'>{item.get('description','')}</div>", unsafe_allow_html=True)
                with c_type:
                    st.markdown(f"<div style='font-size: 0.82rem; color: #24C8FF; padding-top: 4px;'>{item.get('kind','').capitalize()}</div>", unsafe_allow_html=True)
                with c_mat:
                    st.markdown(f"<div style='font-size: 0.82rem; color: #9AAEC9; padding-top: 4px;'>{item.get('material','-').capitalize() or '-'}</div>", unsafe_allow_html=True)
                with c_amt:
                    st.markdown(f"<div style='font-size: 0.9rem; font-weight: 700; color: #F4F7FF; text-align: right; font-family: monospace; padding-top: 4px;'>₹{item.get('amount',0.0):,.0f}</div>", unsafe_allow_html=True)
                with c_del:
                    if st.button("🗑️", key=f"p6_del_{i}"):
                        deleted_index = i

                st.markdown("<div style='height: 1px; background: rgba(255,255,255,0.04); margin: 4px 0;'></div>", unsafe_allow_html=True)

            if deleted_index is not None:
                st.session_state.workshop_items.pop(deleted_index)
                invalidate_workshop_dependents()
                st.rerun()

            # Add Custom Item Expander
            with st.expander("➕ Add Custom Repair Item", expanded=False):
                c_ad1, c_ad2 = st.columns([2, 1])
                with c_ad1:
                    new_desc = st.text_input("Item Description", "Front Door Scratch Repaint", key="p6_new_desc")
                with c_ad2:
                    new_kind = st.selectbox("Type", ["part", "paint", "labour"], key="p6_new_kind")

                c_ad3, c_ad4 = st.columns([1, 1])
                with c_ad3:
                    new_mat = st.selectbox(
                        "Material (if Part)",
                        ["plastic", "metal", "rubber", "glass", "fibre", "tyre", "battery", "other"],
                        key="p6_new_mat"
                    ) if new_kind == "part" else ""
                with c_ad4:
                    new_amt = st.number_input("Amount (₹)", min_value=100.0, value=2500.0, step=500.0, key="p6_new_amt")

                if st.button("Add to Estimate List", type="primary", key="p6_submit_add_btn", use_container_width=True):
                    st.session_state.workshop_items.append({
                        "description": new_desc,
                        "kind": new_kind,
                        "material": new_mat,
                        "amount": float(new_amt),
                        "consolidated": True
                    })
                    invalidate_workshop_dependents()
                    st.rerun()

    # ------------------------------------------------ Bottom Total Cost Card
    total_repair_cost = sum(it.get("amount", 0.0) for it in st.session_state.workshop_items)

    st.markdown(f"""
    <div style="background: linear-gradient(135deg, rgba(21, 217, 155, 0.12) 0%, rgba(13, 27, 48, 0.85) 100%); border: 1px solid rgba(21, 217, 155, 0.45); border-radius: 12px; padding: 16px 24px; display: flex; justify-content: space-between; align-items: center; margin-top: 1.25rem; box-shadow: 0 0 20px rgba(21, 217, 155, 0.1);">
        <div>
            <div style="font-size: 0.82rem; text-transform: uppercase; color: #9AAEC9; letter-spacing: 0.05em; font-weight: 600;">Total Estimated Repair Cost</div>
            <div style="font-size: 0.78rem; color: #64748B;">Sum of all workshop replacement parts, painting and labour</div>
        </div>
        <div style="font-size: 2.2rem; font-weight: 800; color: #15D99B; font-family: monospace;">₹ {total_repair_cost:,.0f}</div>
    </div>
    """, unsafe_allow_html=True)

    mark_step_completed(6, True)

    render_nav_controls(
        prev_step=5,
        next_step=7,
        next_label="Continue to Policy Retrieval (RAG) ➔",
        disabled_next=(total_repair_cost <= 0)
    )
