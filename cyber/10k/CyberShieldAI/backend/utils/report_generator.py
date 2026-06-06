"""PDF report generation utilities."""

import io
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle


def generate_security_report(user_name: str, scans: list, alerts: list) -> bytes:
    """Generate a PDF security report."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.75 * inch)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle', parent=styles['Heading1'],
        fontSize=22, textColor=colors.HexColor('#1e40af'), spaceAfter=20
    )
    heading_style = ParagraphStyle(
        'CustomHeading', parent=styles['Heading2'],
        fontSize=14, textColor=colors.HexColor('#1e3a8a'), spaceAfter=10
    )

    elements = []
    elements.append(Paragraph('CyberShield AI - Security Report', title_style))
    elements.append(Paragraph(f'Generated for: {user_name}', styles['Normal']))
    elements.append(Paragraph(f'Date: {datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")}', styles['Normal']))
    elements.append(Spacer(1, 0.3 * inch))

    safe = sum(1 for s in scans if s.prediction == 'Safe')
    suspicious = sum(1 for s in scans if s.prediction == 'Suspicious')
    phishing = sum(1 for s in scans if s.prediction == 'Phishing')

    elements.append(Paragraph('Threat Summary', heading_style))
    summary_data = [
        ['Metric', 'Count'],
        ['Total Scans', str(len(scans))],
        ['Safe URLs', str(safe)],
        ['Suspicious URLs', str(suspicious)],
        ['Phishing URLs', str(phishing)],
        ['Active Alerts', str(len([a for a in alerts if a.status == 'active']))],
    ]
    summary_table = Table(summary_data, colWidths=[3 * inch, 2 * inch])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1e40af')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f0f4ff')]),
    ]))
    elements.append(summary_table)
    elements.append(Spacer(1, 0.3 * inch))

    elements.append(Paragraph('Scan History (Recent)', heading_style))
    if scans:
        scan_data = [['URL', 'Prediction', 'Risk Score', 'Date']]
        for scan in scans[:20]:
            url_display = scan.url[:50] + '...' if len(scan.url) > 50 else scan.url
            scan_data.append([
                url_display,
                scan.prediction,
                f'{scan.risk_score:.2f}',
                scan.created_at.strftime('%Y-%m-%d %H:%M'),
            ])
        scan_table = Table(scan_data, colWidths=[2.5 * inch, 1 * inch, 0.8 * inch, 1.2 * inch])
        scan_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1e40af')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ]))
        elements.append(scan_table)
    else:
        elements.append(Paragraph('No scan history available.', styles['Normal']))

    elements.append(Spacer(1, 0.3 * inch))
    elements.append(Paragraph('Security Recommendations', heading_style))
    recommendations = [
        'Enable two-factor authentication on all accounts.',
        'Never click suspicious links in emails or messages.',
        'Regularly scan URLs before entering credentials.',
        'Keep software and browsers updated.',
        'Report phishing attempts to your security team.',
    ]
    if phishing > 0:
        recommendations.insert(0, f'URGENT: {phishing} phishing URL(s) detected. Review immediately.')
    for rec in recommendations:
        elements.append(Paragraph(f'• {rec}', styles['Normal']))

    doc.build(elements)
    buffer.seek(0)
    return buffer.getvalue()
