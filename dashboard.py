
import streamlit as st
import requests
import json
import plotly.express as px
import html

from io import BytesIO
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable,
    KeepTogether
)

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AI Marketing Intelligence",
    page_icon="📊",
    layout="wide"
)

API_URL = "http://127.0.0.1:8000/analyze"


# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>
.stApp {
    background: #0b1120;
    color: #f1f5f9;
}

.block-container {
    padding-top: 2rem;
    max-width: 1400px;
}

h1, h2, h3 {
    color: #f8fafc !important;
}

.kpi-card {
    background: #172033;
    border: 1px solid #29364d;
    padding: 22px;
    border-radius: 12px;
    text-align: center;
}

.kpi-card h3 {
    color: #94a3b8 !important;
    font-size: 16px;
}

.kpi-card h2 {
    color: #38bdf8 !important;
    font-size: 32px;
}

.sidebar-title {
    color: #38bdf8;
    font-size: 25px;
    font-weight: bold;
}

.recommendation-card {
    background: #172033;
    border: 1px solid #29364d;
    border-radius: 12px;
    padding: 20px;
    margin-bottom: 16px;
}

.recommendation-card h3 {
    color: #f8fafc !important;
}

.priority-high {
    color: #f87171;
    font-weight: bold;
}

.priority-medium {
    color: #fbbf24;
    font-weight: bold;
}

.priority-low {
    color: #4ade80;
    font-weight: bold;
}

.stButton button {
    background: #2563eb;
    color: white;
    border-radius: 8px;
    border: none;
    font-weight: bold;
}

.stDownloadButton button {
    background: #16a34a;
    color: white;
    border-radius: 8px;
    font-weight: bold;
}
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "analysis_data" not in st.session_state:
    st.session_state.analysis_data = None

if "website_url" not in st.session_state:
    st.session_state.website_url = ""


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def find_value(data, possible_keys, default=None):
    """Find a value recursively using possible dictionary keys."""

    if isinstance(data, dict):

        for key in possible_keys:
            if key in data and data[key] is not None:
                return data[key]

        for value in data.values():
            result = find_value(value, possible_keys, None)

            if result is not None:
                return result

    elif isinstance(data, list):

        for item in data:
            result = find_value(item, possible_keys, None)

            if result is not None:
                return result

    return default



def get_checks(data):
    """Extract SEO audit checks from API response."""

    result = find_value(
        data,
        [
            "audit_results",
            "seo_checks",
            "checks",
            "audit",
            "results",
            "details"
        ],
        []
    )

    if isinstance(result, dict):

        checks = []

        for key, value in result.items():

            if isinstance(value, dict):

                check = {
                    "check": key,
                    **value
                }

            else:

                check = {
                    "check": key,
                    "result": value
                }

            checks.append(check)

        return checks

    if isinstance(result, list):
        return result

    return []


def get_recommendations(data):
    """
    Extract structured Gemini recommendations.
    Also supports older text-based recommendations.
    """

    result = find_value(
        data,
        [
            "recommendations",
            "ai_recommendations",
            "suggestions",
            "improvements"
        ],
        []
    )

    # Handle Gemini error response.
    if isinstance(result, dict):

        if result.get("error"):
            return []

        result = result.get("recommendations", [])

    # Handle JSON stored as a string.
    if isinstance(result, str):

        try:
            parsed = json.loads(result)

            if isinstance(parsed, dict):
                if parsed.get("error"):
                    return []

                result = parsed.get("recommendations", [])

        except json.JSONDecodeError:
            # Backward compatibility with old text output.
            return [result] if result.strip() else []

    if isinstance(result, list):
        return result

    return []


def get_recommendation_error(data):
    """Find a recommendation error returned by Gemini."""

    result = find_value(
        data,
        ["recommendations", "ai_recommendations"],
        None
    )

    if isinstance(result, dict):
        return result.get("error")

    return None



def check_passed(check):
    """Identify whether an SEO check passed."""

    if isinstance(check, dict):

        for key in ["passed", "success", "is_passed"]:

            if key in check:
                return bool(check[key])

        status = check.get("status")

        if isinstance(status, str):

            return status.strip().lower() in [
                "pass",
                "passed",
                "success",
                "successful",
                "true",
                "ok"
            ]

        result = check.get("result")

        if isinstance(result, bool):
            return result

    return None


def get_check_name(check, index):

    if isinstance(check, dict):
        return str(
            check.get("check")
            or check.get("name")
            or check.get("title")
            or check.get("test")
            or f"SEO Check {index + 1}"
        )

    return str(check)


