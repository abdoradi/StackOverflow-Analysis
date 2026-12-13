"""
Shared chart helpers with a cohesive, modern slate-and-blue palette.
"""

import re
import textwrap

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd


# Curated accessible palette
COLORS = [
    "#2563EB",  # Royal Blue
    "#0D9488",  # Teal
    "#6366F1",  # Indigo
    "#F59E0B",  # Amber
    "#E11D48",  # Rose
    "#8B5CF6",  # Violet
    "#0284C7",  # Sky
    "#10B981",  # Emerald
    "#64748B",  # Slate
]

PRIMARY   = "#2563EB"
SECONDARY = "#0D9488"
ACCENT    = "#F59E0B"
DANGER    = "#E11D48"
MUTED     = "#64748B"


def style_fig(fig: go.Figure, title: str = "", height: int = 380) -> go.Figure:
    """Apply consistent typography, gridlines, and light-card styling to any Plotly figure."""
    fig.update_layout(
        title=dict(
            text=title,
            font=dict(size=14, color="#0F172A", family="Inter, Segoe UI, sans-serif"),
            x=0.01,
            xanchor="left",
        ),
        height=height,
        margin=dict(l=12, r=16, t=48, b=16),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, Segoe UI, sans-serif", size=12, color="#334155"),
        legend=dict(
            bgcolor="rgba(255,255,255,0.85)",
            bordercolor="#E2E8F0",
            borderwidth=1,
            font=dict(size=11, color="#334155"),
        ),
        hoverlabel=dict(
            bgcolor="#0F172A",
            font_size=12,
            font_color="#FFFFFF",
            bordercolor="#0F172A",
        ),
    )
    fig.update_xaxes(
        showgrid=True,
        gridcolor="#F1F5F9",
        zeroline=False,
        linecolor="#E2E8F0",
        tickfont=dict(color="#475569"),
        title_font=dict(color="#334155", size=12),
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor="#F1F5F9",
        zeroline=False,
        linecolor="#E2E8F0",
        tickfont=dict(color="#475569"),
        title_font=dict(color="#334155", size=12),
    )
    return fig


def _base_layout(fig, title: str = "", height: int = 380) -> go.Figure:
    """Backward-compatible alias for style_fig."""
    return style_fig(fig, title=title, height=height)


