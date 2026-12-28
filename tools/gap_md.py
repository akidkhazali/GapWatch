import os, sys, re, queue, threading, base64, io
from pathlib import Path
from functools import lru_cache
from urllib.parse import urlsplit, parse_qs
import tkinter as tk
from tkinter import ttk, filedialog, scrolledtext

OUT = Path(__file__).resolve().parent.parent / 'md files'

@lru_cache(None)
def engine():
    from markitdown import MarkItDown
    return MarkItDown(enable_plugins=False)

@lru_cache(None)
def whisper():
    from faster_whisper import WhisperModel
    return WhisperModel('base', device='cpu', compute_type='int8')

def youtube(url):
    from youtube_transcript_api import YouTubeTranscriptApi
    u = urlsplit(url)
    parts = u.path.strip('/').split('/')
    if u.hostname == 'youtu.be':
        vid = parts[0]
    elif u.hostname in ('youtube.com','www.youtube.com','m.youtube.com','music.youtube.com'):
        vid = parts[-1] if parts[0] in ('shorts','live','embed') else parse_qs(u.query).get('v',[''])[0]
    else:
        raise ValueError('Use a YouTube video URL.')
    if not re.fullmatch(r'[\w-]{11}',vid,re.ASCII):
        raise ValueError('Invalid video ID')
    tracks = YouTubeTranscriptApi().list(vid)
    track = next((t for t in tracks if t.language_code=='en'),None) or next(iter(tracks))
    lines = [f'[{int(s.start)//60}:{int(s.start)%60:02}] {s.text}' for s in track.fetch()]
    if not lines: raise ValueError('No transcript available')
    return 'YouTube '+vid, f'# YouTube transcript ({track.language})\n\nhttps://youtu.be/{vid}\n\n'+'\n\n'.join(lines)

def convert(source, captions=False, speech=True, folder=OUT):
    source = str(source)
    warning = ''
    if source.startswith(('https://','http://')):
        stem,text = youtube(source)
    else:
        p = Path(source)
        stem,ext = p.stem,p.suffix.lower()
        text = '# '+p.name+'\n\n'
        if ext in ('.jpg','.jpeg','.png','.webp','.bmp','.gif','.tiff','.tif'):
            from PIL import Image, ExifTags, ImageOps
            with Image.open(p) as im:
                text += f'- {im.format}, {im.width} × {im.height}\n'
                exif = im.getexif()
                for k,v in {**exif,**exif.get_ifd(34665)}.items():
                    if not isinstance(v,bytes): text += f'- {ExifTags.TAGS.get(k,k)}: {v}\n'
                if captions:
                    try:
                        if not os.getenv('OPENAI_API_KEY'): raise ValueError('Set OPENAI_API_KEY for captions')
                        from openai import OpenAI
                        img = ImageOps.exif_transpose(im).convert('RGB'); img.thumbnail((1600,1600))
                        buf = io.BytesIO(); img.save(buf,'JPEG')
                        data = base64.b64encode(buf.getvalue()).decode()
                        result = OpenAI().responses.create(model='gpt-4.1-mini',input=[{'role':'user','content':[{'type':'input_text','text':'Caption this image and transcribe visible text.'},{'type':'input_image','image_url':'data:image/jpeg;base64,'+data}]}])
                        text += '\n## AI caption\n\n'+result.output_text
                    except Exception as e: warning = 'Caption unavailable: '+(str(e) if isinstance(e,ValueError) else type(e).__name__)
        elif ext in ('.mp3','.wav','.m4a','.ogg','.flac','.aac','.opus','.wma'):
            import mutagen, av
            with av.open(str(p)) as audio:
                text += ''.join(f'- {k}: {v}\n' for k,v in audio.metadata.items())
                if audio.duration: text += f'- Duration: {audio.duration/av.time_base:.1f} seconds\n'
            tags = mutagen.File(p)
            if tags and tags.tags: text += '\n'+tags.tags.pprint()+'\n'
            if speech:
                try:
                    segments,_ = whisper().transcribe(str(p))
                    body = '\n\n'.join(s.text.strip() for s in segments)
                    if not body: raise ValueError('No speech detected')
                    text += '\n## Transcript\n\n'+body
                except Exception as e: warning = 'Transcription unavailable: '+str(e)[:160]
        else:
            text = engine().convert_local(str(p)).text_content
    if not text.strip(): raise ValueError('No readable text. Scans may need OCR.')
    folder.mkdir(exist_ok=True,parents=True)
    for i in range(1,10000):
        target = folder / (stem + (f' ({i})' if i>1 else '') + '.md')
        try:
            with target.open('x',encoding='utf-8') as f: f.write(text.rstrip()+'\n'+('\n> '+warning+'\n' if warning else ''))
            return target,warning
        except FileExistsError: continue
    raise FileExistsError(stem)

def main():
    OUT.mkdir(exist_ok=True)
    root=tk.Tk(); root.title('GapWatch  |  Markdown converter'); root.geometry('740x500')
    frame=ttk.Frame(root,padding=20); frame.pack(fill='both',expand=True)
    ttk.Label(frame,text='Convert to Markdown',font=('Segoe UI',18,'bold')).pack(anchor='w')
    ttk.Label(frame,text='Select files or paste a YouTube link. Each result is saved in GapWatch / md files.').pack(anchor='w',pady=8)
    row=ttk.Frame(frame); row.pack(fill='x',pady=6)
    events=queue.Queue(); cap=tk.BooleanVar(); speech=tk.BooleanVar(value=True)
    def start(items):
        if not items: return
        for b in buttons: b.configure(state='disabled')
        opts=cap.get(),speech.get()
        def work():
            for item in items:
                events.put('Converting: '+Path(item).name)
                try:
                    path,w=convert(item,*opts); events.put('Saved: '+path.name+'  '+w)
                except Exception as e: events.put('Failed: '+type(e).__name__+' '+str(e)[:350])
            events.put(None)
        threading.Thread(target=work,daemon=True).start()
    choose=ttk.Button(row,text='Choose files…',command=lambda:start(filedialog.askopenfilenames())); choose.pack(side='left')
    url=ttk.Entry(row); url.pack(side='left',fill='x',expand=True,padx=10)
    link=ttk.Button(row,text='Convert YouTube',command=lambda:start([url.get().strip()] if url.get().strip() else [])); link.pack(side='left')
    buttons=[choose,link]
    ttk.Checkbutton(frame,text='Transcribe audio locally (downloads Whisper on first use)',variable=speech).pack(anchor='w')
    ttk.Checkbutton(frame,text='Caption images via OpenAI (uploads selected images; requires API key, fees may apply)',variable=cap).pack(anchor='w')
    log=scrolledtext.ScrolledText(frame,height=10,wrap='word',font=('Segoe UI',10)); log.pack(fill='both',expand=True,pady=12)
    ttk.Button(frame,text='Open output folder',command=lambda:os.startfile(OUT)).pack(anchor='e')
    def poll():
        while not events.empty():
            msg=events.get()
            if msg is None:
                for b in buttons: b.configure(state='normal')
                msg='Finished.\n'
            log.insert('end',msg+'\n'); log.see('end')
        root.after(100,poll)
    poll()
    if '--smoke' in sys.argv: root.after(500,root.destroy)
    root.mainloop()

if __name__=='__main__': main()
