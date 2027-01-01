import io,json,os,tempfile,threading,unittest,urllib.error,urllib.request
from pathlib import Path
from unittest.mock import patch
from http.server import ThreadingHTTPServer
import app
import job_workspace as jobs

def mock_response(criteria):
    return io.BytesIO(json.dumps({"candidates":[{"finishReason":"STOP","content":{"parts":[{"thought":True,"text":"internal text"},{"text":json.dumps({"criteria":criteria})}]}}]}).encode())

class WorkspaceTest(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup)
        env=patch.dict(os.environ,{"EVIDENCEMATCH_DB":str(Path(tmp.name)/"db.sqlite3")});env.start();self.addCleanup(env.stop)
        self.description=jobs.SAMPLE["description"];self.quote=self.description.splitlines()[0]
        self.row={"criterion":"Vibration diagnosis","level":"required","quote":self.quote}
    def test_gemini_request_has_description_and_no_cvs(self):
        with patch.dict(os.environ,{"GEMINI_API_KEY":"fake","GEMINI_MODEL":jobs.DEFAULT_MODEL}),patch("urllib.request.urlopen",return_value=mock_response([self.row])) as mock:
            self.assertEqual(jobs.suggest(self.description),[self.row])
        request=mock.call_args.args[0];payload=json.loads(request.data)
        self.assertEqual(payload["contents"][0]["parts"],[{"text":self.description}])
        self.assertEqual(set(payload),{"systemInstruction","contents","generationConfig"})
        self.assertTrue(request.full_url.endswith("/"+jobs.DEFAULT_MODEL+":generateContent"))
        self.assertNotIn("fake",request.full_url)
        self.assertEqual(request.get_header("X-goog-api-key"),"fake")
    def test_hallucinated_quote_rejected(self):
        with patch.dict(os.environ,{"GEMINI_API_KEY":"fake"}),patch("urllib.request.urlopen",return_value=mock_response([{**self.row,"quote":"Invented"}])):
            with self.assertRaisesRegex(ValueError,"unsupported checklist"):jobs.suggest(self.description)
    def test_unclear_requires_review(self):
        d={**jobs.SAMPLE,"criteria":[{**self.row,"level":"unclear"}]}
        with self.assertRaisesRegex(ValueError,"unclear"):jobs.save_job({**d,"state":"confirmed"})
        self.assertEqual(jobs.save_job({**d,"state":"draft"})["state"],"draft")
    def test_manual_http_workflow_and_consent(self):
        with patch.dict(os.environ,{"GEMINI_API_KEY":""}),patch.object(jobs,"suggest",side_effect=AssertionError("Manual mode must not use Gemini")):
            s=ThreadingHTTPServer(("127.0.0.1",0),app.Handler)
            t=threading.Thread(target=s.serve_forever,kwargs={"poll_interval":0.01},daemon=True);t.start()
            base=f"http://127.0.0.1:{s.server_port}"
            def req(path,data=None):
                q=urllib.request.Request(base+path,data=None if data is None else json.dumps(data).encode(),headers={"Content-Type":"application/json"})
                with urllib.request.urlopen(q) as r:return json.load(r)
            try:
                self.assertFalse(req("/jobs")["gemini_configured"])
                d={**jobs.SAMPLE,"criteria":[{**self.row,"quote":""}]}
                draft=req("/jobs/save",{**d,"state":"draft"})
                saved=req("/jobs/save",{**d,"state":"confirmed","id":draft["id"]})
                self.assertEqual(req("/jobs/"+str(saved["id"]))["state"],"confirmed")
                self.assertEqual(len(req("/jobs")["jobs"]),1)
                with self.assertRaises(urllib.error.HTTPError) as e:req("/jobs/suggest",{"description":self.description})
                self.assertEqual(e.exception.code,400);e.exception.close()
            finally:
                s.shutdown();s.server_close();t.join()
if __name__=="__main__":unittest.main()