# Short display names for long survey answers (matched case-insensitively on the full answer text).
# Display only: hover tooltips keep the original wording.
SHORT_LABELS = {
    # AI: why avoid / trust / org approach
    "i do not avoid using ai at work or school": "I don't avoid AI",
    "concern over losing job skills or training an ai to replace you": "Fear of AI replacing me",
    "moral or ethical concerns": "Ethical concerns",
    "issues with privacy or security": "Privacy / security",
    "difficulty or lack of training": "Lack of training",
    "i trust it when i can easily verify the output": "Trust if easy to verify",
    "i trust it for many tasks, but not important work decisions": "Trust, not for key decisions",
    "i trust it for low-risk work tasks only": "Trust for low-risk tasks",
    "i do not trust it for most work tasks": "Don't trust for most tasks",
    "i trust it for many tasks, including important work decisions": "Trust even for key decisions",
    "not sure / i do not use ai tools": "Not sure / don't use AI",
    "we use a few approved tools or models": "A few approved tools",
    "we mostly use one approved tool or model": "One approved tool",
    "different teams choose their own tools or models": "Each team picks its own",
    "we are trying multiple tools or models before deciding what to use longer-term": "Trying several tools first",
    "we are not using ai tools or models in a meaningful way": "Not really using AI",
    "we are building internal tools or models": "Building internal tools",
    # AI: tasks (current use / expected growth)
    "generating code in a familiar area": "Code in a familiar area",
    "generating code in an unfamiliar area": "Code in an unfamiliar area",
    "debugging, troubleshooting, or refactoring code": "Debugging & refactoring",
    "answering straightforward technical questions": "Simple technical questions",
    "answering complex or ambiguous technical questions": "Complex technical questions",
    "writing or improving tests": "Writing tests",
    "writing documentation, comments, or knowledge base content": "Writing documentation",
    "understanding or onboarding to a new codebase": "Learning a new codebase",
    "searching, summarizing, or interpreting internal knowledge": "Searching internal knowledge",
    "architecture or technical design exploration": "Architecture & design",
    "analyzing data, logs, metrics, or query results": "Analyzing data & logs",
    "reviewing code, pull requests, or design decisions": "Reviewing code & PRs",
    "finding or fixing security issues": "Fixing security issues",
    "product, ux, or visual design": "Product & UX design",
    "creating or configuring development/test environments": "Setting up dev/test envs",
    "writing tickets, requirements, plans, or project updates": "Tickets & project updates",
    "writing emails, messages, summaries, or other communication": "Emails & messages",
    "deploying, operating, or troubleshooting production systems": "Running production systems",
    "generating visual, audio, or multimedia elements": "Visual & audio content",
    "incorrect or stale internal knowledge": "Stale internal knowledge",
    # Learning & community
    "use online search tools to find general guidance and/or discourse": "Online search",
    "send a message to a human i trust directly": "Message someone I trust",
    "post a message in a group text or private discussion among humans i know": "Ask a private group",
    "post in a public online forum": "Post in a public forum",
    "send a message to a human that i don't know directly": "Message a stranger",
    "the format and content of the information is well-organized and logical": "Well-organized and logical",
    "there are many upvotes/likes/shares/views associated with the content": "Many upvotes / views",
    "the information was referred to me by a human i trust directly": "Referred by someone I trust",
    "i can see user activity associated with the human that posts the information i find": "Poster's activity is visible",
    "the format and content of the information is creative and thought-provoking": "Creative, thought-provoking",
    "i usually find answers without posting": "Find answers without posting",
    "ai tools answer enough of my questions": "AI answers enough",
    "my questions are too specific to my company or context": "Questions too specific",
    "i worry about being judged or criticized": "Fear of being judged",
    "i do not feel confident asking questions publicly": "Not confident asking",
    "i prefer private conversations": "Prefer private chats",
    "nothing prevents me from participating more": "Nothing stops me",
    "communities do not feel welcoming to people like me": "Communities not welcoming",
    "communities feel too advanced or specialized": "Too advanced / specialized",
    "i have privacy, legal, or employer restrictions": "Privacy / legal limits",
    "i do not know where to participate": "Don't know where to join",
    "i am not currently deciding what to learn next": "Not deciding right now",
    "job postings or labor market signals": "Job postings & market",
    "manager or workplace expectations": "Manager expectations",
    "coworkers, classmates, or peers": "Peers & coworkers",
    "online communities or forums": "Online communities",
    "stack overflow / stack exchange": "Stack Overflow / Exchange",
    "stack overflow or stack exchange": "Stack Overflow / Exchange",
    "i read answers, posts, or discussions": "Read answers & posts",
    "i share resources with others": "Share resources",
    "i follow specific creators or experts": "Follow experts",
    "i contribute to open-source projects": "Contribute to open source",
    "i attend events, meetups, or webinars": "Attend events",
    "i participate in private groups or chats": "Private groups & chats",
    "i do not currently participate in communities": "Don't participate",
    "i moderate or help manage a community": "Moderate a community",
    "code repositories or code comments": "Code & code comments",
    "internal chat tools, such as slack or teams": "Internal chat (Slack/Teams)",
    "product, vendor, or api documentation": "Vendor & API docs",
    "project management or ticketing tools": "Tickets & project tools",
    "past decisions or architecture records": "Past decision records",
    "meeting notes or transcripts": "Meeting notes",
    "customer, support, or sales information": "Customer & sales info",
    "ai codegen tools or ai-enabled apps": "AI coding tools",
    "colleague or on-the-job training": "On-the-job training",
    "online courses or certification (includes all media types)": "Online courses",
    "visit less for simple questions": "Visit less, simple questions",
    "visit more for verification (for example, source attribution)": "Visit more to verify",
    "visit so more because ai-generated answers lead you there": "Visit more via AI answers",
    "more than 15 years, or since stack overflow started in 2008": "15+ years (since 2008)",
    # Workplace
    "unclear priorities or requirements": "Unclear priorities",
    "inefficient processes, workflows, or coordination": "Inefficient processes",
    "not enough time, staffing, or resources": "Not enough resources",
    "leadership activity or organizational changes": "Leadership / org changes",
    "nothing has made my job harder in the past 6 months": "Nothing made it harder",
    "unreliable systems, infrastructure, or environments": "Unreliable systems",
    "poor documentation or knowledge sharing": "Poor documentation",
    "lack of support from teammates, managers, or mentors": "Lack of support",
    "lack of access to the right tools or platforms": "Lack of right tools",
    "nothing has made my job easier in the past 6 months": "Nothing made it easier",
    "access to the right tools or platforms": "Right tools",
    "supportive teammates, managers, or mentors": "Supportive people",
    "clear priorities or requirements": "Clear priorities",
    "better processes, workflows, or coordination": "Better processes",
    "enough time, staffing, or resources": "Enough resources",
    "helpful documentation or knowledge sharing": "Good documentation",
    "reliable systems, infrastructure, or environments": "Reliable systems",
    "it services, consulting, systems integration, or managed services": "IT services & consulting",
    "banking/financial services": "Banking & finance",
    "retail, e-commerce, or consumer services": "Retail & e-commerce",
    "engineering services or applied r&d": "Engineering & R&D",
    "media or advertising services": "Media & advertising",
    "utilities, internet, or telecommunications": "Utilities & telecom",
    "transportation or supply chain": "Transport & supply chain",
    # Overview / salary
    "independent contractor, freelancer, or self-employed": "Freelancer / self-employed",
    "individual contributor in a senior or staff-level role": "Senior / staff IC",
    "both people manager and individual contributor": "Manager + IC",
    "united kingdom of great britain and northern ireland": "United Kingdom",
    "architect, software or solutions": "Architect",
    "developer, desktop or enterprise applications": "Developer, desktop/enterprise",
    "developer, embedded applications or devices": "Developer, embedded",
    "devops engineer or professional": "DevOps engineer",
}
# Long answers matched by their opening words
SHORT_PREFIXES = {
    "go directly to a maintained repository": "Search a repository directly",
    "the information has many citations": "Many citations",
    "i heard about the source of information before": "Known from trusted media",
    "internal documentation": "Internal docs & wiki",
    "technical documentation": "Technical documentation",
    "videos": "Videos",
    "school": "School",
}


