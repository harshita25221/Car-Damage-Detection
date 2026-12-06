"""
ui/styles.py

Global dark cinematic styling and responsive CSS tokens for the AI Automobile Damage Detection
& Insurance Claim Assistant application.
Matches the reference UI specifications exactly:
- Deep navy / near-black #050B18 background
- Sidebar #071426 with glowing cyan active indicators
- Content cards #0D1B30, secondary cards #10233B
- Accents: #1677FF (Primary blue), #8B3DFF (Electric purple), #24C8FF (Cyan)
- Status: #15D99B (Green), #F6B94B (Amber), #FF5D70 (Red)
- Fully responsive across desktop, laptop, tablet, and mobile displays
"""

def get_css() -> str:
    return """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600;700&display=swap');

    /* =========================================================================
       1. Global App Root & Reset
       ========================================================================= */
    html, body, [class*="css"], [data-testid="stAppViewContainer"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important;
        background-color: #050B18 !important;
        color: #F4F7FF !important;
        -webkit-font-smoothing: antialiased;
        box-sizing: border-box;
    }

    *, *:before, *:after {
        box-sizing: inherit;
    }

    /* Prevent global horizontal scroll overflow */
    [data-testid="stAppViewContainer"] {
        overflow-x: hidden !important;
    }

    [data-testid="stMainBlockContainer"] {
        padding-top: 1.5rem !important;
        padding-bottom: 3rem !important;
        padding-left: 2rem !important;
        padding-right: 2rem !important;
        max-width: 1440px !important;
        margin: 0 auto !important;
    }

    [data-testid="stHeader"] {
        background-color: rgba(5, 11, 24, 0.85) !important;
        backdrop-filter: blur(12px) !important;
        border-bottom: 1px solid rgba(36, 200, 255, 0.08) !important;
    }

    /* Custom Modern Scrollbars */
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }
    ::-webkit-scrollbar-track {
        background: #050B18;
    }
    ::-webkit-scrollbar-thumb {
        background: rgba(36, 200, 255, 0.25);
        border-radius: 4px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: rgba(36, 200, 255, 0.5);
    }

    /* =========================================================================
       2. Sidebar Styling & Navigation
       ========================================================================= */
    [data-testid="stSidebar"] {
        background-color: #071426 !important;
        border-right: 1px solid rgba(36, 200, 255, 0.12) !important;
        padding-top: 1rem !important;
    }

    [data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
        gap: 0.35rem !important;
    }

    /* Direct styling for sidebar navigation buttons */
    [data-testid="stSidebar"] button {
        text-align: left !important;
        justify-content: flex-start !important;
        width: 100% !important;
        border-radius: 9px !important;
        padding: 0.65rem 0.9rem !important;
        font-size: 0.84rem !important;
        font-weight: 500 !important;
        letter-spacing: -0.01em !important;
        color: #9AAEC9 !important;
        background: #071426 !important;
        border: 1px solid rgba(255, 255, 255, 0.06) !important;
        box-shadow: none !important;
        transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1) !important;
        margin-bottom: 2px !important;
    }

    [data-testid="stSidebar"] button:hover {
        background: rgba(36, 200, 255, 0.08) !important;
        color: #F4F7FF !important;
        border-color: rgba(36, 200, 255, 0.28) !important;
        transform: translateX(3px) !important;
    }

    /* Active navigation button in sidebar */
    [data-testid="stSidebar"] button[kind="primary"],
    [data-testid="stSidebar"] [data-testid="stBaseButton-primary"] {
        background: linear-gradient(90deg, rgba(22, 119, 255, 0.32) 0%, rgba(139, 61, 255, 0.18) 100%) !important;
        color: #FFFFFF !important;
        font-weight: 700 !important;
        border: 1px solid rgba(36, 200, 255, 0.45) !important;
        border-left: 4px solid #24C8FF !important;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.4), inset 0 0 12px rgba(36, 200, 255, 0.1) !important;
    }

    /* =========================================================================
       3. Flexbox Column Equalization & Container Styling
       ========================================================================= */
    /* Ensure multi-column layouts stretch equally across rows */
    [data-testid="stHorizontalBlock"] {
        align-items: stretch !important;
        gap: 1.25rem !important;
    }

    [data-testid="column"] {
        display: flex !important;
        flex-direction: column !important;
        flex: 1 1 0px !important;
    }

    [data-testid="column"] > div {
        display: flex !important;
        flex-direction: column !important;
        flex: 1 1 auto !important;
        height: 100% !important;
    }

    /* Container border=True styling for perfectly equalized cards */
    [data-testid="stVerticalBlockBorderWrapper"] {
        background: #0D1B30 !important;
        border: 1px solid rgba(36, 200, 255, 0.16) !important;
        border-radius: 14px !important;
        padding: 1.25rem !important;
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.3) !important;
        height: 100% !important;
        display: flex !important;
        flex-direction: column !important;
        box-sizing: border-box !important;
        transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
    }

    [data-testid="stVerticalBlockBorderWrapper"]:hover {
        border-color: rgba(36, 200, 255, 0.28) !important;
        box-shadow: 0 8px 26px rgba(0, 0, 0, 0.4) !important;
    }

    /* Content Cards */
    .ui-card {
        background: #0D1B30;
        border: 1px solid rgba(36, 200, 255, 0.16);
        border-radius: 14px;
        padding: 1.25rem;
        margin-bottom: 1.25rem;
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.3);
        height: 100%;
        display: flex;
        flex-direction: column;
        box-sizing: border-box;
        transition: border-color 0.2s ease;
    }

    .ui-card:hover {
        border-color: rgba(36, 200, 255, 0.28);
    }

    .ui-card-secondary {
        background: #10233B;
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 12px;
        padding: 1.1rem;
        margin-bottom: 1rem;
    }

    .card-title {
        font-size: 1.05rem;
        font-weight: 600;
        color: #F4F7FF;
        margin-bottom: 0.4rem;
        display: flex;
        align-items: center;
        gap: 8px;
        letter-spacing: -0.01em;
    }

    .card-subtitle {
        font-size: 0.8rem;
        color: #9AAEC9;
        margin-bottom: 0.85rem;
        line-height: 1.4;
    }

    /* =========================================================================
       4. Top App Header & Page Title Banners
       ========================================================================= */
    .app-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 0.85rem 1.5rem;
        background: linear-gradient(90deg, #071426 0%, #0D1B30 100%);
        border: 1px solid rgba(36, 200, 255, 0.18);
        border-radius: 14px;
        margin-bottom: 1.5rem;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.4), inset 0 1px 0 rgba(255, 255, 255, 0.05);
        flex-wrap: wrap;
        gap: 12px;
    }
    .app-header-left {
        display: flex;
        align-items: center;
        gap: 14px;
    }
    .app-header-icon {
        width: 44px;
        height: 44px;
        min-width: 44px;
        background: linear-gradient(135deg, rgba(22, 119, 255, 0.2) 0%, rgba(139, 61, 255, 0.25) 100%);
        border: 1px solid rgba(36, 200, 255, 0.4);
        border-radius: 10px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.5rem;
        color: #24C8FF;
        box-shadow: 0 0 16px rgba(36, 200, 255, 0.2);
    }
    .app-header-title {
        font-size: 1.25rem;
        font-weight: 700;
        letter-spacing: -0.01em;
        color: #F4F7FF;
        margin: 0;
        line-height: 1.2;
    }
    .app-header-subtitle {
        font-size: 0.8rem;
        color: #9AAEC9;
        margin: 2px 0 0 0;
        font-weight: 400;
    }
    .app-header-right {
        display: flex;
        align-items: center;
        gap: 10px;
        flex-wrap: wrap;
    }
    .model-badge {
        background: rgba(139, 61, 255, 0.15);
        border: 1px solid rgba(139, 61, 255, 0.45);
        color: #c084fc;
        padding: 5px 12px;
        border-radius: 9999px;
        font-size: 0.78rem;
        font-weight: 600;
        font-family: 'JetBrains Mono', monospace;
        display: flex;
        align-items: center;
        gap: 6px;
    }
    .tech-pill {
        background: rgba(22, 119, 255, 0.12);
        border: 1px solid rgba(36, 200, 255, 0.3);
        color: #24C8FF;
        padding: 5px 10px;
        border-radius: 6px;
        font-size: 0.75rem;
        font-weight: 600;
        font-family: 'JetBrains Mono', monospace;
    }
    .user-avatar {
        width: 34px;
        height: 34px;
        background: linear-gradient(135deg, #1677FF 0%, #8B3DFF 100%);
        color: white;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 700;
        font-size: 0.85rem;
        box-shadow: 0 0 12px rgba(22, 119, 255, 0.4);
    }

    /* Page Title Banner */
    .page-title-banner {
        position: relative;
        background: linear-gradient(135deg, #09172B 0%, #0D203A 60%, #071529 100%);
        border: 1px solid rgba(36, 200, 255, 0.2);
        border-radius: 14px;
        padding: 1.25rem 1.6rem;
        margin-bottom: 1.5rem;
        overflow: hidden;
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.35);
    }
    .page-title-banner::after {
        content: '';
        position: absolute;
        right: 0;
        top: 0;
        width: 280px;
        height: 100%;
        background: radial-gradient(circle at 80% 50%, rgba(36, 200, 255, 0.12) 0%, transparent 70%);
        pointer-events: none;
    }
    .page-badge-num {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 28px;
        height: 28px;
        background: linear-gradient(135deg, #1677FF 0%, #24C8FF 100%);
        color: white;
        border-radius: 50%;
        font-weight: 700;
        font-size: 0.85rem;
        margin-right: 10px;
        box-shadow: 0 0 10px rgba(36, 200, 255, 0.4);
    }
    .page-title-text {
        display: inline;
        font-size: 1.35rem;
        font-weight: 700;
        color: #F4F7FF;
        letter-spacing: -0.01em;
        margin: 0;
    }
    .page-subtitle-text {
        margin-top: 4px;
        margin-left: 38px;
        font-size: 0.85rem;
        color: #9AAEC9;
        margin-bottom: 0;
    }

    /* =========================================================================
       5. Metric Cards & Summary Badges
       ========================================================================= */
    .metric-card-grid {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 1rem;
        margin-bottom: 1.25rem;
    }
    .metric-box {
        background: linear-gradient(135deg, #0D1B30 0%, #10233B 100%);
        border: 1px solid rgba(36, 200, 255, 0.16);
        border-radius: 12px;
        padding: 1.1rem 1.25rem;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.25);
        height: 100%;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }
    .metric-box-label {
        font-size: 0.76rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #9AAEC9;
        margin-bottom: 6px;
        font-weight: 600;
    }
    .metric-box-value {
        font-size: 1.65rem;
        font-weight: 700;
        color: #24C8FF;
        line-height: 1.15;
        font-family: 'JetBrains Mono', monospace;
    }

    /* Severity Badges */
    .badge-high {
        background-color: rgba(255, 93, 112, 0.18);
        color: #FF5D70;
        border: 1px solid rgba(255, 93, 112, 0.4);
        padding: 4px 10px;
        border-radius: 9999px;
        font-weight: 600;
        font-size: 0.78rem;
        display: inline-flex;
        align-items: center;
        gap: 4px;
        width: fit-content;
    }
    .badge-moderate {
        background-color: rgba(246, 185, 75, 0.18);
        color: #F6B94B;
        border: 1px solid rgba(246, 185, 75, 0.4);
        padding: 4px 10px;
        border-radius: 9999px;
        font-weight: 600;
        font-size: 0.78rem;
        display: inline-flex;
        align-items: center;
        gap: 4px;
        width: fit-content;
    }
    .badge-low {
        background-color: rgba(21, 217, 155, 0.18);
        color: #15D99B;
        border: 1px solid rgba(21, 217, 155, 0.4);
        padding: 4px 10px;
        border-radius: 9999px;
        font-weight: 600;
        font-size: 0.78rem;
        display: inline-flex;
        align-items: center;
        gap: 4px;
        width: fit-content;
    }

    /* Status Text */
    .status-match {
        color: #15D99B !important;
        font-weight: 600;
    }
    .status-partial {
        color: #F6B94B !important;
        font-weight: 600;
    }
    .status-mismatch {
        color: #FF5D70 !important;
        font-weight: 600;
    }

    /* =========================================================================
       6. Primary & Secondary Buttons
       ========================================================================= */
    .stButton > button {
        background: linear-gradient(135deg, #1677FF 0%, #8B3DFF 100%) !important;
        color: #FFFFFF !important;
        font-weight: 600 !important;
        border: 1px solid rgba(255, 255, 255, 0.15) !important;
        border-radius: 10px !important;
        padding: 0.6rem 1.4rem !important;
        box-shadow: 0 4px 14px rgba(22, 119, 255, 0.35) !important;
        transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1) !important;
        cursor: pointer !important;
    }
    .stButton > button:hover {
        transform: translateY(-1px) !important;
        box-shadow: 0 6px 20px rgba(139, 61, 255, 0.5) !important;
    }
    .stButton > button:active {
        transform: translateY(1px) !important;
    }

    /* Streamlit Download Button */
    .stDownloadButton > button {
        border-radius: 10px !important;
        padding: 0.65rem 1.4rem !important;
        font-weight: 600 !important;
        transition: all 0.2s ease !important;
        width: 100% !important;
    }
    .stDownloadButton > button[kind="primary"] {
        background: linear-gradient(135deg, #1677FF 0%, #24C8FF 100%) !important;
        color: #FFFFFF !important;
        border: 1px solid rgba(36, 200, 255, 0.4) !important;
        box-shadow: 0 4px 16px rgba(22, 119, 255, 0.35) !important;
    }
    .stDownloadButton > button[kind="primary"]:hover {
        transform: translateY(-1px) !important;
        box-shadow: 0 6px 22px rgba(36, 200, 255, 0.5) !important;
    }
    .stDownloadButton > button[kind="secondary"] {
        background: #10233B !important;
        color: #24C8FF !important;
        border: 1px solid rgba(36, 200, 255, 0.3) !important;
    }
    .stDownloadButton > button[kind="secondary"]:hover {
        background: rgba(36, 200, 255, 0.12) !important;
        color: #FFFFFF !important;
    }

    /* Secondary Action Button */
    .secondary-button > button {
        background: #10233B !important;
        color: #24C8FF !important;
        border: 1px solid rgba(36, 200, 255, 0.3) !important;
        box-shadow: none !important;
    }
    .secondary-button > button:hover {
        background: rgba(36, 200, 255, 0.12) !important;
    }

    /* Compact / Action Icon buttons (e.g. Delete, Add) */
    button[key*="_del_"], button[key*="_add_sugg_"] {
        padding: 0.35rem 0.6rem !important;
        min-height: 36px !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
    }

    /* =========================================================================
       7. Streamlit Inputs, Dropdowns, Uploader, Expander Overrides
       ========================================================================= */
    div[data-baseweb="input"],
    div[data-baseweb="base-input"] {
        background-color: #071426 !important;
        border-color: rgba(36, 200, 255, 0.25) !important;
        border-radius: 8px !important;
        color: #F4F7FF !important;
    }
    div[data-baseweb="input"]:focus-within {
        border-color: #24C8FF !important;
        box-shadow: 0 0 10px rgba(36, 200, 255, 0.25) !important;
    }
    div[data-baseweb="select"] > div {
        background-color: #071426 !important;
        border-color: rgba(36, 200, 255, 0.25) !important;
        border-radius: 8px !important;
        color: #F4F7FF !important;
    }
    textarea {
        background-color: #071426 !important;
        color: #F4F7FF !important;
        border-color: rgba(36, 200, 255, 0.25) !important;
        border-radius: 8px !important;
    }

    /* File Uploader */
    [data-testid="stFileUploader"] section {
        background-color: #071426 !important;
        border: 1px dashed rgba(36, 200, 255, 0.35) !important;
        border-radius: 12px !important;
        padding: 1.25rem !important;
        transition: all 0.2s ease !important;
    }
    [data-testid="stFileUploader"] section:hover {
        border-color: #24C8FF !important;
        background-color: rgba(36, 200, 255, 0.05) !important;
    }

    /* Camera Input */
    [data-testid="stCameraInput"] {
        border-radius: 12px !important;
        overflow: hidden !important;
    }

    /* Expander */
    [data-testid="stExpander"] {
        background-color: #071426 !important;
        border: 1px solid rgba(36, 200, 255, 0.16) !important;
        border-radius: 10px !important;
        margin-top: 0.75rem !important;
    }
    [data-testid="stExpander"] summary {
        color: #24C8FF !important;
        font-weight: 600 !important;
        padding: 0.75rem 1rem !important;
    }

    /* Streamlit Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px !important;
        background-color: #071426 !important;
        padding: 6px !important;
        border-radius: 10px !important;
        border: 1px solid rgba(36, 200, 255, 0.15) !important;
        width: 100% !important;
    }
    .stTabs [data-baseweb="tab"] {
        color: #9AAEC9 !important;
        border-radius: 8px !important;
        padding: 8px 16px !important;
        font-weight: 600 !important;
        border: none !important;
        flex: 1 !important;
        text-align: center !important;
        justify-content: center !important;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #1677FF 0%, #8B3DFF 100%) !important;
        color: #FFFFFF !important;
    }

    /* =========================================================================
       8. Waveform Animation (Detection Status)
       ========================================================================= */
    .wave-container {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 6px;
        height: 44px;
        margin: 1rem 0;
    }
    .wave-bar {
        width: 4px;
        height: 100%;
        background: linear-gradient(180deg, #24C8FF 0%, #8B3DFF 100%);
        border-radius: 2px;
        animation: wave 1.2s ease-in-out infinite alternate;
    }
    .wave-bar:nth-child(2) { animation-delay: 0.15s; height: 70%; }
    .wave-bar:nth-child(3) { animation-delay: 0.3s; height: 90%; }
    .wave-bar:nth-child(4) { animation-delay: 0.45s; height: 50%; }
    .wave-bar:nth-child(5) { animation-delay: 0.6s; height: 80%; }
    @keyframes wave {
        0% { transform: scaleY(0.3); opacity: 0.4; }
        100% { transform: scaleY(1.0); opacity: 1; }
    }

    /* =========================================================================
       9. Responsive Tables
       ========================================================================= */
    .table-responsive-wrapper {
        width: 100%;
        overflow-x: auto;
        -webkit-overflow-scrolling: touch;
        border-radius: 10px;
        margin-top: 0.75rem;
        border: 1px solid rgba(36, 200, 255, 0.18);
        background-color: #0D1B30;
    }
    .custom-table {
        width: 100%;
        min-width: 650px;
        border-collapse: separate;
        border-spacing: 0;
    }
    .custom-table th {
        background-color: #071426;
        color: #9AAEC9;
        font-size: 0.78rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        padding: 12px 14px;
        border-bottom: 1px solid rgba(36, 200, 255, 0.2);
        text-align: left;
        white-space: nowrap;
    }
    .custom-table td {
        background-color: #0D1B30;
        color: #F4F7FF;
        font-size: 0.86rem;
        padding: 12px 14px;
        border-bottom: 1px solid rgba(255, 255, 255, 0.05);
    }
    .custom-table tr:last-child td {
        border-bottom: none;
    }

    /* =========================================================================
       10. Highlight Banners & Hero Cards
       ========================================================================= */
    .payable-hero-card {
        background: linear-gradient(135deg, rgba(21, 217, 155, 0.15) 0%, rgba(13, 27, 48, 0.85) 100%);
        border: 1px solid rgba(21, 217, 155, 0.5);
        border-radius: 12px;
        padding: 1.25rem 1.5rem;
        margin-top: 1rem;
        box-shadow: 0 0 24px rgba(21, 217, 155, 0.15);
    }
    .payable-hero-val {
        font-size: 2.2rem;
        font-weight: 800;
        color: #15D99B;
        font-family: 'JetBrains Mono', monospace;
        letter-spacing: -0.02em;
    }

    /* Status alert banner */
    .status-banner {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 12px 18px;
        border-radius: 10px;
        margin-top: 1rem;
        font-size: 0.9rem;
        font-weight: 500;
    }
    .status-banner-success {
        background: rgba(21, 217, 155, 0.12);
        border: 1px solid rgba(21, 217, 155, 0.4);
        color: #15D99B;
    }
    .status-banner-warning {
        background: rgba(246, 185, 75, 0.12);
        border: 1px solid rgba(246, 185, 75, 0.4);
        color: #F6B94B;
    }
    .status-banner-error {
        background: rgba(255, 93, 112, 0.12);
        border: 1px solid rgba(255, 93, 112, 0.4);
        color: #FF5D70;
    }

    /* Navigation footer controls */
    .nav-controls-container {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-top: 2rem;
        padding-top: 1rem;
        border-top: 1px solid rgba(255, 255, 255, 0.06);
    }

    /* =========================================================================
       11. Responsive Breakpoints (Laptop, Tablet, Mobile)
       ========================================================================= */
    /* Laptop / Small Desktop (<= 1200px) */
    @media (max-width: 1200px) {
        .metric-card-grid {
            grid-template-columns: repeat(2, 1fr);
        }
    }

    /* Tablet (<= 992px) */
    @media (max-width: 992px) {
        [data-testid="stMainBlockContainer"] {
            padding-left: 1.25rem !important;
            padding-right: 1.25rem !important;
        }
        .app-header {
            padding: 0.75rem 1rem;
        }
        .app-header-title {
            font-size: 1.1rem;
        }
        .page-title-banner {
            padding: 1rem 1.25rem;
        }
        .page-title-text {
            font-size: 1.2rem;
        }
        .metric-box-value {
            font-size: 1.4rem;
        }
    }

    /* Mobile (<= 768px) */
    @media (max-width: 768px) {
        [data-testid="stMainBlockContainer"] {
            padding-left: 0.75rem !important;
            padding-right: 0.75rem !important;
        }
        .app-header {
            flex-direction: column;
            align-items: flex-start;
            gap: 10px;
        }
        .app-header-right {
            width: 100%;
            justify-content: flex-start;
        }
        .page-subtitle-text {
            margin-left: 0;
            margin-top: 6px;
        }
        .metric-card-grid {
            grid-template-columns: 1fr;
        }
        .payable-hero-val {
            font-size: 1.75rem;
        }
        /* Allow columns to stack vertically on small mobile screens */
        [data-testid="stHorizontalBlock"] {
            flex-wrap: wrap !important;
            gap: 1rem !important;
        }
        [data-testid="column"] {
            flex: 1 1 100% !important;
            min-width: 100% !important;
        }
    }
    /* =========================================================================
       13. Floating Conversational AI Insurance Surveyor Chatbot
       ========================================================================= */
    /* Floating Launcher Button */
    .st-key-surveyor_launcher_btn,
    .st-key-surveyor_chat_launcher {
        position: fixed !important;
        bottom: 28px !important;
        right: 28px !important;
        z-index: 999999 !important;
        width: 64px !important;
        height: 64px !important;
    }
    .st-key-surveyor_launcher_btn button,
    .st-key-surveyor_chat_launcher button {
        width: 64px !important;
        height: 64px !important;
        min-width: 64px !important;
        min-height: 64px !important;
        border-radius: 50% !important;
        background: linear-gradient(135deg, #1677FF 0%, #8B3DFF 100%) !important;
        border: 2px solid rgba(36, 200, 255, 0.6) !important;
        box-shadow: 0 8px 25px rgba(22, 119, 255, 0.55), 0 0 25px rgba(139, 61, 255, 0.45) !important;
        color: #FFFFFF !important;
        font-size: 1.7rem !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        padding: 0 !important;
        cursor: pointer !important;
        transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1) !important;
    }
    .st-key-surveyor_launcher_btn button:hover,
    .st-key-surveyor_chat_launcher button:hover {
        transform: scale(1.1) translateY(-3px) !important;
        box-shadow: 0 12px 35px rgba(22, 119, 255, 0.75), 0 0 35px rgba(36, 200, 255, 0.7) !important;
        border-color: #24C8FF !important;
    }

    /* Floating Chat Window Overlay */
    .st-key-surveyor_chat_window {
        position: fixed !important;
        bottom: 24px !important;
        right: 28px !important;
        width: 440px !important;
        max-width: calc(100vw - 32px) !important;
        height: 620px !important;
        max-height: calc(100vh - 45px) !important;
        z-index: 1000000 !important;
        background: #0D1B30 !important;
        border: 1px solid rgba(36, 200, 255, 0.4) !important;
        border-radius: 16px !important;
        box-shadow: 0 20px 50px rgba(0, 0, 0, 0.85), 0 0 30px rgba(36, 200, 255, 0.25) !important;
        display: flex !important;
        flex-direction: column !important;
        overflow: hidden !important;
        animation: surveyorSlideIn 0.25s cubic-bezier(0.16, 1, 0.3, 1) !important;
    }
    @keyframes surveyorSlideIn {
        from {
            opacity: 0;
            transform: translateY(20px) scale(0.96);
        }
        to {
            opacity: 1;
            transform: translateY(0) scale(1);
        }
    }

    /* Header styling */
    .surveyor-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 12px 16px;
        background: linear-gradient(180deg, #071426 0%, #0A1B33 100%);
        border-bottom: 1px solid rgba(36, 200, 255, 0.18);
    }
    .surveyor-header-left {
        display: flex;
        align-items: center;
        gap: 10px;
    }
    .surveyor-avatar {
        width: 32px;
        height: 32px;
        border-radius: 50%;
        background: linear-gradient(135deg, #1677FF 0%, #8B3DFF 100%);
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1rem;
        box-shadow: 0 0 10px rgba(36, 200, 255, 0.4);
    }
    .surveyor-title-text {
        font-size: 0.92rem;
        font-weight: 700;
        color: #F4F7FF;
        letter-spacing: -0.01em;
        line-height: 1.2;
    }
    .surveyor-status-indicator {
        font-size: 0.72rem;
        color: #15D99B;
        display: flex;
        align-items: center;
        gap: 4px;
        font-weight: 500;
    }
    .surveyor-ctrl-btn button {
        background: transparent !important;
        border: none !important;
        color: #9AAEC9 !important;
        font-size: 0.95rem !important;
        padding: 2px 6px !important;
        min-height: 28px !important;
        height: 28px !important;
        border-radius: 6px !important;
        transition: all 0.2s ease !important;
    }
    .surveyor-ctrl-btn button:hover {
        background: rgba(255, 255, 255, 0.08) !important;
        color: #F4F7FF !important;
    }
    .surveyor-close-btn button:hover {
        background: rgba(255, 93, 112, 0.15) !important;
        color: #FF5D70 !important;
    }

    /* Message Bubbles */
    .surveyor-msg-wrap {
        display: flex;
        margin-bottom: 10px;
        width: 100%;
    }
    .surveyor-msg-wrap.user {
        justify-content: flex-end;
    }
    .surveyor-msg-wrap.assistant {
        justify-content: flex-start;
    }
    .surveyor-bubble-user {
        background: linear-gradient(135deg, #1677FF 0%, #24C8FF 100%);
        color: #FFFFFF;
        padding: 9px 13px;
        border-radius: 14px 14px 2px 14px;
        font-size: 0.82rem;
        line-height: 1.45;
        max-width: 84%;
        box-shadow: 0 4px 12px rgba(22, 119, 255, 0.25);
        word-break: break-word;
    }
    .surveyor-bubble-ai {
        background: #0B1728;
        border: 1px solid rgba(36, 200, 255, 0.2);
        border-left: 3px solid #24C8FF;
        color: #E2EEFF;
        padding: 10px 13px;
        border-radius: 14px 14px 14px 2px;
        font-size: 0.81rem;
        line-height: 1.48;
        max-width: 90%;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.35);
        word-break: break-word;
    }
    .surveyor-bubble-ai strong {
        color: #24C8FF;
    }
    .surveyor-bubble-ai em {
        color: #BDE4FF;
    }
    .surveyor-bubble-ai p {
        margin: 0 0 8px 0;
    }
    .surveyor-bubble-ai p:last-child {
        margin-bottom: 0;
    }
    .surveyor-bubble-ai h1, 
    .surveyor-bubble-ai h2, 
    .surveyor-bubble-ai h3, 
    .surveyor-bubble-ai h4 {
        color: #24C8FF;
        margin-top: 8px;
        margin-bottom: 6px;
        font-size: 0.88rem;
        font-weight: 700;
        line-height: 1.35;
    }
    .surveyor-bubble-ai ul, 
    .surveyor-bubble-ai ol {
        margin: 6px 0 8px 0;
        padding-left: 20px;
    }
    .surveyor-bubble-ai li {
        margin-bottom: 4px;
        line-height: 1.45;
    }
    .surveyor-bubble-ai hr {
        border: none;
        border-top: 1px solid rgba(36, 200, 255, 0.2);
        margin: 8px 0;
    }
    .surveyor-cite-pill {
        color: #24C8FF !important;
        font-weight: 700 !important;
        background: rgba(36, 200, 255, 0.14) !important;
        padding: 1px 6px !important;
        border-radius: 4px !important;
        font-size: 0.74rem !important;
        border: 1px solid rgba(36, 200, 255, 0.28) !important;
        display: inline-block !important;
        vertical-align: middle !important;
    }

    /* Scrollable Responsive Table Wrapper for Chatbot */
    .surveyor-table-wrap {
        width: 100%;
        overflow-x: auto;
        margin: 10px 0;
        border-radius: 8px;
        border: 1px solid rgba(36, 200, 255, 0.25);
        background: #071426;
        -webkit-overflow-scrolling: touch;
    }
    .surveyor-table-wrap::-webkit-scrollbar {
        height: 6px;
    }
    .surveyor-table-wrap::-webkit-scrollbar-track {
        background: #0B1728;
    }
    .surveyor-table-wrap::-webkit-scrollbar-thumb {
        background: rgba(36, 200, 255, 0.35);
        border-radius: 3px;
    }
    .surveyor-table-wrap::-webkit-scrollbar-thumb:hover {
        background: rgba(36, 200, 255, 0.6);
    }

    /* Modern Table Styling */
    .surveyor-bubble-ai table {
        width: 100%;
        min-width: 320px;
        border-collapse: collapse;
        font-size: 0.76rem;
        line-height: 1.4;
        color: #E2EEFF;
        margin: 0;
    }
    .surveyor-bubble-ai th {
        background: linear-gradient(135deg, rgba(22, 119, 255, 0.25) 0%, rgba(139, 61, 255, 0.25) 100%);
        color: #24C8FF;
        font-weight: 700;
        padding: 8px 10px;
        border-bottom: 2px solid rgba(36, 200, 255, 0.35);
        border-right: 1px solid rgba(36, 200, 255, 0.15);
        text-align: left;
        font-size: 0.76rem;
        white-space: nowrap;
    }
    .surveyor-bubble-ai td {
        padding: 7px 10px;
        border-bottom: 1px solid rgba(36, 200, 255, 0.12);
        border-right: 1px solid rgba(36, 200, 255, 0.08);
        vertical-align: top;
        font-size: 0.75rem;
    }
    .surveyor-bubble-ai tr:last-child td {
        border-bottom: none;
    }
    .surveyor-bubble-ai td:last-child, 
    .surveyor-bubble-ai th:last-child {
        border-right: none;
    }
    .surveyor-bubble-ai tr:nth-child(even) td {
        background: rgba(255, 255, 255, 0.02);
    }
    .surveyor-bubble-ai tr:hover td {
        background: rgba(36, 200, 255, 0.06);
    }

    /* Suggested Question Pills */
    .surveyor-pill-title {
        font-size: 0.74rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #24C8FF;
        margin-top: 6px;
        margin-bottom: 6px;
        display: flex;
        align-items: center;
        gap: 5px;
    }
    .surveyor-pill-btn button {
        background: rgba(36, 200, 255, 0.07) !important;
        border: 1px solid rgba(36, 200, 255, 0.25) !important;
        color: #BDE4FF !important;
        font-size: 0.76rem !important;
        font-weight: 500 !important;
        padding: 6px 10px !important;
        border-radius: 10px !important;
        text-align: left !important;
        justify-content: flex-start !important;
        width: 100% !important;
        white-space: normal !important;
        word-break: break-word !important;
        line-height: 1.35 !important;
        transition: all 0.2s ease !important;
    }
    .surveyor-pill-btn button:hover {
        background: rgba(36, 200, 255, 0.18) !important;
        border-color: #24C8FF !important;
        color: #FFFFFF !important;
        transform: translateX(3px) !important;
        box-shadow: 0 2px 8px rgba(36, 200, 255, 0.25) !important;
    }

    /* Input Form Area */
    .surveyor-input-form {
        background: #071426;
        border-top: 1px solid rgba(36, 200, 255, 0.18);
        padding: 8px 12px;
    }
    .surveyor-input-form .stTextInput input {
        background: #0D1B30 !important;
        border: 1px solid rgba(36, 200, 255, 0.25) !important;
        border-radius: 20px !important;
        color: #F4F7FF !important;
        font-size: 0.81rem !important;
        padding: 6px 14px !important;
    }
    .surveyor-input-form .stTextInput input:focus {
        border-color: #24C8FF !important;
        box-shadow: 0 0 10px rgba(36, 200, 255, 0.3) !important;
    }
    .surveyor-send-btn button {
        background: linear-gradient(135deg, #1677FF 0%, #8B3DFF 100%) !important;
        border: none !important;
        color: #FFFFFF !important;
        border-radius: 20px !important;
        font-size: 0.95rem !important;
        font-weight: 700 !important;
        height: 38px !important;
        min-height: 38px !important;
        transition: all 0.2s ease !important;
    }
    .surveyor-send-btn button:hover {
        transform: scale(1.05) !important;
        box-shadow: 0 4px 12px rgba(22, 119, 255, 0.4) !important;
    }

    @media (max-width: 600px) {
        .st-key-surveyor_chat_window {
            right: 8px !important;
            bottom: 8px !important;
            width: calc(100vw - 16px) !important;
            height: calc(100vh - 20px) !important;
            max-height: calc(100vh - 20px) !important;
            border-radius: 12px !important;
        }
        .st-key-surveyor_chat_launcher {
            right: 14px !important;
            bottom: 14px !important;
        }
    }
    </style>
    """
