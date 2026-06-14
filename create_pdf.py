#!/usr/bin/env python3
from pathlib import Path

out = Path('public/portfolio-guide.pdf')

pages = [
    [
        'PORTFOLIO WEBSITE GUIDE',
        'Build a portfolio that actually gets replies',
        '',
        'Use this guide to create a developer portfolio that shows hiring managers and clients exactly why they should contact you.',
        '',
        '1. Start with a strong hero section',
        '- Your name and role: Frontend Developer, Full Stack Engineer, etc.',
        '- Your specialty: React, Next.js, APIs, cloud, AI automation, security, or design.',
        '- One clear call to action: View Projects, Download Resume, or Contact Me.',
        '',
        'Example headline:',
        'I build fast, clean web apps with React, Next.js, and modern APIs.',
        '',
        '2. Make your projects easy to understand',
        '- Problem: What was the user/business problem?',
        '- Solution: What did you build?',
        '- Stack: Which tools did you use?',
        '- Impact: What improved because of the project?',
    ],
    [
        'PROJECT CASE STUDY TEMPLATE',
        '',
        'Project Name:',
        'One-sentence summary of what it does.',
        '',
        'Problem:',
        'Explain the challenge in simple terms.',
        '',
        'Solution:',
        'Explain your approach, architecture, and key features.',
        '',
        'Tech Stack:',
        'React, Next.js, Tailwind, Node.js, MongoDB, PostgreSQL, Firebase, Stripe, etc.',
        '',
        'Impact:',
        'Reduced manual work, improved speed, automated a workflow, increased conversions, or made a process easier.',
        '',
        'Links:',
        'Live demo, GitHub repo, screenshots, and a short walkthrough video if possible.',
    ],
    [
        'PORTFOLIO PAGE STRUCTURE',
        '',
        '1. Hero',
        'Who you are, what you build, and your main CTA.',
        '',
        '2. About',
        'A short, human paragraph about your background, strengths, and goals.',
        '',
        '3. Skills',
        'Group skills by category: Frontend, Backend, Database, Cloud, Tools.',
        '',
        '4. Projects',
        'Show 3 to 5 high-quality projects. Quality beats quantity.',
        '',
        '5. Experience',
        'Use impact bullets. Avoid generic job descriptions.',
        '',
        '6. Contact',
        'Email, LinkedIn, GitHub, resume, and a simple message CTA.',
    ],
    [
        'LAUNCH CHECKLIST',
        '',
        '[ ] Works on mobile and desktop',
        '[ ] Loads fast',
        '[ ] Has clear project links',
        '[ ] Resume download works',
        '[ ] Contact email works',
        '[ ] LinkedIn and GitHub links work',
        '[ ] Page title and description are updated',
        '[ ] Screenshots are compressed',
        '[ ] Deployed on Vercel, Netlify, or GitHub Pages',
        '',
        'Final tip:',
        'Your portfolio is not just a website. It is proof that you can think, build, explain, and ship.',
        '',
        'Follow @hustlewithdevs for more developer resources.',
    ],
]

objects = []

def pdf_text_escape(s):
    return s.replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')

