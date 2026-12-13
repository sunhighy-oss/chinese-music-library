import tempfile,unittest
from pathlib import Path
from phone_media.media import MediaCatalog
from phone_media.__main__ import selected_ids
class MediaTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)/'music';self.root.mkdir();self.data=Path(self.tmp.name)/'index';self.data.mkdir();self.cat=MediaCatalog(self.root,self.data)
 def add(self,name,content=b'audio'):
  p=self.root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(content);return p
 def test_traditional_fulltext_alias_and_persistence(self):
  file=self.add('綠袖子.wav');file.with_suffix('.lrc').write_text('远方有美丽的故事')
  self.cat.scan(metadata=False);row=self.cat.search('绿袖子')[0]
  self.assertEqual(self.cat.search('远方 故事')[0]['id'],row['id'])
  self.cat.alias(row['id'],'绿秀子');again=MediaCatalog(self.root,self.data)
  self.assertEqual(again.search('绿秀子')[0]['id'],row['id'])
 def test_dedup_preserves_distinct_versions_and_can_restore(self):
  self.add('a/月光.wav',b'same');self.add('b/月光.wav',b'same');self.add('c/月光.wav',b'other')
  self.cat.scan(metadata=False);self.assertEqual(self.cat.prune_duplicates()['moved'],1)
  self.assertEqual(len(self.cat.search('月光')),2)
  self.assertEqual(self.cat.restore_last()['restored'],1)
  self.assertEqual(len(self.cat.search('月光')),3)
 def test_selection_never_guesses_ambiguous_or_out_of_range(self):
  c=[{'id':'a'},{'id':'b'}]
  self.assertEqual(selected_ids('第二首',c),['b']);self.assertEqual(selected_ids('全部',c),['a','b'])
  for text in ('九，十，十','0','9','E'):
   with self.assertRaises(ValueError):selected_ids(text,c)
 def test_outside_root_symlink_not_indexed(self):
  outside=Path(self.tmp.name)/'secret.wav';outside.write_bytes(b'secret');(self.root/'link.wav').symlink_to(outside)
  self.cat.scan(metadata=False);self.assertEqual(self.cat.search(''),[])