def shorten_label(text) -> str:
    """Shorter display text for a long survey answer (the hover still shows the original)."""
    raw = str(text).strip()
    key = raw.lower()
    if key in SHORT_LABELS:
        return SHORT_LABELS[key]
    for prefix, short in SHORT_PREFIXES.items():
        if key.startswith(prefix):
            return short
    out = re.sub(r"\s*\([^)]*\)", "", raw).strip(" ,;")  # drop "(e.g. ...)" style asides
    return out or raw


def wrap_label(text, width: int = 24) -> str:
    """Insert <br> at word boundaries so a label is at most ~`width` characters per line."""
    text = str(text)
    lines = textwrap.wrap(text, width=width, break_long_words=False, break_on_hyphens=False)
    return "<br>".join(lines) if lines else text


def fix_hbar_labels(
    fig: go.Figure,
    *,
    wrap: int = 28,
    font_size: int = 13,
    value_fmt: str | None = ",.0f",
    order: list | None = None,
    title_wrap: int = 60,
    min_height: int = 300,
    shorten: bool = True,
) -> go.Figure:
    """
    Make every horizontal bar chart readable (shared by all horizontal bars in the app).

    - wraps long category labels at word boundaries (full text stays in the hover tooltip),
    - turns on automargin so the left margin grows to fit the wrapped labels,
    - sets tick / value / title fonts to `font_size` (>= 18 for slide use),
    - puts value labels outside the bars and pads the value axis so they are never clipped
      (pass value_fmt=None to skip, e.g. for stacked bars that label themselves),
    - scales the chart height with the number of bars *and* wrapped lines.

    `order` lists categories bottom-to-top; by default the order of appearance is kept.
    """
    bars = [t for t in fig.data if isinstance(t, go.Bar) and t.orientation == "h"]
    if not bars:
        return fig

    cats = list(order) if order is not None else []
    if order is None:
        seen = set()
        for t in bars:
            for c in (t.y if t.y is not None else []):
                if c not in seen:
                    seen.add(c)
                    cats.append(c)
    if not cats:
        return fig

    wrapped = [wrap_label(shorten_label(c) if shorten else c, wrap) for c in cats]
    n_lines = [w.count("<br>") + 1 for w in wrapped]

    fig.update_yaxes(
        automargin=True,
        tickmode="array",
        tickvals=cats,
        ticktext=wrapped,
        categoryorder="array",
        categoryarray=cats,
        tickfont=dict(size=font_size, color="#1E293B"),
        title_text="",
        showgrid=False,
    )
    fig.update_xaxes(
        tickfont=dict(size=font_size, color="#1E293B"),
        title_font=dict(size=font_size, color="#1E293B"),
        automargin=True,
        nticks=4,
    )

    if value_fmt:
        fig.update_traces(
            selector=dict(type="bar", orientation="h"),
            texttemplate="%{x:" + value_fmt + "}",
            textposition="outside",
            textfont=dict(size=font_size, color="#0F172A"),
            cliponaxis=False,
        )
        xmax = max((max(t.x) for t in bars if t.x is not None and len(t.x)), default=0)
        xmin = min((min(t.x) for t in bars if t.x is not None and len(t.x)), default=0)
        if xmax > 0 and xmin >= 0:
            fig.update_xaxes(range=[0, xmax * 1.25])  # room for the outside value labels

    # title: bigger font, wrapped so it never runs off the chart area
    title_text = fig.layout.title.text or ""
    n_title_lines = 0
    if title_text:
        title_text = wrap_label(title_text, title_wrap)
        n_title_lines = title_text.count("<br>") + 1
        fig.update_layout(title=dict(text=title_text, font=dict(size=14, color="#0F172A")))

    top = 20 + int(n_title_lines * 14 * 1.4)
    bottom = 50 if (fig.layout.xaxis.title.text or "") else 30
    # Plotly gives every category the same band, so size the band from the longest wrapped label
    bars_px = len(cats) * (int(max(n_lines) * font_size * 1.3) + 12)
    fig.update_layout(
        margin=dict(l=12, r=34, t=top, b=bottom),
        height=max(min_height, bars_px + top + bottom + 20),
        legend=dict(font=dict(size=font_size)),
    )
    return fig


