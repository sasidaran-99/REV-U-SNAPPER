import os
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors

def generate_pdf(summary, chart_paths, output_file):
    """Creates a PDF report from the summary and chart images."""
    doc = SimpleDocTemplate(output_file, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []

    # Title
    story.append(Paragraph("Data Analysis Report", styles['Title']))
    story.append(Spacer(1, 0.2 * inch))

    # Summary Info
    story.append(Paragraph(f"<b>File:</b> {summary['filename']}", styles['Normal']))
    story.append(Paragraph(f"<b>Rows:</b> {summary['rows']}", styles['Normal']))
    story.append(Paragraph(f"<b>Columns:</b> {summary['columns']}", styles['Normal']))
    story.append(Paragraph(f"<b>Duplicates Removed:</b> {summary['duplicates_removed']}", styles['Normal']))
    story.append(Spacer(1, 0.2 * inch))

    # Missing Values Table
    story.append(Paragraph("Missing Values Summary", styles['h2']))
    missing_data = [['Column', 'Missing Count']] + list(summary['missing_values'].items())
    
    tbl = Table(missing_data, colWidths=[3 * inch, 1.5 * inch])
    tbl.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    story.append(tbl)
    story.append(Spacer(1, 0.3 * inch))

    # Charts
    story.append(Paragraph("Visualizations", styles['h1']))
    for img_path in chart_paths:
        if os.path.exists(img_path):
            story.append(Image(img_path, width=6 * inch, height=4 * inch, hAlign='CENTER'))
            story.append(Spacer(1, 0.2 * inch))

    doc.build(story)