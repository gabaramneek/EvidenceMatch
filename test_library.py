import base64, json, os, tempfile, threading, unittest, urllib.error, urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch
import app

SAMPLES = Path(__file__).parent / "samples"
class TestCandidateLibrary(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        env=patch.dict(os.environ,{"EVIDENCEMATCH_DB":str(Path(d.name)/"cv.sqlite3")})
        env.start();self.addCleanup(env.stop)
        self.start_server()

    def start_server(self):
        self.server=ThreadingHTTPServer(("127.0.0.1",0),app.Handler)
        self.base=f"http://127.0.0.1:{self.server.server_port}"
        self.runner=threading.Thread(target=self.server.serve_forever,kwargs={"poll_interval":0.01},daemon=True)
        self.runner.start()
        self.addCleanup(self.stop_server)

    def stop_server(self):
        if self.runner.is_alive():
            self.server.shutdown();self.runner.join();self.server.server_close()

    def request(self, url, body=None, headers=None):
        if body is not None:
            headers={"Content-Type":"application/json",**(headers or {})}
        req=urllib.request.Request(self.base+url,data=None if body is None else json.dumps(body).encode(),headers=headers or {})
        with urllib.request.urlopen(req) as r:
            return r.headers, r.read()
    def json(self,url,body=None):
        return json.loads(self.request(url,body)[1])

    def file(self,name):
        return dict(name=name,base64=base64.b64encode((SAMPLES/name).read_bytes()).decode())
    def test_bulk_reimport_persist_and_download(self):
        a="sample-a-pump-reliability.pdf";b="sample-b-maintenance-planning.docx";c="sample-c-image-only.pdf"
        r=self.json("/library/import",{"files":[self.file(a),self.file(b),self.file(c),dict(name="bad.pdf",base64="ZGF0YQ==")]})["results"]
        self.assertEqual([x["status"] for x in r],["ready","ready","review","error"])
        self.assertEqual(len(self.json("/library")["documents"]),3)
        id_a,id_b,id_c=(x["id"] for x in r[:3])
        self.assertIn("bearing fault",self.json(f"/library/{id_a}")["extracted"])
        self.assertIn("work order history",self.json(f"/library/{id_b}")["extracted"])
        self.assertIn("OCR",self.json(f"/library/{id_c}")["note"])
        self.assertEqual(self.json("/library/import",{"files":[self.file(a)]})["results"][0]["status"],"duplicate")
        self.stop_server();self.start_server()
        h,original=self.request(f"/library/{id_b}/original")
        self.assertTrue(h["Content-Disposition"].startswith("attachment;"))
        self.assertEqual(original,(SAMPLES/b).read_bytes())
        self.assertEqual(len(self.json("/library")["documents"]),3)
        self.assertTrue(self.json(f"/library/{id_b}/remove",{"confirm":True})["removed"])
        self.assertEqual(len(self.json("/library")["documents"]),2)
        with self.assertRaises(urllib.error.HTTPError) as e:self.json(f"/library/{id_b}")
        self.assertEqual(e.exception.code,404);e.exception.close()

    def test_cross_origin_rejected(self):
        with self.assertRaises(urllib.error.HTTPError) as e:
            self.request("/library/import",{"files":[]},headers={"Origin":"http://unrelated.example"})
        self.assertEqual(e.exception.code,403);e.exception.close()

    def test_no_ai_calls_in_import(self):
        with patch.object(app,"ask_model",side_effect=AssertionError("must not call AI")):
            r=self.json("/library/import",{"files":[self.file("sample-b-maintenance-planning.docx")]})
        self.assertEqual(r["results"][0]["status"],"ready")

if __name__=="__main__": unittest.main()
