from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
import io

def export_to_markdown(messages):
    """
    Converts chat history to a Markdown string.
    """
    md_output = "# DocuChat AI - Conversation History\n\n"
    
    for msg in messages:
        role = "User" if msg["role"] == "user" else "AI"
        content = msg["content"]
        md_output += f"### {role}\n{content}\n\n"
        
        if "sources" in msg and msg["sources"]:
            md_output += "**Sources:**\n"
            for source in msg["sources"]:
                md_output += f"- {source}\n"
            md_output += "\n"
            
    return md_output

def export_to_pdf(messages):
    """
    Converts chat history to a PDF file buffer.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    
    styles = getSampleStyleSheet()
    story = []
    
    # Title
    title_style = styles['Title']
    story.append(Paragraph("DocuChat AI - Conversation History", title_style))
    story.append(Spacer(1, 12))
    
    # Styles
    user_style = ParagraphStyle(
        'UserStyle',
        parent=styles['Normal'],
        textColor=colors.blue,
        spaceAfter=6
    )
    
    ai_style = ParagraphStyle(
        'AIStyle',
        parent=styles['Normal'],
        textColor=colors.black,
        spaceAfter=12
    )

    source_style = ParagraphStyle(
        'SourceStyle',
        parent=styles['Italic'],
        fontSize=8,
        textColor=colors.gray,
        leftIndent=20
    )

    for msg in messages:
        role = "User" if msg["role"] == "user" else "AI"
        content = msg["content"].replace('\n', '<br/>')
        
        # Header
        story.append(Paragraph(f"<b>{role}:</b>", styles['Heading4']))
        
        # Content
        style = user_style if role == "User" else ai_style
        try:
            story.append(Paragraph(content, style))
        except:
             # Fallback for complex markdown that reportlab might struggle with
             story.append(Paragraph(content.replace('<', '&lt;').replace('>', '&gt;'), style))

        # Sources
        if "sources" in msg and msg["sources"]:
            story.append(Paragraph("Sources:", styles['Normal']))
            for source in msg["sources"]:
                 story.append(Paragraph(f"• {source}", source_style))
        
        story.append(Spacer(1, 10))
        
    doc.build(story)
    buffer.seek(0)
    return buffer