def get_check_description(check):

    if isinstance(check, dict):
        return str(
            check.get("message")
            or check.get("description")
            or check.get("details")
            or check.get("result")
            or ""
        )

    return ""


def get_seo_metrics(data):
    """Extract SEO score and check counts."""

    score = find_value(
        data,
        ["seo_score", "score", "overall_score", "total_score"]
    )

    passed = find_value(
        data,
        ["passed_checks", "successful_checks"]
    )

    failed = find_value(
        data,
        ["failed_checks", "unsuccessful_checks"]
    )

    checks = get_checks(data)

    # Use actual audit results when available.
    if checks:

        statuses = [check_passed(c) for c in checks]
        known = [status for status in statuses if status is not None]

        if known:
            passed = sum(known)
            failed = len(known) - passed

    try:
        passed = int(passed) if passed is not None else 0
    except (ValueError, TypeError):
        passed = 0

    try:
        failed = int(failed) if failed is not None else 0
    except (ValueError, TypeError):
        failed = 0

    try:
        score = float(score) if score is not None else None
    except (ValueError, TypeError):
        score = None

    if score is None and passed + failed > 0:
        score = round((passed / (passed + failed)) * 100)

    return score, passed, failed


def clean_text(value):
    """Convert values into safe display text."""

    if value is None:
        return ""

    if isinstance(value, (dict, list)):
        value = json.dumps(value, ensure_ascii=False)

    return str(value)


def get_priority(priority):
    """Normalize priority labels."""

    priority = str(priority or "LOW").upper().strip()

    if priority not in ["HIGH", "MEDIUM", "LOW"]:
        return "LOW"

    return priority


# --------------------------------------------------
# PDF REPORT GENERATION
# --------------------------------------------------

