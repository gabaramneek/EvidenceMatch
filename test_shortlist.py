import base64
import io
import json
import os
import tempfile
import unittest
import urllib.error
import urllib.request
import threading
from http.server import ThreadingHTTPServer

import app
from pathlib import Path
from unittest.mock import patch

import candidate_library as lib
import job_workspace as jobs
import shortlist as s

class ShortlistTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        env=patch.dict(os.environ,{"EVIDENCEMATCH_DB":str(Path(self.tmp.name)/"test.sqlite"),"GEMINI_API_KEY":"test-key","GEMINI_MODEL":jobs.DEFAULT_MODEL})
        env.start()
        self.addCleanup(env.stop)
        self.row={"criterion":"Hands-on vibration diagnosis","level":"required","quote":jobs.SAMPLE["description"].splitlines()[0]}
        self.job=jobs.save_job({**jobs.SAMPLE,"criteria":[self.row],"state":"confirmed"})
        self.job=s.load_job(self.job["id"])
        self.docs={}
        for f in Path(__file__).with_name("samples").glob("*"):
            self.docs[f.name[7]]=lib.import_files([{"name":f.name,"base64":base64.b64encode(f.read_bytes()).decode()}])[0]
        self.packet=dict(job_id=self.job["id"],revision=self.job["revision"],candidate_id=self.docs["a"]["id"],permission=True)
        self.quote="Diagnosed a bearing fault using centrifugal pump vibration readings."
    def raw(self,quote=None):
        return {"assessments":[{"index":0,"status":"Demonstrated","quote":self.quote if quote is None else quote,"reason":"Shows direct diagnosis from readings.","follow_up":""}]}
    def test_demo_both_checklists(self):
        self.assertEqual([d["lane"] for d in s.demo()["results"]],["shortlist","review","review"])
        self.assertTrue(all(d["lane"]=="review" for d in s.demo(True)["results"]))
        self.assertEqual(s.demo(True)["results"][0]["assessments"][-1]["status"],"Not shown")
    def test_quote_validation_and_incomplete_results(self):
        for bad in ("fake", ""):
            rows=s.validate(self.raw(bad),self.job["criteria"],self.quote)
            self.assertEqual(rows[0]["status"],"Needs clarification")
            self.assertEqual(rows[0]["cv_quote"],"")
        rows=self.raw()["assessments"]*2
        with self.assertRaisesRegex(ValueError,"invalid criterion"):
            s.validate({"assessments":rows},self.job["criteria"]*2,self.quote)
    def test_consent_stale_and_draft_do_not_contact_provider(self):
        with patch("shortlist.ask_gemini",side_effect=AssertionError("Unexpected provider call")):
            with self.assertRaisesRegex(ValueError,"permission"):s.assess({**self.packet,"permission":False})
            with self.assertRaisesRegex(ValueError,"changed"):s.assess({**self.packet,"revision":"old"})
            jobs.save_job({**self.job,"state":"draft"})
            with self.assertRaisesRegex(ValueError,"confirmed"):s.assess(self.packet)
    def test_unreadable_never_sent(self):
        with patch("shortlist.ask_gemini",side_effect=AssertionError("Unexpected provider call")):
            scan=s.assess({**self.packet,"candidate_id":self.docs["c"]["id"],"permission":False})
        self.assertEqual((scan["lane"],scan["assessments"]),("review",[]))
    def test_mock_gemini_uses_only_checklist_and_selected_text(self):
        returned={"candidates":[{"finishReason":"STOP","content":{"parts":[{"text":json.dumps(self.raw())}]}}]}
        with patch("urllib.request.urlopen",return_value=io.BytesIO(json.dumps(returned).encode())) as http:
            r=s.assess(self.packet)
        self.assertEqual(r["lane"],"shortlist")
        self.assertEqual(r["assessments"][0]["cv_quote"],self.quote)
        req=http.call_args.args[0]
        doc=lib.get_document(self.docs["a"]["id"])
        sent=json.loads(json.loads(req.data)["contents"][0]["parts"][0]["text"])
        self.assertEqual(sent,{"checklist":[{"index":0,**self.row}],"cv_text":doc["extracted"]})
        self.assertNotIn(doc["name"],req.data.decode())
    def test_preferred_only_does_not_shortlist(self):
        rows=s.validate(self.raw(),[{**self.row,"level":"preferred"}],self.quote)
        self.assertEqual(s.candidate_result({"name":"A"},rows)["lane"],"review")


    def provider_error(self,code,headers=None):
        from email.message import Message
        h=Message()
        for k,v in (headers or {}).items():
            h[k]=v
        return urllib.error.HTTPError("https://example.test",code,"provider message",h,io.BytesIO(b"private details"))

    def test_retry_recovers_from_temporary_service_error(self):
        with patch("urllib.request.urlopen",side_effect=[self.provider_error(503),io.BytesIO(b"{}")]) as http, patch("shortlist.time.sleep") as pause:
            self.assertEqual(s.request_gemini("https://example.test"),{})
            self.assertEqual(http.call_count,2)
            pause.assert_called_once()

    def test_limit_without_short_retry_stops_batch(self):
        for headers in ({}, {"Retry-After":"120"}):
            with patch("urllib.request.urlopen",side_effect=self.provider_error(429,headers)) as http, patch("shortlist.time.sleep") as pause:
                with self.assertRaisesRegex(s.GeminiRequestError,"HTTP 429") as error:
                    s.request_gemini("https://example.test")
                self.assertTrue(error.exception.stop_batch)
                http.assert_called_once()
                pause.assert_not_called()

    def test_persistent_errors_are_bounded_and_sanitized(self):
        for code,calls in ((400,1),(503,3)):
            with patch("urllib.request.urlopen",side_effect=[self.provider_error(code) for _ in range(calls)]) as http, patch("shortlist.time.sleep"):
                with self.assertRaisesRegex(s.GeminiRequestError,f"HTTP {code}") as error:
                    s.request_gemini("https://example.test")
                self.assertTrue(error.exception.stop_batch)
                self.assertNotIn("private details",str(error.exception))
                self.assertEqual(http.call_count,calls)

    def test_challenge_reference_and_keyword_counterexample(self):
        demo=s.challenge_demo()
        ref={r["name"]:r for r in demo["results"]}
        self.assertEqual(len(ref),5)
        self.assertEqual({n for n,r in ref.items() if r["lane"]=="shortlist"},{"Nisha Rao","Kabir Shah"})
        self.assertEqual((ref["Dev Mehra"]["keyword_hits"],ref["Nisha Rao"]["keyword_hits"]),(4,2))
        for r in ref.values():
            self.assertEqual(len(r["assessments"]),6)
            self.assertTrue(all(x["reason"]!="No usable exact passage supported this assessment." for x in r["assessments"]))
        self.assertEqual(s.challenge_job()["criteria"],jobs.parse_criteria(s.challenge_job()["criteria"],s.challenge_job()["description"],confirmed=True))

    def test_http_routes(self):
        server=ThreadingHTTPServer(("127.0.0.1",0),app.Handler)
        thread=threading.Thread(target=server.serve_forever,kwargs={"poll_interval":.01},daemon=True)
        thread.start()
        base=f"http://127.0.0.1:{server.server_port}"
        def req(path,data=None):
            q=urllib.request.Request(base+path,data=None if data is None else json.dumps(data).encode(),headers={"Content-Type":"application/json"})
            with urllib.request.urlopen(q) as r:
                return r.read() if path=="/" or path.startswith("/challenge/cv/") or path=="/challenge/job-description" else json.load(r)
        try:
            page=req("/")
            self.assertIn(b"Candidate Shortlist &amp; Review",page)
            for tab in (b"view-library",b"view-jobs",b"view-shortlist",b"view-final"):
                self.assertIn(tab,page)
            self.assertEqual(len(req("/challenge/demo")["results"]),5)
            sample_job=req("/challenge/job")
            self.assertEqual(set(sample_job),{"title","description"})
            self.assertIn("Required qualifications",sample_job["description"])
            self.assertIn(b'id="workspace-confirm" type="button" disabled',page)
            self.assertIn(b'<summary>Manual options</summary>',page)
            self.assertTrue(req("/challenge/job-description").startswith(b"%PDF-"))
            self.assertTrue(req("/challenge/cv/B-Nisha-Rao.pdf").startswith(b"%PDF-"))
            self.assertEqual(req("/shortlist/demo")["results"][0]["lane"],"shortlist")
            self.assertEqual(req("/shortlist/demo-with-certificate")["results"][0]["lane"],"review")
            loaded=req("/shortlist/job/"+str(self.job["id"]))
            self.assertEqual(loaded["job"]["revision"],self.job["revision"])
            self.assertEqual(len(loaded["documents"]),3)
            with self.assertRaises(urllib.error.HTTPError) as error:
                req("/shortlist/assess",{**self.packet,"permission":False})
            self.assertEqual(error.exception.code,400)
            error.exception.close()
            result=s.validate(self.raw(),self.job["criteria"],self.quote)
            with patch("shortlist.ask_gemini",return_value=result) as mocked:
                self.assertEqual(req("/shortlist/assess",self.packet)["lane"],"shortlist")
                self.assertEqual(req("/shortlist/assess",{**self.packet,"candidate_id":self.docs["c"]["id"]})["lane"],"review")
                mocked.assert_called_once()
            with patch("shortlist.ask_gemini",side_effect=s.GeminiRequestError("Busy (HTTP 503)",True)):
                with self.assertRaises(urllib.error.HTTPError) as error:
                    req("/shortlist/assess",self.packet)
                self.assertEqual(json.load(error.exception),{"error":"Busy (HTTP 503)","stop_batch":True})
                error.exception.close()
        finally:
            server.shutdown()
            server.server_close()
            thread.join()

if __name__=="__main__": unittest.main()
