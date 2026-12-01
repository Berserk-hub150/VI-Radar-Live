import unittest
from unittest.mock import patch
from urllib.error import HTTPError
import update

class CollectorTests(unittest.TestCase):
    def test_collection_and_notice(self):
        item={'id':1,'full_name':'owner/test','stargazers_count':12,'forks_count':2}
        old={'repositories':[{'id':1,'name':'owner/test','stars':10,'history':[]},{'id':2,'name':'owner/gone','stars':8,'history':[]}]}
        def fake(path,params=None,raw=False):
            if path.startswith('search/'): return {'items':[item]}
            if path=='repositories/2': raise HTTPError('url',404,'Not found',{},None)
            if raw:return 'Grand Theft Auto VI'
            if path.startswith('repos/github/dmca/contents/'):return [{'name':'2026-12-01-take-two.md','path':'2026/12/2026-12-01-take-two.md'}]
            raise AssertionError(path)
        with patch.object(update,'api',side_effect=fake): result=update.update(old)
        self.assertEqual(len(result['repositories']),2)
        self.assertEqual(result['repositories'][0]['delta'],2)
        self.assertEqual(result['repositories'][1]['status'],'unavailable')
        self.assertEqual(len(result['notices']),1)
        self.assertIsNone(result['notices'][0]['count'])
if __name__=='__main__':unittest.main()