def generate_pdf(data, website_url):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=20 * mm,
        bottomMargin=22 * mm
    )

    styles = getSampleStyleSheet()

    styles.add(
        ParagraphStyle(
            name="ReportTitle",
            parent=styles["Title"],
            fontSize=22,
            textColor=colors.HexColor("#1d4ed8"),
            alignment=TA_CENTER,
            spaceAfter=12
        )
    )

    styles.add(
        ParagraphStyle(
            name="SectionHeading",
            parent=styles["Heading2"],
            fontSize=14,
            textColor=colors.HexColor("#1d4ed8"),
            spaceBefore=12,
            spaceAfter=8
        )
    )

    styles.add(
        ParagraphStyle(
            name="ReportBody",
            parent=styles["BodyText"],
            fontSize=9,
            leading=13
        )
    )

    styles.add(
        ParagraphStyle(
            name="SmallText",
            parent=styles["BodyText"],
            fontSize=8,
            leading=11
        )
    )

    elements = []

    score, passed, failed = get_seo_metrics(data)
    checks = get_checks(data)
    recommendations = get_recommendations(data)

    # REPORT HEADER

    elements.append(
        Paragraph(
            "AI Marketing Intelligence Assistant",
            styles["ReportTitle"]
        )
    )

    elements.append(
        Paragraph(
            "Professional SEO Analysis Report",
            styles["Heading2"]
        )
    )

    elements.append(Spacer(1, 10))

    elements.append(
        Paragraph(
            f"<b>Website:</b> {html.escape(website_url)}",
            styles["ReportBody"]
        )
    )

    elements.append(
        Paragraph(
            f"<b>Analysis Date:</b> "
            f"{datetime.now().strftime('%d %B %Y, %I:%M %p')}",
            styles["ReportBody"]
        )
    )

    elements.append(Spacer(1, 15))
    elements.append(HRFlowable(width="100%", thickness=1))

    # SEO SUMMARY

    elements.append(
        Paragraph("SEO Report Summary", styles["SectionHeading"])
    )

    score_display = (
        f"{score:g}/100" if score is not None else "Not available"
    )

    summary_data = [
        ["SEO Score", "Passed Checks", "Failed Checks"],
        [score_display, str(passed), str(failed)]
    ]

    summary_table = Table(
        summary_data,
        colWidths=[55 * mm, 55 * mm, 55 * mm]
    )

    summary_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#1e40af")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("BACKGROUND", (0, 1), (-1, 1),
             colors.HexColor("#eff6ff")),
            ("TEXTCOLOR", (0, 1), (-1, 1),
             colors.HexColor("#172554")),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 10),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
            ("TOPPADDING", (0, 0), (-1, -1), 12),
            ("GRID", (0, 0), (-1, -1), 0.5,
             colors.HexColor("#cbd5e1"))
        ])
    )

    elements.append(summary_table)
    elements.append(Spacer(1, 15))

    # SEO AUDIT DETAILS

    elements.append(
        Paragraph("Detailed SEO Audit", styles["SectionHeading"])
    )

    if checks:

        audit_data = [
            ["SEO Check", "Status", "Details"]
        ]

        for index, check in enumerate(checks):

            name = get_check_name(check, index)
            description = get_check_description(check)
            status = check_passed(check)

            if status is True:
                status_text = "PASS"
            elif status is False:
                status_text = "FAIL"
            else:
                status_text = "Not specified"

            audit_data.append([
                Paragraph(
                    html.escape(name),
                    styles["SmallText"]
                ),
                status_text,
                Paragraph(
                    html.escape(description),
                    styles["SmallText"]
                )
            ])

        audit_table = Table(
            audit_data,
            colWidths=[48 * mm, 25 * mm, 92 * mm],
            repeatRows=1
        )

        audit_table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0),
                 colors.HexColor("#1e40af")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.5,
                 colors.HexColor("#cbd5e1")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1),
                 [colors.white, colors.HexColor("#eff6ff")]),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7)
            ])
        )

        elements.append(audit_table)

    else:

        elements.append(
            Paragraph(
                "No detailed audit checks were returned by the API.",
                styles["ReportBody"]
            )
        )

    elements.append(Spacer(1, 15))

    # GEMINI AI RECOMMENDATIONS

    elements.append(
        Paragraph(
            "AI-Powered SEO Recommendations",
            styles["SectionHeading"]
        )
    )

    if recommendations:

        for index, recommendation in enumerate(recommendations, 1):

            if isinstance(recommendation, dict):

                issue = html.escape(
                    clean_text(recommendation.get("issue"))
                )

                priority = get_priority(
                    recommendation.get("priority")
                )

                reason = html.escape(
                    clean_text(recommendation.get("reason"))
                )

                solution = html.escape(
                    clean_text(recommendation.get("solution"))
                )

                impact = html.escape(
                    clean_text(recommendation.get("expected_impact"))
                )

                story = [
                    Paragraph(
                        f"<b>{index}. {issue}</b>",
                        styles["ReportBody"]
                    ),
                    Paragraph(
                        f"<b>Priority:</b> {priority}",
                        styles["ReportBody"]
                    ),
                    Paragraph(
                        f"<b>Why it matters:</b> {reason}",
                        styles["ReportBody"]
                    ),
                    Paragraph(
                        f"<b>Solution:</b> {solution}",
                        styles["ReportBody"]
                    ),
                    Paragraph(
                        f"<b>Expected impact:</b> {impact}",
                        styles["ReportBody"]
                    )
                ]

                steps = recommendation.get("action_steps", [])

                if isinstance(steps, list) and steps:

                    story.append(
                        Paragraph(
                            "<b>Action steps:</b>",
                            styles["ReportBody"]
                        )
                    )

                    for step_number, step in enumerate(steps, 1):

                        story.append(
                            Paragraph(
                                f"{step_number}. "
                                f"{html.escape(clean_text(step))}",
                                styles["SmallText"]
                            )
                        )

                elements.append(KeepTogether(story))
                elements.append(Spacer(1, 12))

            else:

                elements.append(
                    Paragraph(
                        f"{index}. "
                        f"{html.escape(clean_text(recommendation))}",
                        styles["ReportBody"]
                    )
                )

                elements.append(Spacer(1, 7))

    else:

        elements.append(
            Paragraph(
                "No structured AI recommendations were returned. "
                "Please check the backend Gemini integration.",
                styles["ReportBody"]
            )
        )

    elements.append(Spacer(1, 15))
    elements.append(HRFlowable(width="100%", thickness=1))

    elements.append(
        Paragraph(
            "Generated by AI Marketing Intelligence Assistant | "
            "Version 1.0.0",
            styles["SmallText"]
        )
    )

    # PAGE FOOTER

    def add_footer(canvas, doc):

        canvas.saveState()

        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#64748b"))

        canvas.drawString(
            18 * mm,
            12 * mm,
            "AI Marketing Intelligence Assistant"
        )

        canvas.drawRightString(
            A4[0] - 18 * mm,
            12 * mm,
            f"Page {doc.page}"
        )

        canvas.restoreState()

    document.build(
        elements,
        onFirstPage=add_footer,
        onLaterPages=add_footer
    )

    buffer.seek(0)

    return buffer.getvalue()


# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

with st.sidebar:

    st.markdown(
        '<div class="sidebar-title">📊 Marketing AI</div>',
        unsafe_allow_html=True
    )

    st.write("Intelligence Platform")

    st.divider()

    page = st.radio(
        "Navigation",
        [
            "Dashboard Overview",
            "SEO Audit",
            "AI Recommendations",
            "Reports"
        ]
    )

    st.divider()

    st.caption("AI Marketing Intelligence Assistant")
    st.caption("Version 1.0.0")