# font object id 1, pages object id 2. Page/content objects start at 3.
objects.append('<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>')
page_ids = []
content_ids = []
for i, lines in enumerate(pages):
    content_parts = ['BT', '/F1 12 Tf', '50 760 Td', '16 TL']
    for j, line in enumerate(lines):
        if j == 0:
            content_parts.append('/F1 22 Tf')
        elif j == 1:
            content_parts.append('/F1 15 Tf')
        elif line.endswith(':') or (len(line) > 2 and line[0].isdigit() and '. ' in line[:4]):
            content_parts.append('/F1 13 Tf')
        else:
            content_parts.append('/F1 11 Tf')
        content_parts.append(f'({pdf_text_escape(line)}) Tj')
        content_parts.append('T*')
    content_parts.append('ET')
    stream = '\n'.join(content_parts)
    content_obj = f'<< /Length {len(stream.encode())} >>\nstream\n{stream}\nendstream'
    content_ids.append(3 + len(objects))
    objects.append(content_obj)
    page_id = 3 + len(objects)
    page_ids.append(page_id)
    objects.append(f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 1 0 R >> >> /Contents {content_ids[-1]} 0 R >>')

kids = ' '.join(f'{pid} 0 R' for pid in page_ids)
pages_obj = f'<< /Type /Pages /Kids [{kids}] /Count {len(page_ids)} >>'
# Insert pages object as id 2 by rebuilding final sequence.
final_objects = [objects[0], pages_obj] + objects[1:]
# page IDs shifted? We originally allocated assuming pages object present at 2 and font at 1, final sequence OK.

pdf = ['%PDF-1.4\n']
offsets = [0]
for idx, obj in enumerate(final_objects, start=1):
    offsets.append(sum(len(part.encode('latin1')) for part in pdf))
    pdf.append(f'{idx} 0 obj\n{obj}\nendobj\n')
xref_offset = sum(len(part.encode('latin1')) for part in pdf)
pdf.append(f'xref\n0 {len(final_objects)+1}\n')
pdf.append('0000000000 65535 f \n')
for off in offsets[1:]:
    pdf.append(f'{off:010d} 00000 n \n')
pdf.append(f'trailer\n<< /Size {len(final_objects)+1} /Root {len(final_objects)+1} 0 R >>\n')
# add catalog at end incorrectly root references non-existent; fix by inserting catalog object before xref not easy here.

# Rebuild correctly with catalog as object 3? Simpler rebuild explicit.
objs = []
objs.append('<< /Type /Catalog /Pages 2 0 R >>')
objs.append(pages_obj)
objs.append('<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>')
# Need adjust page/resource font ref from 1 to 3 and ids. Regenerate.
objs = ['<< /Type /Catalog /Pages 2 0 R >>']
page_objs=[]
content_objs=[]
for lines in pages:
    parts=['BT','/F1 12 Tf','50 760 Td','16 TL']
    for j,line in enumerate(lines):
        if j==0: parts.append('/F1 22 Tf')
        elif j==1: parts.append('/F1 15 Tf')
        elif line.endswith(':') or (len(line)>2 and line[0].isdigit() and '. ' in line[:4]): parts.append('/F1 13 Tf')
        else: parts.append('/F1 11 Tf')
        parts.append(f'({pdf_text_escape(line)}) Tj'); parts.append('T*')
    parts.append('ET')
    stream='\n'.join(parts)
    content_objs.append(f'<< /Length {len(stream.encode())} >>\nstream\n{stream}\nendstream')
# ids: 1 catalog, 2 pages, 3 font, then content/page pairs starting 4
kids=[]
body_objs=['<< /Type /Catalog /Pages 2 0 R >>', None, '<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>']
next_id=4
for content in content_objs:
    cid=next_id; pid=next_id+1; next_id+=2
    kids.append(pid)
    body_objs.append(content)
    body_objs.append(f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 3 0 R >> >> /Contents {cid} 0 R >>')
body_objs[1]=f"<< /Type /Pages /Kids [{' '.join(f'{k} 0 R' for k in kids)}] /Count {len(kids)} >>"
parts=['%PDF-1.4\n']
off=[0]
for i,obj in enumerate(body_objs,1):
    off.append(sum(len(p.encode('latin1')) for p in parts))
    parts.append(f'{i} 0 obj\n{obj}\nendobj\n')
xref=sum(len(p.encode('latin1')) for p in parts)
parts.append(f'xref\n0 {len(body_objs)+1}\n0000000000 65535 f \n')
for o in off[1:]: parts.append(f'{o:010d} 00000 n \n')
parts.append(f'trailer\n<< /Size {len(body_objs)+1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n')
out.write_bytes(''.join(parts).encode('latin1'))
print(out, out.stat().st_size)
