from typing import Dict, Any

class ReportGenerator:
    """
    Service class to compile document metadata, summaries, entities,
    and insights into structured, shareable reports.
    """
    
    @staticmethod
    def _format_item(item: Any, item_type: str) -> str:
        """Helper to format list items robustly whether they are dictionaries or strings."""
        if not isinstance(item, dict):
            return str(item)
            
        if item_type == "takeaway":
            return item.get("takeaway") or item.get("point") or item.get("description") or str(item)
        elif item_type == "insight":
            return item.get("insight") or item.get("finding") or item.get("description") or str(item)
        elif item_type == "action_item":
            task = item.get("task") or item.get("description") or item.get("action") or str(item)
            assignee = item.get("assignee") or item.get("responsible")
            deadline = item.get("deadline") or item.get("due_date") or item.get("due")
            label = task
            meta = []
            if assignee and assignee.lower() not in ["unassigned", "none", "n/a"]:
                meta.append(f"Assignee: {assignee}")
            if deadline and deadline.lower() not in ["no deadline", "none", "n/a"]:
                meta.append(f"Due: {deadline}")
            if meta:
                label += f" ({', '.join(meta)})"
            return label
        return str(item)

    @classmethod
    def generate_markdown(cls, doc_name: str, summary_data: Dict[str, Any], insight_data: Dict[str, Any]) -> str:
        """Generates a clean, well-formatted Markdown report."""
        summary = summary_data.get("summary", "No summary available.")
        tone = summary_data.get("tone", "N/A")
        doc_type = summary_data.get("document_type", "N/A")
        
        takeaways = [cls._format_item(t, "takeaway") for t in summary_data.get("takeaways", [])]
        insights = [cls._format_item(i, "insight") for i in insight_data.get("insights", [])]
        entities = insight_data.get("entities", [])
        action_items = [cls._format_item(a, "action_item") for a in insight_data.get("action_items", [])]
        
        # Build Markdown content
        md = []
        md.append(f"# Analysis Report: {doc_name}")
        md.append(f"**Document Type:** {doc_type} | **Tone:** {tone}\n")
        md.append("---")
        
        md.append("## 1. Executive Summary")
        md.append(summary)
        md.append("")
        
        md.append("## 2. Key Takeaways")
        for item in takeaways:
            md.append(f"- {item}")
        md.append("")
        
        md.append("## 3. Critical Insights")
        for item in insights:
            md.append(f"- {item}")
        md.append("")
        
        md.append("## 4. Key Entities Identified")
        if entities:
            md.append("| Name | Type | Significance / Context |")
            md.append("| --- | --- | --- |")
            for ent in entities:
                name = ent.get("name", "N/A")
                ent_type = ent.get("type", "N/A")
                sig = ent.get("significance", "N/A")
                md.append(f"| {name} | {ent_type} | {sig} |")
        else:
            md.append("No major entities identified.")
        md.append("")
        
        md.append("## 5. Action Items & Milestones")
        if action_items:
            for item in action_items:
                md.append(f"- [ ] {item}")
        else:
            md.append("No specific action items detected.")
            
        return "\n".join(md)

    @classmethod
    def generate_html(cls, doc_name: str, summary_data: Dict[str, Any], insight_data: Dict[str, Any]) -> str:
        """Generates a beautifully styled, print-ready HTML report."""
        summary = summary_data.get("summary", "No summary available.")
        tone = summary_data.get("tone", "N/A")
        doc_type = summary_data.get("document_type", "N/A")
        
        takeaways = [cls._format_item(t, "takeaway") for t in summary_data.get("takeaways", [])]
        insights = [cls._format_item(i, "insight") for i in insight_data.get("insights", [])]
        entities = insight_data.get("entities", [])
        action_items = [cls._format_item(a, "action_item") for a in insight_data.get("action_items", [])]
        
        # Build takeaways list
        takeaways_html = "".join([f"<li>{item}</li>" for item in takeaways])
        
        # Build insights list
        insights_html = "".join([f"<li>{item}</li>" for item in insights])
        
        # Build entities table
        entities_rows = ""
        if entities:
            for ent in entities:
                name = ent.get("name", "N/A")
                ent_type = ent.get("type", "N/A")
                sig = ent.get("significance", "N/A")
                entities_rows += f"<tr><td><strong>{name}</strong></td><td><span class='badge'>{ent_type}</span></td><td>{sig}</td></tr>"
        else:
            entities_rows = "<tr><td colspan='3' style='text-align:center;'>No entities identified</td></tr>"
            
        # Build action items list
        actions_html = ""
        if action_items:
            for item in action_items:
                actions_html += f"<li><input type='checkbox' disabled> {item}</li>"
        else:
            actions_html = "<li>No specific action items detected.</li>"

        # Complete HTML template with sleek, premium styling
        html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Analysis Report: {doc_name}</title>
    <style>
        body {{
            font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, sans-serif;
            color: #334155;
            line-height: 1.6;
            margin: 0;
            padding: 40px;
            background-color: #f8fafc;
        }}
        .container {{
            max-width: 800px;
            margin: 0 auto;
            background: #ffffff;
            padding: 40px;
            border-radius: 12px;
            box-shadow: 0 4px 6px -1px rgb(0 0 0 / 0.1), 0 2px 4px -2px rgb(0 0 0 / 0.1);
        }}
        h1 {{
            color: #1e1b4b;
            font-size: 2.25rem;
            margin-top: 0;
            margin-bottom: 8px;
            border-bottom: 2px solid #e2e8f0;
            padding-bottom: 12px;
        }}
        .meta-container {{
            display: flex;
            gap: 20px;
            margin-bottom: 30px;
            font-size: 0.95rem;
        }}
        .meta-tag {{
            background: #e0e7ff;
            color: #4338ca;
            padding: 4px 12px;
            border-radius: 9999px;
            font-weight: 500;
        }}
        h2 {{
            color: #4338ca;
            font-size: 1.5rem;
            margin-top: 30px;
            margin-bottom: 12px;
            border-bottom: 1px solid #f1f5f9;
            padding-bottom: 6px;
        }}
        ul {{
            padding-left: 20px;
        }}
        li {{
            margin-bottom: 8px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 15px;
            font-size: 0.95rem;
        }}
        th, td {{
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #e2e8f0;
        }}
        th {{
            background-color: #f1f5f9;
            color: #475569;
            font-weight: 600;
        }}
        .badge {{
            background-color: #f1f5f9;
            color: #475569;
            padding: 2px 8px;
            border-radius: 4px;
            font-size: 0.8rem;
            font-weight: 500;
        }}
        .action-list {{
            list-style: none;
            padding-left: 0;
        }}
        .action-list li {{
            display: flex;
            align-items: center;
            gap: 10px;
            margin-bottom: 10px;
        }}
        @media print {{
            body {{
                background-color: #ffffff;
                padding: 0;
            }}
            .container {{
                box-shadow: none;
                padding: 0;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>Analysis Report</h1>
        <p style="color:#64748b; font-size:1.1rem; margin-top:0;">Document: {doc_name}</p>
        
        <div class="meta-container">
            <div>Type: <span class="meta-tag">{doc_type}</span></div>
            <div>Tone: <span class="meta-tag">{tone}</span></div>
        </div>
        
        <h2>1. Executive Summary</h2>
        <p>{summary}</p>
        
        <h2>2. Key Takeaways</h2>
        <ul>
            {takeaways_html}
        </ul>
        
        <h2>3. Critical Insights</h2>
        <ul>
            {insights_html}
        </ul>
        
        <h2>4. Key Entities Identified</h2>
        <table>
            <thead>
                <tr>
                    <th>Name</th>
                    <th>Type</th>
                    <th>Significance / Context</th>
                </tr>
            </thead>
            <tbody>
                {entities_rows}
            </tbody>
        </table>
        
        <h2>5. Action Items</h2>
        <ul class="action-list">
            {actions_html}
        </ul>
    </div>
</body>
</html>
"""
        return html