# --------------------------------------------------
# DASHBOARD OVERVIEW
# --------------------------------------------------

if page == "Dashboard Overview":

    st.title("📊 AI Marketing Intelligence Assistant")

    st.write(
        "Your intelligent platform for SEO auditing "
        "and AI-powered marketing insights."
    )

    st.divider()

    st.subheader("🌐 Analyze Your Website")

    website_url = st.text_input(
        "Enter Website URL",
        placeholder="https://example.com",
        value=st.session_state.website_url
    )

    if st.button(
        "🚀 Analyze Website",
        use_container_width=True
    ):

        if not website_url.strip():

            st.warning("Please enter a website URL.")

        else:

            if not website_url.startswith(("http://", "https://")):
                website_url = "https://" + website_url

            with st.spinner(
                "Analyzing website with AI..."
            ):

                try:

                    response = requests.post(
                        API_URL,
                        json={"url": website_url},
                        timeout=120
                    )

                    response.raise_for_status()

                    result = response.json()

                    st.session_state.analysis_data = result
                    st.session_state.website_url = website_url

                    st.success(
                        "SEO Analysis Completed Successfully!"
                    )

                except requests.exceptions.RequestException as error:

                    st.error(
                        f"API connection error: {error}"
                    )

                except ValueError:

                    st.error(
                        "The API returned an invalid JSON response."
                    )

    data = st.session_state.analysis_data

    if data:

        score, passed, failed = get_seo_metrics(data)

        st.divider()
        st.subheader("SEO Analytics")

        col1, col2, col3 = st.columns(3)

        with col1:

            st.metric(
                "SEO Score",
                f"{score:g}/100" if score is not None else "N/A"
            )

        with col2:
            st.metric("Passed Checks", passed)

        with col3:
            st.metric("Failed Checks", failed)

        if passed + failed > 0:

            chart_data = {
                "Status": ["Passed", "Failed"],
                "Count": [passed, failed]
            }

            fig = px.pie(
                chart_data,
                names="Status",
                values="Count",
                hole=0.65,
                title="SEO Audit Performance",
                color="Status",
                color_discrete_map={
                    "Passed": "#22c55e",
                    "Failed": "#ef4444"
                }
            )

            fig.update_layout(
                paper_bgcolor="#0b1120",
                plot_bgcolor="#0b1120",
                font_color="white"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        st.info(
            "Your analysis is saved for this Streamlit session. "
            "Use the sidebar to view the other pages."
        )



# --------------------------------------------------
# SEO AUDIT PAGE
# --------------------------------------------------

elif page == "SEO Audit":

    st.title("🔍 SEO Audit")

    data = st.session_state.analysis_data

    if data:

        checks = get_checks(data)

        if checks:

            for index, check in enumerate(checks):

                name = get_check_name(check, index)
                description = get_check_description(check)
                status = check_passed(check)

                # Display Title and Meta Description details
                normalized_name = name.lower().replace(" ", "_")

                if normalized_name in ["title", "meta_description"]:

                    st.subheader(
                        "Title Tag Analysis"
                        if normalized_name == "title"
                        else "Meta Description Analysis"
                    )

                    # Extract actual values
                    value = check.get("value", "")
                    length = check.get("length", len(str(value)))

                    st.write("**Extracted Value:**")

                    if value:
                        st.info(value)
                    else:
                        st.warning("Missing")

                    col1, col2 = st.columns(2)

                    with col1:
                        st.metric("Character Count", length)

                    with col2:
                        if status is True:
                            st.success("PASS")
                        else:
                            st.error("FAIL")

                    st.divider()

                else:

                    # Display remaining SEO checks
                    if status is True:
                        st.success(f"✅ PASS: {name}")

                    elif status is False:
                        st.error(f"❌ FAIL: {name}")

                    else:
                        st.info(f"ℹ️ {name}")

                    if description:
                        st.write(description)

                    st.divider()

        else:

            st.warning(
                "No detailed SEO audit checks were returned."
            )

    else:

        st.warning(
            "Please analyze a website from Dashboard Overview first."
        )


# --------------------------------------------------
# AI RECOMMENDATIONS PAGE
# --------------------------------------------------

elif page == "AI Recommendations":

    st.title("🤖 AI-Powered SEO Recommendations")

    st.write(
        "Actionable SEO improvement suggestions generated "
        "using Google Gemini."
    )

    data = st.session_state.analysis_data

    if data:

        recommendations = get_recommendations(data)

        recommendation_error = get_recommendation_error(data)

        if recommendation_error:

            st.error(
                f"Gemini recommendation error: {recommendation_error}"
            )

        elif recommendations:

            # Priority summary

            structured = [
                item for item in recommendations
                if isinstance(item, dict)
            ]

            high_count = sum(
                1 for item in structured
                if get_priority(item.get("priority")) == "HIGH"
            )

            medium_count = sum(
                1 for item in structured
                if get_priority(item.get("priority")) == "MEDIUM"
            )

            low_count = sum(
                1 for item in structured
                if get_priority(item.get("priority")) == "LOW"
            )

            if structured:

                st.subheader("Recommendation Overview")

                col1, col2, col3 = st.columns(3)

                col1.metric("High Priority", high_count)
                col2.metric("Medium Priority", medium_count)
                col3.metric("Low Priority", low_count)

                st.divider()

            # Display recommendation cards

            for index, recommendation in enumerate(
                recommendations, 1
            ):

                if isinstance(recommendation, dict):

                    issue = clean_text(
                        recommendation.get("issue")
                        or f"SEO Recommendation {index}"
                    )

                    priority = get_priority(
                        recommendation.get("priority")
                    )

                    reason = clean_text(
                        recommendation.get("reason")
                    )

                    solution = clean_text(
                        recommendation.get("solution")
                    )

                    impact = clean_text(
                        recommendation.get("expected_impact")
                    )

                    action_steps = recommendation.get(
                        "action_steps", []
                    )

                    with st.container(border=True):

                        st.markdown(f"### {index}. {issue}")

                        if priority == "HIGH":
                            st.error("🔴 HIGH PRIORITY")

                        elif priority == "MEDIUM":
                            st.warning("🟡 MEDIUM PRIORITY")

                        else:
                            st.success("🟢 LOW PRIORITY")

                        if reason:

                            st.markdown("**Why this matters**")
                            st.write(reason)

                        if solution:

                            st.markdown("**Recommended solution**")
                            st.write(solution)

                        if impact:

                            st.markdown("**Expected impact**")
                            st.info(impact)

                        if isinstance(action_steps, list) and action_steps:

                            with st.expander(
                                "View implementation steps",
                                expanded=True
                            ):

                                for step_number, step in enumerate(
                                    action_steps, 1
                                ):

                                    st.write(
                                        f"{step_number}. {clean_text(step)}"
                                    )

                else:

                    # Support older text-based recommendations.

                    with st.container(border=True):

                        st.markdown(f"### Recommendation {index}")
                        st.write(clean_text(recommendation))

        else:

            st.warning(
                "No AI recommendations were found in the API response."
            )

            st.info(
                "The FastAPI /analyze endpoint must include the "
                "recommendations returned by generate_recommendations()."
            )

    else:

        st.warning(
            "Please analyze a website from Dashboard Overview first."
        )


# --------------------------------------------------
# REPORTS PAGE
# --------------------------------------------------

elif page == "Reports":

    st.title("📥 SEO Reports")

    data = st.session_state.analysis_data

    if data:

        website_url = st.session_state.website_url

        score, passed, failed = get_seo_metrics(data)

        st.write(f"**Website:** {website_url}")

        st.divider()

        st.subheader("SEO Report Summary")

        col1, col2, col3 = st.columns(3)

        with col1:

            st.metric(
                "SEO Score",
                f"{score:g}/100" if score is not None else "N/A"
            )

        with col2:
            st.metric("Passed Checks", passed)

        with col3:
            st.metric("Failed Checks", failed)

        st.divider()

        st.subheader("Download Your Report")

        # JSON REPORT DOWNLOAD

        json_report = json.dumps(
            data,
            indent=4,
            ensure_ascii=False,
            default=str
        )

        st.download_button(
            label="📄 Download JSON Report",
            data=json_report,
            file_name="seo_analysis_report.json",
            mime="application/json",
            use_container_width=True
        )

        # PDF REPORT DOWNLOAD

        try:

            pdf_file = generate_pdf(
                data,
                website_url
            )

            st.download_button(
                label="📕 Download PDF SEO Report",
                data=pdf_file,
                file_name="seo_analysis_report.pdf",
                mime="application/pdf",
                use_container_width=True
            )

            st.success(
                "Your PDF SEO report is ready!"
            )

        except Exception as error:

            st.error(
                f"PDF generation error: {error}"
            )

    else:

        st.warning(
            "Please analyze a website from Dashboard Overview "
            "before downloading reports."
        )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "AI Marketing Intelligence Assistant | Version 1.0.0"
)
