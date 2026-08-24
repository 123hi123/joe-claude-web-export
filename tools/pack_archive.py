#!/usr/bin/env python3
"""Pack a Claude.ai export into a single self-contained viewer HTML.

Usage: python3 tools/pack_archive.py <export_dir> <out.html>

<export_dir> layout (unzipped batches):
  conversations-000/conversations.json
  design_chats-000/design_chats/*.json
  memories-000/memories/*.json          (new memory_files format)
  projects-000/projects/*.json
  light_metadata-000/users.json
"""
import glob
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VIEWER = os.path.join(ROOT, 'index.html')

INIT_OLD = """applyTheme();
if(new URLSearchParams(location.search).get('demo'))loadDemo();
else checkStartupCache();"""

INIT_NEW = """applyTheme();
if(loadEmbeddedExport()){/* 封裝檔:資料已內嵌,開檔即看 */}
else if(new URLSearchParams(location.search).get('demo'))loadDemo();
else checkStartupCache();

function loadEmbeddedExport(){
  const el=document.getElementById('embedded-export');
  if(!el)return false;
  try{
    const d=JSON.parse(el.textContent);
    appData={convs:d.convs||[],projects:d.projects||[],memories:d.memories||null,
      account:d.account||null,globalMemory:d.globalMemory||null,manifest:null};
    finalizeData(true);
    return true;
  }catch(e){console.error('embedded export parse fail',e);return false;}
}"""


def conv_design_chat(dc):
    """Convert a design-chat JSON into the conversations.json message schema."""
    msgs = []
    for m in dc.get('messages', []):
        c = m.get('content')
        role = m.get('role') or (c.get('role') if isinstance(c, dict) else '')
        sender = 'human' if role == 'user' else 'assistant'
        ts = m.get('created_at') or (c.get('timestamp') if isinstance(c, dict) else '') or dc.get('created_at', '')
        text = ''
        blocks = []
        atts = []
        if isinstance(c, str):
            text = c
            if c:
                blocks.append({'type': 'text', 'text': c})
        elif isinstance(c, dict):
            body = c.get('content') or ''
            if isinstance(body, str) and body.strip():
                text = body
                blocks.append({'type': 'text', 'text': body})
            if c.get('questionRecord'):
                spec = c['questionRecord'].get('spec') or c['questionRecord']
                blocks.append({'type': 'tool_use', 'name': 'ask_user', 'input': spec})
            for b in c.get('contentBlocks') or []:
                btype = b.get('type')
                if btype == 'text' and b.get('text'):
                    blocks.append({'type': 'text', 'text': b['text']})
                    text = text or b['text']
                elif btype == 'tool_call' and b.get('toolCall'):
                    tc = b['toolCall']
                    blocks.append({'type': 'tool_use',
                                   'name': tc.get('name', 'tool'),
                                   'input': tc.get('input', {})})
                elif btype == 'tool_result':
                    blocks.append({'type': 'tool_result',
                                   'content': b.get('result') or b.get('content') or ''})
                elif b:
                    blocks.append({'type': 'tool_use', 'name': btype or 'block', 'input': b})
            tc = c.get('turnChanges') or {}
            changed = [f"{k}: {', '.join(v)}" for k, v in tc.items() if v]
            if changed:
                blocks.append({'type': 'text', 'text': '📁 *檔案變更* — ' + ' · '.join(changed)})
            for a in c.get('attachments') or []:
                atts.append({'file_name': a.get('name') or a.get('file_name') or '附件',
                             'file_type': a.get('type') or 'txt',
                             'file_size': '',
                             'extracted_content': a.get('content', '')})
        if not blocks and not text:
            continue
        msgs.append({'uuid': m.get('uuid') or c.get('id', '') if isinstance(c, dict) else '',
                     'sender': sender, 'created_at': ts, 'updated_at': ts,
                     'text': text, 'content': blocks, 'files': [],
                     'attachments': atts, 'parent_message_uuid': None})
    title = dc.get('title') or 'Design'
    proj = dc.get('project') or {}
    pname = proj.get('name') if isinstance(proj, dict) else ''
    return {'uuid': dc.get('uuid', ''),
            'name': f'🎨 {title}' + (f'({pname})' if pname and pname != title else ''),
            'summary': '', 'created_at': dc.get('created_at', ''),
            'updated_at': dc.get('updated_at', ''), 'account': {},
            'chat_messages': msgs}


def main(export_dir, out_path):
    convs = json.load(open(glob.glob(f'{export_dir}/*/conversations.json')[0]))
    print(f'conversations: {len(convs)}')

    design = []
    for p in sorted(glob.glob(f'{export_dir}/*/design_chats/*.json')):
        design.append(conv_design_chat(json.load(open(p))))
    print(f'design chats converted: {len(design)}')

    account = None
    up = glob.glob(f'{export_dir}/*/users.json')
    if up:
        users = json.load(open(up[0]))
        account = users[0] if users else None

    global_memory = []
    for p in glob.glob(f'{export_dir}/*/memories/*.json'):
        mem = json.load(open(p))
        for mf in mem.get('memory_files') or []:
            fname = (mf.get('path') or 'memory.md').lstrip('/')
            global_memory.append({'filename': fname, 'text': mf.get('content', '')})
    print(f'memory files: {len(global_memory)}')

    projects = [json.load(open(p))
                for p in glob.glob(f'{export_dir}/*/projects/*.json')]
    print(f'projects: {len(projects)}')

    data = {'convs': convs + design, 'projects': projects, 'memories': None,
            'account': account, 'globalMemory': global_memory or None}
    payload = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
    payload = payload.replace('</', '<\\/')  # keep </script> etc. inert

    html = open(VIEWER).read()
    assert INIT_OLD in html, 'INIT anchor not found in viewer'
    html = html.replace(INIT_OLD, INIT_NEW)
    marker = html.index('<script>\n(function(){')
    html = (html[:marker]
            + '<script id="embedded-export" type="application/json">'
            + payload + '</script>\n' + html[marker:])
    open(out_path, 'w').write(html)
    print(f'packed → {out_path} ({os.path.getsize(out_path)/1048576:.1f} MB)')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
