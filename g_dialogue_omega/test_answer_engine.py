import unittest,json
import answer_engine as a
def row(title,text,link,kind="READ_PAGE"):
    return {"title":title,"text":text,"source":link,"kind":kind}
class Tests(unittest.TestCase):
    def test_empty(self):
        self.assertIn("沒有足以組成回答",a.compose("What is philosophy?",[]))
    def test_two_sources(self):
        records=[row("Source A","Philosophy examines questions about knowledge and reasoning.","https://example.org/a"),row("Source B","Philosophy asks questions about value and existence.","https://example.com/b")]
        ans=a.compose("What is philosophy?",records)
        self.assertIn("[1]",ans);self.assertIn("[2]",ans)
        self.assertIn(records[0]["text"],ans);self.assertIn(records[1]["text"],ans)
        self.assertIn("https://example.com/b",ans)
        self.assertIn("尚不能證明",ans)
    def test_bibliography_not_evidence(self):
        ans=a.compose("What is philosophy?",[row("Philosophy proves everything","Metadata only","https://doi.org/10.1234/x","BIBLIOGRAPHY")])
        self.assertIn("沒有足以組成回答",ans);self.assertIn("僅書目",ans)
    def test_link_only(self):
        ans=a.compose("philosophy",[row("Philosophy","Search result link; not independently read","https://example.org/","LINK_ONLY")])
        self.assertIn("沒有足以組成回答",ans);self.assertIn("尚未讀取",ans)
    def test_unsafe_url_and_dedup(self):
        body="Philosophy examines reasoning and knowledge."
        ans=a.compose("philosophy",[row("A",body,"https://example.org/a"),row("B",body,"https://example.com/b"),row("C","Philosophy bad source.","file:///etc/passwd")])
        self.assertEqual(ans.count(body),1);self.assertNotIn("file://",ans)
    def test_crossref_parse(self):
        x=a.parse_papers(json.dumps({"status":"ok","message":{"items":[{"DOI":"10.1234/abc","title":["A philosophy paper"],"abstract":"untrusted claim"},{"DOI":"bad","title":["Bad"]}]}}))
        self.assertEqual(len(x),1);self.assertEqual(x[0]["kind"],"BIBLIOGRAPHY");self.assertNotIn("untrusted",str(x))
    def test_bounded_sources(self):
        calls=[]
        def search(q):calls.append("search");return {"provider":"DuckDuckGo public HTML","records":[row("a","Search result link; not independently read","https://a.example.org/"),row("b","Search result link; not independently read","https://b.example.org/"),row("c","Search result link; not independently read","https://c.example.org/")]}
        def read(u):calls.append(u);return [row("page","Philosophy has a long history.",u)]
        def papers(q):calls.append("papers");return []
        r=a.research("philosophy",search,read,papers)
        self.assertEqual(calls,["search","https://a.example.org/","https://b.example.org/","papers"]);self.assertIn("已讀公開頁面",r["answer"])
    def test_429(self):
        def search(q):raise ValueError("HTTP status 429")
        def fail(x):raise AssertionError("no more requests")
        r=a.research("philosophy",search,fail,fail)
        self.assertTrue(r["rate_limited"]);self.assertIn("stopped",r["answer"])
    def test_fallback_not_read_page(self):
        r=a.research("哲學",lambda q:{"provider":"Wikipedia full-text fallback (not general web search)","records":[row("哲學","哲學研究知識與存在的問題。","https://zh.wikipedia.org/wiki/Philosophy")]},lambda x:(_ for _ in ()).throw(AssertionError("no follow")),lambda q:[])
        self.assertIn("搜尋摘要，未讀全文",r["answer"]);self.assertNotIn("已讀公開頁面",r["answer"])
    def test_local_and_intent(self):
        self.assertEqual(a.intent("柏拉圖與亞里斯多德的差異"),"比較問題")
        ans=a.compose("哲學",[{"kind":"LOCAL_NOTE","text":"哲學研究關於真理的問題。","source":"LOCAL_USER_NOTE"}])
        self.assertIn("本機筆記，未驗證",ans)
if __name__=="__main__":unittest.main()
