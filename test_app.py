import io, json, unittest, urllib.request, urllib.error, threading
from unittest.mock import patch
import app
class Tests(unittest.TestCase):
    def test_example(self):
        r=app.annotate(app.demo_report(),app.DEMO)['requirements']
        self.assertEqual([a['status'] for a in r[0]['assessments']],['Needs clarification','Demonstrated'])
        self.assertEqual([a['status'] for a in r[1]['assessments']],['Not shown','Not shown'])
        self.assertEqual(r[2]['kind'],'Preferred')
    def test_fabrication(self):
        r=app.demo_report()
        r['requirements'][0]['assessments'][1]['quote']='Invented competency'
        y=app.annotate(r,app.DEMO)['requirements'][0]['assessments'][1]
        self.assertEqual((y['status'],y['quote']),('Needs clarification',''))
    def test_model_contract(self):
        payload={"output":[{"content":[{"type":"output_text","text":json.dumps(app.demo_report())}]}]}
        with patch.dict(app.os.environ,{"OPENAI_API_KEY":"fake"}), patch.object(app.urllib.request,'urlopen',return_value=io.BytesIO(json.dumps(payload).encode())) as m:
            r=app.ask_model(app.DEMO)
        req=json.loads(m.call_args.args[0].data)
        self.assertFalse(req['store'])
        self.assertNotIn('Candidate A', req['input'])
        self.assertEqual(r['requirements'][0]['assessments'][1]['status'],'Demonstrated')
    def test_http(self):
        from http.server import ThreadingHTTPServer
        s=ThreadingHTTPServer(('127.0.0.1',0),app.Handler)
        t=threading.Thread(target=s.serve_forever,daemon=True)
        t.start()
        base=f'http://127.0.0.1:{s.server_port}'
        try:
            with urllib.request.urlopen(base+'/') as r:
                self.assertIn(b'EvidenceMatch',r.read())
            with urllib.request.urlopen(base+'/demo') as r:
                self.assertIn('report',json.load(r))
            req=urllib.request.Request(base+'/match',json.dumps(app.DEMO).encode(),headers={'Content-Type':'application/json'})
            with self.assertRaises(urllib.error.HTTPError) as x:
                urllib.request.urlopen(req)
            self.assertEqual(x.exception.code,400)
            self.assertIn(b'Confirm',x.exception.read())
            x.exception.close()
        finally:
            s.shutdown()
            s.server_close()
            t.join()
if __name__=='__main__':
    unittest.main()
