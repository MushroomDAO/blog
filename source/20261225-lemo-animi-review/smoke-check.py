from pathlib import Path
import tempfile,sys,shutil,json,unittest,subprocess,datetime
import numpy as np,cv2
r=Path(__file__).parent;p=r/'research';modules=tempfile.TemporaryDirectory();d=Path(modules.name)
for n in ['kit','animi']:shutil.copy2(p/('plugin__skills__lemo-animi__scripts__'+n+'.py'),d/(n+'.py'))
sys.path.insert(0,str(d));import kit,animi
class SilentVisualTests(unittest.TestCase):
 def setUp(self):self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.w=Path(self.tmp.name)
 def rgba(self):
  a=np.zeros((12,12,4),np.uint8);a[3:9,3:9,:3]=[0,0,255];a[3:9,3:9,3]=255;f=self.w/'cell.png';assert cv2.imwrite(str(f),a);return f
 def test_grid_eight_cells_order(self):
  a=np.zeros((32,64,3),np.uint8);colors=[]
  for i in range(8):
   color=[i*20,240-i*10,i*11];colors.append(color);a[(i//4)*16:(i//4+1)*16,(i%4)*16:(i%4+1)*16]=color
  f=self.w/'sheet.png';cv2.imwrite(str(f),a);out=kit.slice_sheet(str(f),2,4,str(self.w/'cells'),'pose');self.assertEqual(len(out),8)
  for i,x in enumerate(out):im=cv2.imread(x);self.assertEqual(im.shape,(16,16,3));np.testing.assert_array_equal(im[0,0],colors[i])
 def test_grid_remainder_dropped(self):
  f=self.w/'odd.png';cv2.imwrite(str(f),np.zeros((33,65,3),np.uint8));out=kit.slice_sheet(str(f),2,4,str(self.w/'cells'),'p');self.assertTrue(all(cv2.imread(x).shape==(16,16,3)for x in out))
 def test_load_transparent_rgba(self):
  I,a=animi.load_rgba(str(self.rgba()));self.assertEqual(I.shape,(12,12,3));self.assertIsNotNone(a);self.assertEqual(a[0,0],0);self.assertEqual(a[5,5],1);np.testing.assert_allclose(I[5,5],[1,0,0])
 def test_opaque_alpha_not_cutout(self):
  f=self.w/'opaque.png';cv2.imwrite(str(f),np.full((12,12,4),255,np.uint8));self.assertIsNone(animi.load_rgba(str(f))[1])
 def test_premultiplied_over(self):
  frame=np.zeros((4,4,3),np.float32);frame[:,:,2]=1;P=np.zeros((2,2,3),np.float32);P[:,:,0]=.5;kit.over(frame,P,np.full((2,2),.5,np.float32),1,1);np.testing.assert_allclose(frame[1:3,1:3],np.broadcast_to([.5,0,.5],(2,2,3)));np.testing.assert_allclose(frame[0,0],[0,0,1])
 def test_over_clips_offcanvas(self):
  f=np.zeros((3,3,3),np.float32);kit.over(f,np.ones((2,2,3),np.float32),np.ones((2,2),np.float32),-1,-1);self.assertEqual(float(f.sum()),3);before=f.copy();kit.over(f,np.ones((2,2,3),np.float32),np.ones((2,2),np.float32),9,9);np.testing.assert_array_equal(before,f)
 def test_sprite_cache_returns_copy(self):
  self.rgba();kit.clear_cache();a=kit.sprite(str(self.w),None,'cell');a[0][:]=0;b=kit.sprite(str(self.w),None,'cell');self.assertGreater(float(b[0].sum()),0);self.assertFalse(np.shares_memory(a[0],b[0]))
 def test_encode_silent_video(self):
  frames=self.w/'frames';frames.mkdir()
  for i in range(12):
   a=np.zeros((64,64,3),np.float32);a[20:28,4+i:12+i]=[1,.3,.1];kit.wr(str(frames/f'f{i:04d}.png'),a)
  output=self.w/'silent.mp4';kit.encode(str(frames),str(output),fps=24);probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(output)],text=True));self.assertEqual(len(probe['streams']),1);v=probe['streams'][0];self.assertEqual(v['codec_type'],'video');self.assertEqual((v['width'],v['height']),(64,64));self.assertEqual(v['r_frame_rate'],'24/1');self.assertEqual(int(v['nb_frames']),12);(r/'silent-video-probe.json').write_text(json.dumps(probe,indent=2))
result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(SilentVisualTests));x={'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sourceCommit':'13f11846500b184ff53aaaa2023b723b01ea6f3e','tests':result.testsRun,'passed':result.wasSuccessful(),'scope':'Unmodified pinned kit/animi modules, synthetic image fixtures and12frame64x64 silentH264 encode; no audio stream','excluded':['fullplugininstall','setup.sh','samplefilms','music/score modules','instrumentbanks','audio generation','image model calls','BiRefNet model','realcharacteranimation','reviewserver','completefilmquality/performance'],'python':sys.version.split()[0],'numpy':np.__version__,'opencv':cv2.__version__};(r/'smoke-result.json').write_text(json.dumps(x,indent=2));print(json.dumps(x));sys.exit(0 if result.wasSuccessful()else 1)