def hbar(
    counts: pd.Series,
    title: str = "",
    top_n: int = 15,
    color: str = PRIMARY,
    x_label: str = "Responses",
) -> go.Figure:
    """Horizontal bar chart sorted so the largest value is at the top."""
    data = counts.head(top_n).sort_values(ascending=True)
    if data.empty:  # tiny filter selections can leave a question with no answers
        fig = go.Figure()
        fig.add_annotation(
            text="No responses in the current selection", showarrow=False,
            font=dict(size=18, color="#475569"), xref="paper", yref="paper", x=0.5, y=0.5,
        )
        fig.update_xaxes(visible=False)
        fig.update_yaxes(visible=False)
        return style_fig(fig, title, height=240)
    fig = px.bar(
        x=data.values,
        y=data.index,
        orientation="h",
        color_discrete_sequence=[color],
        labels={"x": x_label, "y": ""},
    )
    style_fig(fig, title, height=max(340, len(data) * 26 + 70))
    fig.update_traces(
        marker_line_width=0,
        hovertemplate="%{y}: <b>%{x:,}</b><extra></extra>",
    )
    return fix_hbar_labels(fig)


# Work-setting display names (full text stays in hovers) and one fixed colour each.
WORK_SETTING_SHORT = {
    "Remote": "Remote",
    "In-person": "In-person",
    "Hybrid (some remote, leans heavy to in-person)": "Hybrid, mostly in-person",
    "Hybrid (some in-person, leans heavy to flexibility)": "Hybrid, mostly flexible",
    "Your choice (very flexible, you can come in when you want or just as needed)": "Your choice (flexible)",
}
WORK_SETTING_COLORS = {
    "Remote": "#2563EB",
    "In-person": "#B45309",
    "Hybrid (some remote, leans heavy to in-person)": "#7C3AED",
    "Hybrid (some in-person, leans heavy to flexibility)": "#0F766E",
    "Your choice (very flexible, you can come in when you want or just as needed)": "#BE123C",
}

# Fixed colours for treemap tiles: every tile carries white text,
# so each fill is dark enough for >= 4.5:1 contrast against white.
TREEMAP_COLORS =["#2563EB", "#0F766E", "#7C3AED", "#B45309", "#BE123C", "#334155", "#0369A1"]


def treemap(
    counts: pd.Series,
    title: str = "",
    short_labels: dict | None = None,
    color_map: dict | None = None,
    font_size: int = 14,
    height: int = 340,
) -> go.Figure:
    """Treemap of category counts: tile area = respondents, label = name + share (%)."""
    counts = counts[counts > 0].sort_values(ascending=False)
    names = [str(n) for n in counts.index]
    total = float(counts.sum())
    pct = [v / total * 100 for v in counts.values]
    short = [(short_labels or {}).get(n, wrap_label(n, 18)) for n in names]
    colors = [
        (color_map or {}).get(n, TREEMAP_COLORS[i % len(TREEMAP_COLORS)]) for i, n in enumerate(names)
    ]
    fig = go.Figure(
        go.Treemap(
            labels=names,
            parents=[""] * len(names),
            values=[int(v) for v in counts.values],
            customdata=pct,
            text=[f"<b>{s}</b><br>{p:.1f}%" for s, p in zip(short, pct)],
            textinfo="text",
            textposition="middle center",
            textfont=dict(size=font_size, color="#FFFFFF"),
            marker=dict(colors=colors, line=dict(color="#FFFFFF", width=3)),
            hovertemplate="<b>%{label}</b><br>%{value:,} respondents (%{customdata:.1f}%)<extra></extra>",
            pathbar=dict(visible=False),
            tiling=dict(pad=0),
        )
    )
    style_fig(fig, title, height=height)
    fig.update_layout(
        margin=dict(l=8, r=8, t=48, b=8),
    )
    return fig


