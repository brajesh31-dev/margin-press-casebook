#!/usr/bin/env python3
"""Read-only loopback HTTP preview check, not a visual/browser check."""
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import quote
from urllib.request import urlopen
import argparse,hashlib

class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self,*args):
        pass

def main():
    root=Path(__file__).resolve().parents[1]
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--site',type=Path,default=root/'site');args=ap.parse_args()
    directory=args.site.resolve()
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(QuietHandler,directory=str(directory)))
    thread=Thread(target=server.serve_forever,daemon=True);thread.start()
    count=0
    try:
        for path in sorted(directory.rglob('*')):
            if not path.is_file():continue
            rel=path.relative_to(directory).as_posix()
            url='http://127.0.0.1:'+str(server.server_port)+'/'+quote(rel)
            if rel.endswith('index.html'):url=url.removesuffix('index.html')
            with urlopen(url,timeout=4) as response:
                assert response.status==200,rel
                assert hashlib.sha256(response.read()).digest()==hashlib.sha256(path.read_bytes()).digest(),rel
                if rel.endswith('.html'):assert response.headers.get_content_type()=='text/html',rel
            count+=1
        print(f'PASS local HTTP preview {count} generated files served byte-identically, including all static page entrypoints.')
    finally:
        server.shutdown();server.server_close();thread.join()
if __name__=='__main__':main()