def donut(counts: pd.Series, title: str = "", top_n: int = 8) -> go.Figure:
    """Donut chart for proportional breakdowns."""
    data = counts.head(top_n)
    fig = px.pie(
        names=data.index,
        values=data.values,
        hole=0.52,
        color_discrete_sequence=COLORS,
    )
    style_fig(fig, title, height=360)
    fig.update_traces(
        textposition="inside",
        textinfo="percent",
        marker=dict(line=dict(color="#FFFFFF", width=2)),
        hovertemplate="%{label}: <b>%{value:,}</b> (%{percent})<extra></extra>",
    )
    fig.update_layout(
        legend=dict(orientation="v", yanchor="middle", y=0.5, xanchor="left", x=1.02)
    )
    return fig


def grouped_bar(
    df_wide: pd.DataFrame,
    title: str = "",
    x_label: str = "",
    y_label: str = "Count",
) -> go.Figure:
    """Grouped bar chart from a wide-format DataFrame."""
    fig = px.bar(
        df_wide,
        barmode="group",
        color_discrete_sequence=COLORS,
        labels={"value": y_label, "variable": ""},
    )
    style_fig(fig, title)
    fig.update_layout(xaxis_title=x_label)
    return fig


def scatter(
    x: pd.Series,
    y: pd.Series,
    title: str = "",
    x_label: str = "",
    y_label: str = "",
) -> go.Figure:
    """Scatter plot with soft opacity for dense data."""
    fig = px.scatter(
        x=x,
        y=y,
        opacity=0.3,
        color_discrete_sequence=[PRIMARY],
        labels={"x": x_label, "y": y_label},
    )
    style_fig(fig, title)
    return fig


def box_chart(
    df: pd.DataFrame,
    x: str,
    y: str,
    title: str = "",
    x_label: str = "",
    y_label: str = "",
) -> go.Figure:
    """Box plot for distributions across categories."""
    fig = px.box(
        df,
        x=x,
        y=y,
        color_discrete_sequence=[PRIMARY],
        labels={x: x_label, y: y_label},
    )
    style_fig(fig, title, height=440)
    fig.update_layout(xaxis_tickangle=-28)
    return fig


def heatmap(
    pivot: pd.DataFrame,
    title: str = "",
    x_label: str = "",
    y_label: str = "",
) -> go.Figure:
    """Heatmap from a pivot table."""
    fig = px.imshow(
        pivot,
        aspect="auto",
        color_continuous_scale="Blues",
        labels=dict(x=x_label, y=y_label, color="Responses"),
    )
    style_fig(fig, title, height=400)
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(showgrid=False)
    return fig


def dumbbell(
    df: pd.DataFrame,
    label_col: str,
    left_col: str,
    right_col: str,
    title: str = "",
    left_name: str = "Current",
    right_name: str = "Desired",
) -> go.Figure:
    """Dumbbell chart comparing current usage vs. future desire."""
    df = df.sort_values(right_col, ascending=True).tail(20)

    fig = go.Figure()
    for _, row in df.iterrows():
        fig.add_shape(
            type="line",
            x0=row[left_col],
            x1=row[right_col],
            y0=row[label_col],
            y1=row[label_col],
            line=dict(color="#CBD5E1", width=2.5),
        )

    fig.add_trace(
        go.Scatter(
            x=df[left_col],
            y=df[label_col],
            mode="markers",
            marker=dict(size=10, color=PRIMARY, line=dict(color="#FFFFFF", width=1.5)),
            name=left_name,
            hovertemplate="%{y}: <b>%{x:,}</b><extra></extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=df[right_col],
            y=df[label_col],
            mode="markers",
            marker=dict(size=10, color=SECONDARY, line=dict(color="#FFFFFF", width=1.5)),
            name=right_name,
            hovertemplate="%{y}: <b>%{x:,}</b><extra></extra>",
        )
    )

    style_fig(fig, title, height=max(420, len(df) * 24 + 70))
    fig.update_layout(
        yaxis=dict(autorange=True),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    return fig
